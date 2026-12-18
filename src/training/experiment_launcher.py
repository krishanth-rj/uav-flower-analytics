"""Safe launcher for the repository's controlled AriAplBud YOLO experiments."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import resource
import subprocess
import sys
import time
import uuid
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any, TextIO

import yaml

EXPECTED_NAMES = [
    "tip",
    "half-inch_green",
    "tight_cluster",
    "pink",
    "bloom",
    "petal_fall",
]
REQUIRED_TOP_LEVEL = {
    "experiment_id", "status", "model_checkpoint", "output_project", "output_name", "training_args"
}
REQUIRED_TRAINING_ARGS = {
    "task", "mode", "data", "epochs", "patience", "batch", "imgsz", "device",
    "seed", "deterministic", "val", "split",
}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
ENV_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


class ConfigurationError(ValueError):
    """Raised when an experiment record is incomplete or unsafe to run."""


def _resolve_value(value: Any, environ: dict[str, str]) -> Any:
    if isinstance(value, dict):
        return {key: _resolve_value(item, environ) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve_value(item, environ) for item in value]
    if isinstance(value, str):
        def replace(match: re.Match[str]) -> str:
            key = match.group(1)
            if key not in environ or not environ[key].strip():
                raise ConfigurationError(f"Required environment variable {key} is unset or empty")
            return environ[key]
        return ENV_PATTERN.sub(replace, value)
    return value


def load_config(path: str | Path, environ: dict[str, str] | None = None) -> dict[str, Any]:
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise ConfigurationError(f"Experiment config does not exist: {path}")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigurationError(f"Invalid YAML in {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigurationError("Experiment config must contain a YAML mapping")
    return _resolve_value(raw, dict(os.environ if environ is None else environ))


def validate_config(config: dict[str, Any], *, require_paths: bool = True) -> None:
    missing = sorted(REQUIRED_TOP_LEVEL - config.keys())
    if missing:
        raise ConfigurationError(f"Missing required config fields: {', '.join(missing)}")
    if not isinstance(config["experiment_id"], str) or not config["experiment_id"].strip():
        raise ConfigurationError("experiment_id must be a non-empty string")
    if config["status"] != "proposed_not_run":
        raise ConfigurationError("Only proposed_not_run experiment records may be launched")
    args = config["training_args"]
    if not isinstance(args, dict):
        raise ConfigurationError("training_args must be a mapping")
    missing_args = sorted(REQUIRED_TRAINING_ARGS - args.keys())
    if missing_args:
        raise ConfigurationError(f"Missing training_args fields: {', '.join(missing_args)}")
    if args["task"] != "detect" or args["mode"] != "train":
        raise ConfigurationError("Only task=detect, mode=train is supported")
    if args.get("split", "val") == "test":
        raise ConfigurationError("Test split is prohibited for training and model selection")
    if args["split"] != "val":
        raise ConfigurationError("Training and model selection must use split=val")
    if args["val"] is not True:
        raise ConfigurationError("Validation must remain enabled during training")
    for key in ("epochs", "patience", "batch", "imgsz"):
        if not isinstance(args[key], int) or args[key] < 1:
            raise ConfigurationError(f"training_args.{key} must be a positive integer")
    if not isinstance(args["seed"], int):
        raise ConfigurationError("training_args.seed must be an integer")
    if not isinstance(args["deterministic"], bool):
        raise ConfigurationError("training_args.deterministic must be boolean")
    if require_paths:
        for key in ("model_checkpoint", "output_project"):
            value = config.get(key)
            if not isinstance(value, str) or not value:
                raise ConfigurationError(f"{key} did not resolve to a non-empty path")
        checkpoint = Path(config["model_checkpoint"]).expanduser()
        if not checkpoint.is_file():
            raise ConfigurationError(f"Model checkpoint does not exist: {checkpoint}")
        data_yaml = Path(args["data"]).expanduser()
        if not data_yaml.is_file():
            raise ConfigurationError(f"Dataset YAML does not exist: {data_yaml}")
        validate_dataset_yaml(data_yaml)
        validate_training_dataset_cache(data_yaml)
    try:
        from ultralytics.cfg import DEFAULT_CFG_DICT
        unsupported = sorted(set(args) - set(DEFAULT_CFG_DICT))
    except ImportError as exc:
        raise ConfigurationError("Ultralytics must be installed to validate training arguments") from exc
    if unsupported:
        raise ConfigurationError(f"Unsupported arguments for installed Ultralytics: {', '.join(unsupported)}")


def _name_list(value: Any) -> list[str]:
    if isinstance(value, dict):
        try:
            return [str(value[key]) for key in sorted(value, key=lambda item: int(item))]
        except (ValueError, TypeError):
            raise ConfigurationError("Dataset class-name mapping keys must be integer class IDs")
    if isinstance(value, list):
        return [str(name) for name in value]
    raise ConfigurationError("Dataset YAML must define names as a list or integer-keyed mapping")


def resolve_split_path(data_yaml: str | Path, split_value: str) -> Path:
    yaml_path = Path(data_yaml).expanduser().resolve()
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    root = Path(data.get("path", yaml_path.parent)).expanduser()
    if not root.is_absolute():
        root = (yaml_path.parent / root).resolve()
    value = data.get(split_value)
    if value is None:
        raise ConfigurationError(f"Dataset YAML has no {split_value!r} path")
    if isinstance(value, list):
        raise ConfigurationError("List-valued dataset split paths are not supported by this launcher")
    split_path = Path(value).expanduser()
    return split_path.resolve() if split_path.is_absolute() else (root / split_path).resolve()


def validate_dataset_yaml(data_yaml: str | Path) -> dict[str, Any]:
    path = Path(data_yaml).expanduser().resolve()
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ConfigurationError(f"Could not read dataset YAML {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigurationError("Dataset YAML must contain a mapping")
    names = _name_list(data.get("names"))
    if names != EXPECTED_NAMES:
        raise ConfigurationError(f"Dataset classes mismatch: expected {EXPECTED_NAMES}, found {names}")
    split_counts: dict[str, int] = {}
    for split in ("train", "val", "test"):
        folder = resolve_split_path(path, split)
        if not folder.exists():
            raise ConfigurationError(f"Dataset {split} path is inaccessible: {folder}")
        count = sum(1 for candidate in folder.rglob("*") if candidate.is_file() and candidate.suffix.lower() in IMAGE_SUFFIXES)
        if count == 0:
            raise ConfigurationError(f"Dataset {split} path contains no readable image files: {folder}")
        split_counts[split] = count
    return {"yaml_path": str(path), "names": names, "split_counts": split_counts}


def validate_training_dataset_cache(data_yaml: str | Path) -> dict[str, Any]:
    """Require reusable train/val caches so training cannot rebuild cache files in source data."""
    from ultralytics.data.dataset import DATASET_CACHE_VERSION, load_dataset_cache_file
    from ultralytics.data.utils import get_hash, img2label_paths

    report: dict[str, Any] = {}
    for split in ("train", "val"):
        image_root = resolve_split_path(data_yaml, split)
        image_files = sorted(
            str(path) for path in image_root.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        )
        label_files = img2label_paths(image_files)
        missing = [label for label in label_files if not Path(label).is_file()]
        if missing:
            raise ConfigurationError(f"Missing {split} labels; first missing path: {missing[0]}")
        cache_path = Path(label_files[0]).parent.with_suffix(".cache") if label_files else None
        if cache_path is None or not cache_path.is_file():
            raise ConfigurationError(f"A pre-existing {split} label cache is required to avoid dataset writes")
        try:
            cache = load_dataset_cache_file(cache_path)
        except Exception as exc:
            raise ConfigurationError(f"Could not read existing {split} label cache {cache_path}: {exc}") from exc
        expected_hash = get_hash(label_files + image_files)
        if cache.get("version") != DATASET_CACHE_VERSION or cache.get("hash") != expected_hash:
            raise ConfigurationError(
                f"Existing {split} cache is stale; refusing to let training rewrite it: {cache_path}"
            )
        report[split] = {
            "image_count": len(image_files),
            "label_count": len(label_files),
            "cache_path": str(cache_path),
            "cache_version": cache.get("version"),
            "cache_hash_valid": True,
        }
    return report


def dataset_snapshot(data_yaml: str | Path) -> dict[str, Any]:
    """Hash files and symlink targets beneath the generated dataset and YAML locations."""
    yaml_path = Path(data_yaml).expanduser().resolve()
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    root = Path(data.get("path", yaml_path.parent)).expanduser()
    if not root.is_absolute():
        root = (yaml_path.parent / root).resolve()
    digest = hashlib.sha256()
    count = 0
    for path in [yaml_path, *sorted(root.rglob("*"))]:
        rel = "data.yaml" if path == yaml_path else str(path.relative_to(root))
        if path.is_symlink():
            payload = ("symlink:" + os.readlink(path)).encode()
        elif path.is_file():
            payload = path.read_bytes()
        else:
            continue
        digest.update(rel.encode())
        digest.update(b"\0")
        digest.update(hashlib.sha256(payload).digest())
        count += 1
    return {"entry_count": count, "sha256": digest.hexdigest()}


def select_config(config_dir: str | Path, experiment_id: str) -> Path:
    matches = []
    for path in sorted(Path(config_dir).glob("*.yaml")):
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError:
            continue
        if isinstance(raw, dict) and raw.get("experiment_id") == experiment_id:
            matches.append(path)
    if len(matches) != 1:
        raise ConfigurationError(f"Expected exactly one config for {experiment_id}; found {len(matches)}")
    return matches[0]


def create_unique_output_dir(output_root: str | Path, experiment_id: str, *, benchmark: bool = False,
                             now: dt.datetime | None = None, token: str | None = None) -> Path:
    base = Path(output_root).expanduser().resolve()
    stamp = (now or dt.datetime.now().astimezone()).strftime("%Y%m%dT%H%M%S%f%z")
    suffix = "benchmark" if benchmark else "run"
    token = token or uuid.uuid4().hex[:8]
    safe_id = re.sub(r"[^A-Za-z0-9_.-]+", "_", experiment_id)
    target = base / f"{safe_id}_{suffix}_{stamp}_{token}"
    target.mkdir(parents=True, exist_ok=False)
    return target


def _memory_snapshot(torch_module: Any | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {"process_max_rss": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    try:
        output = subprocess.run(["vm_stat"], capture_output=True, text=True, check=False, timeout=3)
        result["vm_stat"] = output.stdout.strip() if output.returncode == 0 else output.stderr.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        result["vm_stat_error"] = str(exc)
    if torch_module is not None:
        try:
            result["mps_current_allocated_bytes"] = int(torch_module.mps.current_allocated_memory())
            result["mps_driver_allocated_bytes"] = int(torch_module.mps.driver_allocated_memory())
        except (AttributeError, RuntimeError) as exc:
            result["mps_memory_error"] = str(exc)
    return result


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, indent=2, default=str) + "\n", encoding="utf-8")


class _Tee:
    def __init__(self, *streams: TextIO):
        self.streams = streams

    def write(self, text: str) -> int:
        for stream in self.streams:
            stream.write(text)
            stream.flush()
        return len(text)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


def run_experiment(config: dict[str, Any], *, benchmark: bool = False) -> Path:
    validate_config(config, require_paths=True)
    try:
        import torch
        import ultralytics
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("Training requires installed torch and ultralytics packages") from exc
    if config["training_args"]["device"] == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("Config requests MPS, but torch.backends.mps.is_available() is false")

    output_root = Path(config["output_project"]).expanduser()
    outdir = create_unique_output_dir(output_root, config["experiment_id"], benchmark=benchmark)
    args = dict(config["training_args"])
    planned_epochs = args["epochs"]
    if benchmark:
        args["epochs"] = 3
    args["project"] = str(outdir)
    args["name"] = "training"
    args["exist_ok"] = False
    resolved_config = dict(config)
    resolved_config["training_args"] = dict(args)
    resolved_config["benchmark_mode"] = benchmark
    resolved_config["planned_full_epochs"] = planned_epochs
    (outdir / "resolved_config.yaml").write_text(yaml.safe_dump(resolved_config, sort_keys=False), encoding="utf-8")
    metadata: dict[str, Any] = {
        "experiment_id": config["experiment_id"],
        "status": "running",
        "benchmark_mode": benchmark,
        "started_at": dt.datetime.now().astimezone().isoformat(),
        "python": sys.version,
        "python_executable": sys.executable,
        "torch_version": torch.__version__,
        "ultralytics_version": ultralytics.__version__,
        "device": args["device"],
        "mps_available": torch.backends.mps.is_available(),
        "dataset": validate_dataset_yaml(args["data"]),
        "dataset_training_cache": validate_training_dataset_cache(args["data"]),
        "dataset_snapshot_before": dataset_snapshot(args["data"]),
        "memory_before": _memory_snapshot(torch),
        "epoch_durations_seconds": [],
        "planned_full_epochs": planned_epochs,
        "executed_max_epochs": args["epochs"],
    }
    _write_json(outdir / "experiment_metadata.json", metadata)
    log_path = outdir / "training.log"
    durations: list[dict[str, float | int]] = []
    epoch_start: float | None = None
    model = None
    exit_error: str | None = None
    start = time.perf_counter()
    try:
        with log_path.open("w", encoding="utf-8", buffering=1) as log, redirect_stdout(_Tee(sys.__stdout__, log)), redirect_stderr(_Tee(sys.__stderr__, log)):
            print(f"Experiment: {config['experiment_id']}")
            print(f"Output directory: {outdir}")
            print(f"Benchmark mode: {benchmark}; max epochs: {args['epochs']}")
            model = YOLO(config["model_checkpoint"])

            def on_epoch_start(trainer: Any) -> None:
                nonlocal epoch_start
                epoch_start = time.perf_counter()

            def on_epoch_end(trainer: Any) -> None:
                if epoch_start is not None:
                    durations.append({"epoch": int(trainer.epoch) + 1, "duration_seconds": time.perf_counter() - epoch_start})
                    metadata["epoch_durations_seconds"] = durations
                    _write_json(outdir / "experiment_metadata.json", metadata)

            model.add_callback("on_train_epoch_start", on_epoch_start)
            model.add_callback("on_train_epoch_end", on_epoch_end)
            model.train(**args)
    except BaseException as exc:
        exit_error = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        elapsed = time.perf_counter() - start
        metadata.update({
            "status": "failed" if exit_error else "completed",
            "error": exit_error,
            "finished_at": dt.datetime.now().astimezone().isoformat(),
            "total_duration_seconds": elapsed,
            "epoch_durations_seconds": durations,
            "memory_after": _memory_snapshot(torch),
            "dataset_snapshot_after": dataset_snapshot(args["data"]),
        })
        metadata["dataset_unchanged"] = metadata["dataset_snapshot_before"] == metadata["dataset_snapshot_after"]
        _write_json(outdir / "experiment_metadata.json", metadata)
        # Ultralytics writes results.csv, plots, and checkpoints under outdir/training.
        results_csv = outdir / "training" / "results.csv"
        if results_csv.is_file():
            try:
                with results_csv.open(newline="", encoding="utf-8") as handle:
                    metadata["results_csv_rows"] = sum(1 for _ in csv.DictReader(handle))
                _write_json(outdir / "experiment_metadata.json", metadata)
            except OSError:
                pass
    return outdir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--config-dir", default="configs/experiments/phase2/configs")
    parser.add_argument("--benchmark", action="store_true", help="Cap this run at three epochs")
    args = parser.parse_args(argv)
    try:
        config_path = select_config(args.config_dir, args.experiment_id)
        config = load_config(config_path)
        validate_config(config)
        outdir = run_experiment(config, benchmark=args.benchmark)
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"Run output: {outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
