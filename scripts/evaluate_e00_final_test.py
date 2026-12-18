#!/usr/bin/env python3
"""One-time independent test evaluation for the frozen E00 YOLO11n checkpoint."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.training.experiment_launcher import resolve_split_path

EXPECTED_NAMES = ["tip", "half-inch_green", "tight_cluster", "pink", "bloom", "petal_fall"]
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_split_plan(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def count_test_instances(data_path: Path, names: list[str]) -> tuple[list[Path], dict[str, int], int, Path]:
    image_root = resolve_split_path(data_path, "test")
    images = sorted(p for p in image_root.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)
    root = Path(yaml.safe_load(data_path.read_text())["path"]).expanduser().resolve()
    labels_root = root / "labels" / "test"
    counts = {name: 0 for name in names}
    missing = []
    empty = 0
    for image in images:
        label_path = labels_root / f"{image.stem}.txt"
        if not label_path.is_file():
            missing.append(str(label_path))
            continue
        lines = [line.split() for line in label_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        if not lines:
            empty += 1
        for line_number, fields in enumerate(lines, 1):
            if len(fields) != 5:
                raise ValueError(f"Expected 5 YOLO detection fields at {label_path}:{line_number}")
            class_id = int(float(fields[0]))
            if not 0 <= class_id < len(names):
                raise ValueError(f"Invalid class ID {class_id} in {label_path}:{line_number}")
            counts[names[class_id]] += 1
    if missing:
        raise FileNotFoundError(f"Missing {len(missing)} test label files; first: {missing[0]}")
    cache_path = labels_root.with_suffix(".cache")
    return images, counts, empty, cache_path


def ensure_test_cache_is_valid(data_path: Path, cache_path: Path) -> dict[str, Any]:
    """Ultralytics writes label caches next to labels; refuse stale/missing test caches."""
    from ultralytics.data.dataset import DATASET_CACHE_VERSION, load_dataset_cache_file
    from ultralytics.data.utils import get_hash, img2label_paths

    image_root = resolve_split_path(data_path, "test")
    images = sorted(str(p) for p in image_root.rglob("*")
                    if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)
    labels = img2label_paths(images)
    if not cache_path.is_file():
        raise FileNotFoundError(f"Refusing evaluation because the existing test label cache is absent: {cache_path}")
    cache = load_dataset_cache_file(cache_path)
    version_ok = cache.get("version") == DATASET_CACHE_VERSION
    hash_ok = cache.get("hash") == get_hash(labels + images)
    if not version_ok or not hash_ok:
        raise ValueError(f"Refusing evaluation: test label cache is stale (version_ok={version_ok}, hash_ok={hash_ok})")
    return {"path": str(cache_path), "sha256": sha256_file(cache_path),
            "version_valid": version_ok, "dataset_hash_valid": hash_ok}


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--split-plan", required=True, type=Path)
    ap.add_argument("--weights", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path,
                    help="New, non-existing directory; evaluation will refuse to overwrite")
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--device", default="mps")
    ap.add_argument("--conf", type=float, default=0.001,
                    help="Low confidence cutoff for AP/mAP calculation")
    ap.add_argument("--pr-conf", type=float, default=0.25,
                    help="Additional fixed confidence threshold for reported P/R")
    ap.add_argument("--iou", type=float, default=0.7)
    ap.add_argument("--max-det", type=int, default=300)
    args = ap.parse_args()
    data_path, plan_path, weights, output = (p.expanduser().resolve()
                                              for p in (args.data, args.split_plan, args.weights, args.output))
    for path in (data_path, plan_path, weights):
        if not path.is_file():
            raise FileNotFoundError(path)
    if output.exists():
        raise FileExistsError(f"Refusing to repeat or overwrite final test evaluation: {output}")
    report_path = Path(__file__).resolve().parents[1] / "docs/experiments/E00_test_evaluation.md"
    if report_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing report: {report_path}")
    if args.conf >= args.pr_conf:
        raise ValueError("mAP conf must be lower than the fixed-confidence P/R threshold")
    data = yaml.safe_load(data_path.read_text(encoding="utf-8"))
    names = data.get("names")
    if isinstance(names, dict):
        names = [names[key] for key in sorted(names, key=lambda k: int(k))]
    if names != EXPECTED_NAMES:
        raise ValueError(f"Unexpected class mapping: {names}")

    images, instance_counts, empty_labels, cache_path = count_test_instances(data_path, names)
    if len(images) != 612:
        raise ValueError(f"Expected 612 independent test images; found {len(images)}")
    cache_before = ensure_test_cache_is_valid(data_path, cache_path)
    test_names = {p.name for p in images}
    plan_rows = read_split_plan(plan_path)
    plan_test = [row for row in plan_rows if row.get("split") == "test"]
    plan_test_names = {Path(row["image_path"]).name for row in plan_test}
    if len(plan_test) != 612 or plan_test_names != test_names:
        raise ValueError("Test images do not exactly match the test rows in the group-aware split plan")
    trainval_groups = {row["group_id"] for row in plan_rows if row.get("split") in {"train", "val"}}
    test_groups = {row["group_id"] for row in plan_test}
    leakage = sorted(trainval_groups & test_groups)
    if leakage:
        raise ValueError(f"Group leakage found between test and train/validation: {leakage[:5]}")

    # Pre-evaluation labels/dataset checks are complete. Creating only the new
    # output directory now makes the run one-shot and preserves existing files.
    output.parent.mkdir(parents=True, exist_ok=True)
    from ultralytics import YOLO, __version__ as ultralytics_version
    model = YOLO(str(weights))
    results = model.val(
        data=str(data_path), split="test", imgsz=args.imgsz, batch=args.batch,
        device=args.device, conf=args.conf, iou=args.iou, max_det=args.max_det,
        workers=0, plots=True, save_json=False, project=str(output.parent),
        name=output.name, exist_ok=False, verbose=True,
    )
    if Path(results.save_dir).resolve() != output:
        raise RuntimeError(f"Ultralytics wrote to unexpected output directory: {results.save_dir}")
    output.mkdir(parents=True, exist_ok=True)

    box = results.box
    class_ids = [int(c) for c in box.ap_class_index]
    if set(class_ids) != set(range(len(names))):
        raise ValueError(f"Test metrics do not include all six classes: {class_ids}")
    curve_x = np.asarray(box.px, dtype=float)
    p_curve = np.asarray(box.p_curve, dtype=float)
    r_curve = np.asarray(box.r_curve, dtype=float)
    per_class = []
    for i, class_id in enumerate(class_ids):
        p_at = float(np.interp(args.pr_conf, curve_x, p_curve[i]))
        r_at = float(np.interp(args.pr_conf, curve_x, r_curve[i]))
        per_class.append({
            "class_id": class_id, "class_name": names[class_id],
            "precision_at_best_f1": float(box.p[i]), "recall_at_best_f1": float(box.r[i]),
            "precision_at_conf_0_25": p_at, "recall_at_conf_0_25": r_at,
            "ap50": float(box.ap50[i]), "ap50_95": float(box.ap[i]),
            "test_ground_truth_instances": instance_counts[names[class_id]],
        })
    fixed_p = float(np.mean([r["precision_at_conf_0_25"] for r in per_class]))
    fixed_r = float(np.mean([r["recall_at_conf_0_25"] for r in per_class]))
    summary = {
        "checkpoint": str(weights), "checkpoint_sha256": sha256_file(weights),
        "dataset_yaml": str(data_path), "split": "test", "test_images": len(images),
        "test_instance_count": sum(instance_counts.values()),
        "test_empty_label_images": empty_labels,
        "test_instances_by_class": instance_counts,
        "group_leakage": False, "group_split_plan": str(plan_path),
        "evaluation_settings": {"task": "detect", "imgsz": args.imgsz, "batch": args.batch,
                                "device": args.device, "conf_for_map": args.conf,
                                "fixed_pr_confidence": args.pr_conf, "iou": args.iou,
                                "max_det": args.max_det, "plots": True,
                                "confusion_matrix_confidence": args.conf,
                                "confidence_curve_method": "Linear interpolation of Ultralytics per-class P/R curves at the fixed confidence threshold"},
        "overall": {"precision_at_best_f1": float(box.mp), "recall_at_best_f1": float(box.mr),
                    "precision_at_conf_0_25_macro": fixed_p, "recall_at_conf_0_25_macro": fixed_r,
                    "map50": float(box.map50), "map50_95": float(box.map)},
        "per_class": per_class,
        "ultralytics_version": ultralytics_version,
        "test_cache_before": cache_before,
        "preflight_prior_test_evaluation_artifacts_found": False,
        "one_time_final_test_evaluation": True,
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    matrix = np.asarray(results.confusion_matrix.matrix)
    labels = [*names, "background"]
    if matrix.shape != (len(labels), len(labels)):
        raise ValueError(f"Unexpected Ultralytics confusion matrix shape: {matrix.shape}")
    matrix_rows = []
    normalized_rows = []
    for row_id, predicted_name in enumerate(labels):
        matrix_rows.append({"predicted_class": predicted_name,
                            **{f"true_{labels[col_id]}": int(matrix[row_id, col_id])
                               for col_id in range(len(labels))}})
        col_sums = matrix.sum(axis=0)
        normalized_rows.append({"predicted_class": predicted_name,
                                **{f"true_{labels[col_id]}": (float(matrix[row_id, col_id] / col_sums[col_id])
                                   if col_sums[col_id] else 0.0)
                                   for col_id in range(len(labels))}})
    write_csv(output / "confusion_matrix_counts.csv", matrix_rows,
              ["predicted_class", *[f"true_{label}" for label in labels]])
    write_csv(output / "confusion_matrix_normalized.csv", normalized_rows,
              ["predicted_class", *[f"true_{label}" for label in labels]])
    write_csv(output / "per_class_metrics.csv", per_class, list(per_class[0]))
    (output / "evaluation_metrics.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    cache_after = {**cache_before, "sha256_after": sha256_file(cache_path)}
    if cache_after["sha256"] != cache_after["sha256_after"]:
        raise RuntimeError(f"Test label cache changed during evaluation: {cache_path}")
    summary["test_cache_after_sha256"] = cache_after["sha256_after"]
    (output / "evaluation_metrics.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# E00 final independent test evaluation", "",
        "## Protocol", "",
        f"- Checkpoint: `{weights}`",
        f"- Dataset: `{data_path}`; split: **test only**",
        f"- Test images: **{len(images)}**; test instances: **{sum(instance_counts.values())}**; empty-label images: {empty_labels}",
        f"- Ultralytics: {ultralytics_version}; image size {args.imgsz}; batch {args.batch}; device {args.device}",
        f"- Standard AP evaluation used `conf={args.conf}`, `iou={args.iou}`, `max_det={args.max_det}`.",
        f"- Fixed-threshold P/R are evaluated at confidence **{args.pr_conf}** via interpolation of Ultralytics class-wise confidence curves; the overall fixed-threshold values below are macro means across the six classes.",
        "- No prior E00 test-evaluation artifacts were found in the E00 experiment root. The output directory was absent before this one-time run. No training or tuning was performed.",
        "", "## Overall metrics", "",
        "| Metric | Result |", "|---|---:|",
        f"| Precision (Ultralytics max-F1 operating point) | {box.mp:.4f} |",
        f"| Recall (Ultralytics max-F1 operating point) | {box.mr:.4f} |",
        f"| Precision @ confidence {args.pr_conf:.2f} (macro) | {fixed_p:.4f} |",
        f"| Recall @ confidence {args.pr_conf:.2f} (macro) | {fixed_r:.4f} |",
        f"| mAP@0.50 | {box.map50:.4f} |",
        f"| mAP@0.50:0.95 | {box.map:.4f} |",
        "", "## Per-class metrics", "",
        "P/R at max-F1 are Ultralytics default reported operating-point metrics. Fixed-threshold P/R and AP metrics are shown separately.", "",
        "| Class | Test GT instances | P (max F1) | R (max F1) | P @ .25 | R @ .25 | AP50 | AP50–95 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in per_class:
        lines.append(f"| {row['class_name']} | {row['test_ground_truth_instances']} | {row['precision_at_best_f1']:.4f} | {row['recall_at_best_f1']:.4f} | {row['precision_at_conf_0_25']:.4f} | {row['recall_at_conf_0_25']:.4f} | {row['ap50']:.4f} | {row['ap50_95']:.4f} |")
    lines += ["", "## Confusion matrix", "",
              f"Ultralytics confusion matrices at `conf={args.conf}` are exported in `confusion_matrix_counts.csv` and `confusion_matrix_normalized.csv`; rows are predicted classes and columns are true classes, including background. Standard plots are in `confusion_matrix.png` and `confusion_matrix_normalized.png`.",
              "", "## Limitations", "",
              "This is a single final evaluation of the frozen E00 checkpoint on the held-out group-aware test split. The aggregate precision/recall values at max F1 are not the fixed-threshold metrics; confidence-0.25 metrics are interpolated from Ultralytics confidence curves. Results describe this split and label set only and should not be interpreted as performance on unseen acquisition dates. No test-informed model, threshold, or configuration changes should follow.",
              "", f"Evaluation artifacts: `{output}`.", ""]
    # The report is written to the repository only after the evaluation result
    # and cache-integrity check have both completed.
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Test images: {len(images)}; instances: {sum(instance_counts.values())}")
    print(f"P={box.mp:.4f} R={box.mr:.4f} mAP50={box.map50:.4f} mAP50-95={box.map:.4f}")
    print(f"P@{args.pr_conf:.2f}={fixed_p:.4f} R@{args.pr_conf:.2f}={fixed_r:.4f}")
    print(f"Artifacts: {output}")
    print(f"Report: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
