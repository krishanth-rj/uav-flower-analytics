#!/usr/bin/env python3
"""Compare completed manual cell counts with saved E00 cell predictions."""
from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manual", required=True, type=Path, help="Completed manual template CSV")
    ap.add_argument("--predictions", required=True, type=Path, help="e00_predicted_cell_counts.csv")
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    manual_path, pred_path, output = (p.expanduser().resolve() for p in (args.manual, args.predictions, args.output))
    manual, predicted = read_rows(manual_path), read_rows(pred_path)
    required_manual = {"image_filename", "cell_id", "manual_gt_count"}
    required_pred = {"image_filename", "cell_id", "e00_predicted_count"}
    if not manual or not required_manual.issubset(manual[0]):
        raise ValueError(f"Manual CSV must contain {sorted(required_manual)}")
    if not predicted or not required_pred.issubset(predicted[0]):
        raise ValueError(f"Prediction CSV must contain {sorted(required_pred)}")

    def indexed(rows: list[dict[str, str]], value_key: str, source: str) -> dict[tuple[str, str], int]:
        result = {}
        missing = []
        for row in rows:
            key = (row["image_filename"], row["cell_id"].zfill(2))
            raw = row.get(value_key, "").strip()
            if raw == "":
                missing.append(key)
                continue
            try:
                value = int(raw)
            except ValueError as exc:
                raise ValueError(f"Non-integer {source} count for {key}: {raw!r}") from exc
            if value < 0:
                raise ValueError(f"Negative {source} count for {key}: {value}")
            if key in result:
                raise ValueError(f"Duplicate {source} cell row: {key}")
            result[key] = value
        if missing:
            examples = ", ".join(f"{i}/cell {c}" for i, c in missing[:5])
            raise ValueError(f"{len(missing)} blank {source} count(s); fill every cell first. Examples: {examples}")
        return result

    manual_values = indexed(manual, "manual_gt_count", "manual")
    predicted_values = indexed(predicted, "e00_predicted_count", "E00")
    if set(manual_values) != set(predicted_values):
        raise ValueError("Manual and E00 CSVs do not contain exactly the same image/cell keys")
    expected_cells = {f"{i:02d}" for i in range(1, 65)}
    cells_by_image = defaultdict(set)
    for image, cell in manual_values:
        cells_by_image[image].add(cell)
    invalid_images = [image for image, cells in cells_by_image.items() if cells != expected_cells]
    if invalid_images:
        raise ValueError(f"Each image must contain exactly cell IDs 01–64; invalid: {invalid_images[:5]}")
    by_image = defaultdict(lambda: {"manual": 0, "predicted": 0, "cells": 0})
    cell_rows = []
    manual_meta = {(r["image_filename"], r["cell_id"].zfill(2)): r for r in manual}
    for key in sorted(manual_values):
        image, cell = key
        gt, pred = manual_values[key], predicted_values[key]
        error = pred - gt
        by_image[image]["manual"] += gt
        by_image[image]["predicted"] += pred
        by_image[image]["cells"] += 1
        source = manual_meta[key]
        cell_rows.append({"sample_id": source.get("sample_id", ""), "image_filename": image,
                          "cell_id": cell, "manual_gt_count": gt, "e00_predicted_count": pred,
                          "prediction_minus_manual": error, "absolute_error": abs(error)})
    for image, values in by_image.items():
        if values["cells"] != 64:
            raise ValueError(f"Expected 64 grid cells for {image}, found {values['cells']}")
    image_rows = []
    errors = []
    for image in sorted(by_image):
        values = by_image[image]
        error = values["predicted"] - values["manual"]
        errors.append(error)
        image_rows.append({"image_filename": image, "manual_total": values["manual"],
                           "e00_predicted_total": values["predicted"],
                           "prediction_minus_manual": error, "absolute_error": abs(error)})
    n = len(errors)
    image_mae = sum(abs(e) for e in errors) / n
    image_rmse = math.sqrt(sum(e * e for e in errors) / n)
    count_bias = sum(errors) / n
    cell_mae = sum(r["absolute_error"] for r in cell_rows) / len(cell_rows)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite results directory: {output}")
    output.mkdir(parents=True)
    save_csv(output / "image_level_comparison.csv", image_rows,
             ["image_filename", "manual_total", "e00_predicted_total", "prediction_minus_manual", "absolute_error"])
    save_csv(output / "cell_level_comparison.csv", cell_rows,
             ["sample_id", "image_filename", "cell_id", "manual_gt_count", "e00_predicted_count",
              "prediction_minus_manual", "absolute_error"])
    report = f"""# Manual-reference image-space density comparison\n\nThis compares saved E00 validation detections with manually counted grid cells. It measures **image-space density**, not geographic mapping.\n\n- Images compared: {n}\n- Grid: 8×8 ({len(cell_rows)} cells)\n- Image-level MAE (total count per image): {image_mae:.4f}\n- Image-level RMSE (total count per image): {image_rmse:.4f}\n- Count bias, E00 prediction minus manual count: {count_bias:.4f}\n- Cell-level MAE (pooled over all cells): {cell_mae:.4f}\n- Manual total across images: {sum(r['manual_total'] for r in image_rows)}\n- E00 predicted total across images: {sum(r['e00_predicted_total'] for r in image_rows)}\n\nThese statistics apply only to the deterministic 10-image, date-stratified validation sample. They are not dataset-wide estimates and are sensitive to the specified object-counting protocol and confidence threshold used to prepare E00 counts.\n"""
    (output / "comparison_report.md").write_text(report, encoding="utf-8")
    print(f"Images compared: {n}; cells: {len(cell_rows)}")
    print(f"Image MAE={image_mae:.4f}; RMSE={image_rmse:.4f}; bias={count_bias:.4f}; cell MAE={cell_mae:.4f}")
    print(f"Results: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
