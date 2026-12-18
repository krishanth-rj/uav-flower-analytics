#!/usr/bin/env python3
"""Summarize E00 detection counts by acquisition-date folder (validation only)."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def date_sort_key(token: str):
    try:
        return (0, datetime.strptime(token, "%m%d%y"), token)
    except ValueError:
        return (1, token, token)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", required=True, type=Path, help="Generated group-aware dataset YAML")
    ap.add_argument("--split-plan", required=True, type=Path)
    ap.add_argument("--predictions", required=True, type=Path, help="Saved E00 validation predictions CSV")
    ap.add_argument("--prediction-summary", required=True, type=Path,
                    help="analysis_summary.json accompanying predictions.csv")
    ap.add_argument("--checkpoint", required=True, type=Path, help="E00 best.pt; used for provenance check only")
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--confidence", type=float, default=0.25)
    args = ap.parse_args()
    data_path = args.data.expanduser().resolve()
    split_path = args.split_plan.expanduser().resolve()
    predictions_path = args.predictions.expanduser().resolve()
    prediction_summary_path = args.prediction_summary.expanduser().resolve()
    checkpoint = args.checkpoint.expanduser().resolve()
    output = args.output.expanduser().resolve()
    for p in (data_path, split_path, predictions_path, prediction_summary_path, checkpoint):
        if not p.is_file():
            raise FileNotFoundError(p)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite temporal-analysis output: {output}")
    if not 0 <= args.confidence <= 1:
        ap.error("--confidence must be in [0, 1]")

    yaml_data = yaml.safe_load(data_path.read_text())
    names = yaml_data.get("names", {})
    if isinstance(names, dict):
        names = [names[k] for k in sorted(names, key=lambda k: int(k))]
    names = list(names)
    if len(names) != 6:
        raise ValueError(f"Expected six AriAplBud stages in data.yaml; got {names}")
    val_path = Path(yaml_data["val"]).expanduser()
    if not val_path.is_absolute():
        val_path = Path(yaml_data.get("path", data_path.parent)) / val_path
    val_root = val_path.resolve()
    val_images = {p.name: p for p in val_root.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES}
    if len(val_images) != 611:
        raise ValueError(f"Expected 611 validation images, found {len(val_images)}")

    split_rows = [r for r in read_csv(split_path) if r.get("split") == "val"]
    if len(split_rows) != 611:
        raise ValueError(f"Expected 611 validation rows in split plan, found {len(split_rows)}")
    date_by_image = {}
    for row in split_rows:
        image_name = Path(row["image_path"]).name
        if image_name in date_by_image:
            raise ValueError(f"Duplicate validation image in split plan: {image_name}")
        date_by_image[image_name] = Path(row["image_path"]).parent.name
    if set(date_by_image) != set(val_images):
        raise ValueError("Validation split-plan filenames do not match the validation image directory")
    dates = sorted(set(date_by_image.values()), key=date_sort_key)
    if len(dates) != 9:
        raise ValueError(f"Expected 9 validation acquisition-date folders, found {len(dates)}: {dates}")

    run_summary = json.loads(prediction_summary_path.read_text())
    if run_summary.get("split") != "val" or run_summary.get("validation_images") != 611:
        raise ValueError("Saved prediction metadata does not identify all 611 validation images")
    if Path(run_summary.get("checkpoint", "")).expanduser().resolve() != checkpoint:
        raise ValueError("Saved predictions were not produced by the specified E00 checkpoint")
    prediction_rows = read_csv(predictions_path)
    required = {"image", "class_id", "confidence", "x1", "y1", "x2", "y2"}
    if not prediction_rows or not required.issubset(prediction_rows[0]):
        raise ValueError(f"Prediction CSV must contain columns {sorted(required)}")

    image_counts = {image: Counter() for image in val_images}
    for row in prediction_rows:
        image = Path(row["image"]).name
        if image not in date_by_image:
            raise ValueError(f"Prediction row is not from validation split: {image}")
        if float(row["confidence"]) < args.confidence:
            continue
        class_id = int(float(row["class_id"]))
        if not 0 <= class_id < len(names):
            raise ValueError(f"Invalid class ID in predictions: {class_id}")
        image_counts[image][class_id] += 1

    date_counts = {date: Counter() for date in dates}
    date_images = Counter()
    image_rows = []
    for image in sorted(val_images):
        date = date_by_image[image]
        date_images[date] += 1
        count_map = image_counts[image]
        for class_id, count in count_map.items():
            date_counts[date][class_id] += count
        total = sum(count_map.values())
        image_rows.append({"image": image, "date_folder": date,
                           "total_detections_conf_ge_threshold": total,
                           **{names[c]: count_map[c] for c in range(len(names))}})

    total_by_date = {date: sum(date_counts[date].values()) for date in dates}
    total_all = sum(total_by_date.values())
    date_summary = []
    stage_long = []
    for date in dates:
        n_images = date_images[date]
        total = total_by_date[date]
        record = {"date_folder": date, "validation_images": n_images,
                  "total_detections": total, "detections_per_image": total / n_images if n_images else 0.0,
                  "share_of_all_detections": total / total_all if total_all else 0.0}
        for c, name in enumerate(names):
            count = date_counts[date][c]
            proportion = count / total if total else 0.0
            record[f"{name}_count"] = count
            record[f"{name}_proportion"] = proportion
            record[f"{name}_detections_per_image"] = count / n_images if n_images else 0.0
            stage_long.append({"date_folder": date, "stage_id": c, "stage": name,
                               "validation_images": n_images, "detection_count": count,
                               "proportion_of_date_detections": proportion,
                               "detections_per_validation_image": count / n_images if n_images else 0.0})
        date_summary.append(record)

    output.mkdir(parents=True)
    write_csv(output / "date_summary.csv", date_summary, list(date_summary[0]))
    write_csv(output / "stage_by_date.csv", stage_long, list(stage_long[0]))
    write_csv(output / "validation_image_counts.csv", image_rows, list(image_rows[0]))
    write_csv(output / "date_class_counts.csv",
              [{"date_folder": date, "stage": name, "detection_count": date_counts[date][c]}
               for date in dates for c, name in enumerate(names)],
              ["date_folder", "stage", "detection_count"])

    plt.rcParams.update({"figure.dpi": 150, "font.size": 9})
    x = list(range(len(dates)))
    labels = [datetime.strptime(d, "%m%d%y").strftime("%b %d") if date_sort_key(d)[0] == 0 else d for d in dates]
    colors = ["#4776b4", "#63a3cc", "#438a5e", "#e39470", "#cc4c48", "#8c6a9f"]

    fig, ax = plt.subplots(figsize=(11, 5.5))
    bottoms = [0] * len(dates)
    for c, name in enumerate(names):
        vals = [date_counts[d][c] for d in dates]
        ax.bar(x, vals, bottom=bottoms, label=name, color=colors[c], width=0.72)
        bottoms = [bottoms[i] + vals[i] for i in range(len(dates))]
    ax.set_xticks(x, labels, rotation=35, ha="right")
    ax.set_ylabel("E00 detections (confidence ≥ %.2f)" % args.confidence)
    ax.set_title("Validation detections by acquisition-date folder and stage")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.25), frameon=False)
    ax.grid(axis="y", alpha=0.22)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(output / "stage_detection_counts_by_date.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5.5))
    bottom = [0.0] * len(dates)
    for c, name in enumerate(names):
        vals = [date_counts[d][c] / total_by_date[d] if total_by_date[d] else 0 for d in dates]
        ax.bar(x, vals, bottom=bottom, label=name, color=colors[c], width=0.72)
        bottom = [bottom[i] + vals[i] for i in range(len(dates))]
    ax.set_xticks(x, labels, rotation=35, ha="right")
    ax.set_ylim(0, 1)
    ax.set_ylabel("Proportion of detections within date folder")
    ax.set_title("Predicted developmental-stage composition by date")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.25), frameon=False)
    ax.grid(axis="y", alpha=0.22)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(output / "stage_detection_proportions_by_date.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5.5))
    for c, name in enumerate(names):
        vals = [date_counts[d][c] / date_images[d] if date_images[d] else 0 for d in dates]
        ax.plot(x, vals, marker="o", linewidth=2, label=name, color=colors[c])
    ax.set_xticks(x, labels, rotation=35, ha="right")
    ax.set_ylabel("Detections per validation image")
    ax.set_title("Stage-wise image-space detection density across dates")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.25), frameon=False)
    ax.grid(alpha=0.25)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(output / "stage_density_per_validation_image.png")
    plt.close(fig)

    report_lines = [
        "# E00 temporal detection summary",
        "",
        "## Scope and method",
        "",
        f"This read-only analysis summarizes **{len(val_images)} validation images** from all **{len(dates)} acquisition-date folders**. It uses saved E00 predictions from the specified `best.pt` checkpoint and does not run new inference. Only predictions with confidence ≥ **{args.confidence:.2f}** are counted; each predicted box contributes one count to its stage. Counts are grouped by the image filename’s date-folder mapping in the group split plan.",
        "",
        "The quantities are **image-space detection counts and density**, not geographic mapping, plot-level abundance, or unique-flower counts. They are detections per validation image and can include model false positives or missed objects.",
        "",
        "## Results",
        "",
        f"Total predictions above threshold: **{total_all:,}** across {len(val_images)} validation images (**{total_all / len(val_images):.2f} detections per image**).",
        "",
        "| Date folder | Validation images | Detections | Detections/image | Stage proportions (tip / half-inch_green / tight_cluster / pink / bloom / petal_fall) |",
        "|---|---:|---:|---:|---|",
    ]
    sparse_dates = [d for d in dates if total_by_date[d] < 10]
    if sparse_dates:
        report_lines.insert(12, "Date folders with fewer than 10 detections have especially unstable proportions: " +
                            ", ".join(f"{d} ({total_by_date[d]} detection(s))" for d in sparse_dates) + ".")
    for row in date_summary:
        props = ", ".join(f"{row[f'{name}_proportion']:.1%}" for name in names)
        report_lines.append(f"| {row['date_folder']} | {row['validation_images']} | {row['total_detections']} | {row['detections_per_image']:.2f} | {props} |")
    report_lines += [
        "",
        "## Interpretation and limitations",
        "",
        "Differences across folders describe the E00 model’s predicted stage mix and detections per sampled validation image at this fixed confidence threshold. They do **not** establish biological growth or a temporal trajectory of the same flowers/trees. Images may depict different trees, viewpoints, sampling intensity, visibility, and class composition; moreover, date folders are represented across splits, so this is not unseen-date generalization. The large or small number of images in a date folder can change raw counts, which is why per-image density and stage proportions are reported alongside totals. No annotation was changed and no test-split data was accessed.",
        "",
        "## Files",
        "",
        "- `date_summary.csv`: one row per date, including stage counts, proportions, and detections per image.",
        "- `stage_by_date.csv`: tidy long-form date-by-stage summary.",
        "- `date_class_counts.csv`: date/stage detection counts.",
        "- `validation_image_counts.csv`: per-image detection counts.",
        "- `stage_detection_counts_by_date.png`, `stage_detection_proportions_by_date.png`, and `stage_density_per_validation_image.png`.",
        "- `run_metadata.json`: inputs, checkpoint, split, threshold, and class mapping.",
        "",
    ]
    (output / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    (output / "run_metadata.json").write_text(json.dumps({
        "analysis": "temporal image-space detection density; not geographic mapping",
        "split": "validation", "validation_images": len(val_images),
        "date_folders": dates, "confidence_threshold": args.confidence,
        "checkpoint": str(checkpoint), "dataset_yaml": str(data_path),
        "split_plan": str(split_path), "predictions_csv": str(predictions_path),
        "prediction_summary": str(prediction_summary_path), "class_names": names,
        "new_inference_run": False,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Validation images: {len(val_images)}; date folders: {len(dates)}")
    print(f"Total detections at conf≥{args.confidence:.2f}: {total_all}")
    print(f"Output: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
