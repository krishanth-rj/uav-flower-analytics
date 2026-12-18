#!/usr/bin/env python3
"""Prepare a blinded, date-stratified manual cell-count reference set."""
from __future__ import annotations

import argparse
import csv
import json
import platform
import random
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
GRID = 8


def font(size: int) -> ImageFont.ImageFont:
    for name in ("Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def save_numbered_preview(source: Path, destination: Path) -> None:
    image = Image.open(source).convert("RGB")
    width, height = image.size
    header = 94
    canvas = Image.new("RGB", (width, height + header), (24, 24, 24))
    canvas.paste(image, (0, header))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.text((12, 8), f"{source.name} | image-space manual count grid", fill="white", font=font(25))
    draw.text((12, 43), "Cells numbered 01–64, left-to-right then top-to-bottom. Count each visible target once by center.",
              fill=(230, 230, 230), font=font(19))
    for c in range(GRID + 1):
        x = round(c * width / GRID)
        draw.line((x, header, x, header + height), fill=(255, 255, 255, 220), width=2)
    for r in range(GRID + 1):
        y = header + round(r * height / GRID)
        draw.line((0, y, width, y), fill=(255, 255, 255, 220), width=2)
    label_font = font(max(18, min(width, height) // 45))
    for r in range(GRID):
        for c in range(GRID):
            cell_id = r * GRID + c + 1
            x, y = round(c * width / GRID) + 8, header + round(r * height / GRID) + 7
            label = f"{cell_id:02d}"
            bounds = draw.textbbox((x, y), label, font=label_font)
            draw.rounded_rectangle((bounds[0] - 5, bounds[1] - 3, bounds[2] + 5, bounds[3] + 3),
                                   radius=4, fill=(0, 0, 0, 175))
            draw.text((x, y), label, font=label_font, fill="white")
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination, quality=94)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", required=True, type=Path, help="Generated group-aware data.yaml")
    ap.add_argument("--split-plan", required=True, type=Path)
    ap.add_argument("--predictions", required=True, type=Path,
                    help="Saved E00 validation predictions CSV; no inference is run")
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--sample-size", type=int, default=10)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--grid-size", type=int, default=8)
    ap.add_argument("--confidence", type=float, default=0.25)
    args = ap.parse_args()
    if args.grid_size != GRID:
        ap.error("Manual reference previews currently use the requested 8×8 grid")
    if args.sample_size < 1:
        ap.error("--sample-size must be positive")
    data_path = args.data.expanduser().resolve()
    data = yaml.safe_load(data_path.read_text())
    val = Path(data["val"]).expanduser()
    if not val.is_absolute():
        val = Path(data.get("path", data_path.parent)) / val
    val_root = val.resolve()
    images = {p.name: p for p in val_root.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES}
    split_rows = [r for r in read_csv(args.split_plan.expanduser().resolve()) if r["split"] == "val"]
    date_for = {Path(r["image_path"]).name: Path(r["image_path"]).parent.name for r in split_rows}
    if len(images) != len(split_rows) or set(images) != set(date_for):
        raise ValueError("Validation images do not exactly match the validation rows in the split plan")
    strata: dict[str, list[str]] = defaultdict(list)
    for name in sorted(images):
        strata[date_for[name]].append(name)
    if args.sample_size < len(strata):
        raise ValueError(f"Sample size {args.sample_size} is less than {len(strata)} validation date strata")

    rng = random.Random(args.seed)
    chosen: list[str] = []
    remaining_by_date: dict[str, list[str]] = {}
    for date in sorted(strata):
        choices = sorted(strata[date])
        picked = rng.choice(choices)
        chosen.append(picked)
        remaining_by_date[date] = [x for x in choices if x != picked]
    # Cover every date once; allocate any remaining slots by a deterministic
    # random draw weighted by the number of unsampled images in each date.
    while len(chosen) < args.sample_size:
        dates = [d for d in sorted(remaining_by_date) if remaining_by_date[d]]
        date = rng.choices(dates, weights=[len(remaining_by_date[d]) for d in dates], k=1)[0]
        picked = rng.choice(remaining_by_date[date])
        chosen.append(picked)
        remaining_by_date[date].remove(picked)

    predictions_path = args.predictions.expanduser().resolve()
    summary_path = predictions_path.parent / "analysis_summary.json"
    source_summary = json.loads(summary_path.read_text()) if summary_path.is_file() else {}
    predictions = read_csv(predictions_path)
    required = {"image", "confidence", "x1", "y1", "x2", "y2"}
    if predictions and not required.issubset(predictions[0]):
        raise ValueError(f"Saved predictions CSV needs columns: {sorted(required)}")
    if not predictions:
        raise ValueError("Saved predictions CSV is empty")
    output = args.output.expanduser().resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite output directory: {output}")
    output.mkdir(parents=True)

    pred_grid = {name: [[0] * GRID for _ in range(GRID)] for name in chosen}
    for p in predictions:
        name = Path(p["image"]).name
        if name not in pred_grid or float(p["confidence"]) < args.confidence:
            continue
        with Image.open(images[name]) as im:
            width, height = im.size
        cx, cy = (float(p["x1"]) + float(p["x2"])) / 2, (float(p["y1"]) + float(p["y2"])) / 2
        col = min(GRID - 1, max(0, int(cx / width * GRID)))
        row = min(GRID - 1, max(0, int(cy / height * GRID)))
        pred_grid[name][row][col] += 1

    sample_rows, manual_rows, model_rows = [], [], []
    for i, name in enumerate(chosen, 1):
        date = date_for[name]
        image_id = f"S{i:02d}"
        with Image.open(images[name]) as im:
            width, height = im.size
        preview = output / "previews" / f"{image_id}_{Path(name).stem}_numbered_grid.jpg"
        save_numbered_preview(images[name], preview)
        sample_rows.append({"sample_id": image_id, "image_filename": name, "date_folder": date,
                            "image_path": str(images[name]), "preview_path": str(preview),
                            "width": width, "height": height})
        for row in range(GRID):
            for col in range(GRID):
                cell_id = row * GRID + col + 1
                common = {"sample_id": image_id, "image_filename": name, "date_folder": date,
                          "row": row + 1, "column": col + 1, "cell_id": f"{cell_id:02d}"}
                manual_rows.append({**common, "manual_gt_count": ""})
                model_rows.append({**common, "e00_predicted_count": pred_grid[name][row][col]})
    for file_name, rows in (("sample_manifest.csv", sample_rows),
                            ("manual_cell_counts_template.csv", manual_rows),
                            ("e00_predicted_cell_counts.csv", model_rows)):
        with (output / file_name).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    date_counts = Counter(r["date_folder"] for r in sample_rows)
    (output / "README.md").write_text(f"""# Manual image-space density reference set\n\nThis package supports a small manual-reference comparison for E00 object detections. It measures **image-space density**, not geographic mapping.\n\n- Validation-only sample: {len(sample_rows)} images from {len(strata)} date folders.\n- Sampling: deterministic random seed {args.seed}; one random validation image per date stratum, then remaining slot(s) sampled randomly with probability proportional to remaining date-folder image counts.\n- Grid: {GRID}×{GRID}; cell IDs 01–64 in row-major order (top-left to bottom-right).\n- E00 count confidence threshold: {args.confidence:.2f}; detections counted by box-center cell.\n- The numbered previews intentionally do not show model counts, to reduce reviewer anchoring.\n- Date allocation: {dict(sorted(date_counts.items()))}.\n\n## Manual annotation procedure\n\n1. Open each preview at full resolution. Count every visible target instance once, assigning it to the cell containing its center. Use the same object definition and inclusion policy across all images; count partially visible objects only if they meet your project’s agreed inclusion criteria.\n2. Enter a nonnegative integer in `manual_gt_count` for all 64 rows per image in `manual_cell_counts_template.csv`; enter 0 for empty cells. Do not reorder rows or change identifiers. Save a copy as `manual_cell_counts_completed.csv`.\n3. Run the comparison command in the project instructions. The predicted counts are stored separately in `e00_predicted_cell_counts.csv`; do not use them while creating the manual reference.\n\nMetrics will describe only this curated 10-image sample and must not be interpreted as dataset-wide accuracy.\n""", encoding="utf-8")
    (output / "comparison_report_pending.md").write_text("""# Manual-reference comparison: pending\n\nNo manual cell counts have been entered yet, so MAE, RMSE, count bias, and cell-level MAE cannot be calculated without inventing reference data. Fill `manual_cell_counts_template.csv` and run `scripts/compare_manual_density.py`; it will create the results report.\n\nThis is image-space detection-density analysis, not geographic mapping.\n""", encoding="utf-8")
    (output / "run_metadata.json").write_text(json.dumps({
        "analysis": "image-space density manual-reference preparation; not geographic mapping",
        "split": "validation", "sample_size": len(sample_rows), "seed": args.seed,
        "date_strata_count": len(strata), "date_stratified_sample_counts": dict(sorted(date_counts.items())),
        "grid_rows": GRID, "grid_columns": GRID, "cell_numbering": "row-major, 01 top-left through 64 bottom-right",
        "confidence_threshold": args.confidence,
        "source_prediction_inference": {"confidence_floor": 0.001, "nms_iou": 0.70, "max_det": 300},
        "python_version": platform.python_version(),
        "e00_checkpoint": source_summary.get("checkpoint"),
        "source_prediction_analysis_summary": str(summary_path) if summary_path.is_file() else None,
        "predictions_source": str(predictions_path),
        "dataset_yaml": str(data_path), "split_plan": str(args.split_plan.expanduser().resolve()),
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Selected {len(sample_rows)} validation images across {len(strata)} date folders; seed={args.seed}")
    print(f"Output directory: {output}")
    print(f"Manual template rows: {len(manual_rows)}; predicted count rows: {len(model_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
