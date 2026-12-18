#!/usr/bin/env python3
"""Read-only quantitative and visual error analysis for E00 validation data."""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.training.experiment_launcher import resolve_split_path

NAMES = ["tip", "half-inch_green", "tight_cluster", "pink", "bloom", "petal_fall"]
SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
PRED_CONF = 0.001
REPORT_CONF = 0.25
MATCH_IOU = 0.50
INPUT_SIZE = 640


def read_labels(path: Path, width: int, height: int) -> list[dict[str, Any]]:
    boxes = []
    if not path.is_file():
        raise FileNotFoundError(f"Missing validation label: {path}")
    for line_no, line in enumerate(path.read_text().splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) != 5:
            raise ValueError(f"Expected detection label with 5 fields at {path}:{line_no}")
        cls, xc, yc, bw, bh = map(float, fields)
        cls = int(cls)
        if cls < 0 or cls >= len(NAMES):
            raise ValueError(f"Class ID out of range at {path}:{line_no}: {cls}")
        boxes.append({
            "class_id": cls,
            "xyxy": [(xc - bw / 2) * width, (yc - bh / 2) * height,
                     (xc + bw / 2) * width, (yc + bh / 2) * height],
        })
    return boxes


def box_iou(a: list[float], b: list[float]) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    denom = area_a + area_b - inter
    return inter / denom if denom else 0.0


def match_boxes(gt: list[dict[str, Any]], pred: list[dict[str, Any]], threshold: float,
                *, same_class: bool = False) -> tuple[list[dict[str, Any]], list[int], list[int]]:
    unmatched_gt = set(range(len(gt)))
    matches = []
    unmatched_pred = []
    for pi in sorted(range(len(pred)), key=lambda i: (-pred[i]["confidence"], i)):
        candidates = []
        for gi in unmatched_gt:
            if same_class and pred[pi]["class_id"] != gt[gi]["class_id"]:
                continue
            overlap = box_iou(pred[pi]["xyxy"], gt[gi]["xyxy"])
            candidates.append((overlap, gi))
        overlap, gi = max(candidates, default=(0.0, -1))
        if overlap >= threshold:
            unmatched_gt.remove(gi)
            matches.append({"gt_index": gi, "pred_index": pi, "iou": overlap})
        else:
            unmatched_pred.append(pi)
    return matches, sorted(unmatched_gt), unmatched_pred


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str] | None = None) -> None:
    if columns is None:
        columns = list(rows[0]) if rows else []
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def choose_spread(rows: list[dict[str, Any]], limit: int, *, date_key: str = "date") -> list[dict[str, Any]]:
    """Deterministic date-diverse selection, then fill remaining slots in order."""
    chosen, seen, dates = [], set(), set()
    for row in rows:
        key = row["image"]
        if key not in seen and row.get(date_key) not in dates:
            chosen.append(row); seen.add(key); dates.add(row.get(date_key))
            if len(chosen) >= limit:
                return chosen
    for row in rows:
        key = row["image"]
        if key not in seen:
            chosen.append(row); seen.add(key)
            if len(chosen) >= limit:
                break
    return chosen


def dashed_rect(draw: ImageDraw.ImageDraw, box: list[float], color: tuple[int, int, int], width: int = 4) -> None:
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    dash, gap = 14, 8
    for x in range(x1, x2, dash + gap):
        draw.line((x, y1, min(x + dash, x2), y1), fill=color, width=width)
        draw.line((x, y2, min(x + dash, x2), y2), fill=color, width=width)
    for y in range(y1, y2, dash + gap):
        draw.line((x1, y, x1, min(y + dash, y2)), fill=color, width=width)
        draw.line((x2, y, x2, min(y + dash, y2)), fill=color, width=width)


def annotate_image(image_path: Path, gt: list[dict[str, Any]], pred: list[dict[str, Any]],
                   header: str, output: Path) -> None:
    image = Image.open(image_path).convert("RGB")
    width, height = image.size
    header_height = 64
    canvas = Image.new("RGB", (width, height + header_height), (25, 25, 25))
    canvas.paste(image, (0, header_height))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("Arial.ttf", max(16, min(26, width // 45)))
        small = ImageFont.truetype("Arial.ttf", max(14, min(22, width // 55)))
    except OSError:
        font = ImageFont.load_default()
        small = ImageFont.load_default()
    draw.text((12, 7), header, fill="white", font=font)
    draw.line((14, 46, 62, 46), fill=(0, 230, 70), width=4)
    draw.text((70, 35), "GT solid", fill=(255, 255, 255), font=small)
    for x in range(250, 298, 12):
        draw.line((x, 46, x + 6, 46), fill=(235, 0, 220), width=4)
    draw.text((306, 35), f"Prediction dashed, conf ≥ {REPORT_CONF}", fill=(255, 255, 255), font=small)
    green, magenta = (0, 230, 70), (235, 0, 220)
    for box in gt:
        xyxy = [v + (header_height if j in (1, 3) else 0) for j, v in enumerate(box["xyxy"])]
        draw.rectangle(xyxy, outline=green, width=4)
        label = f"GT {NAMES[box['class_id']]} ({box['class_id']})"
        tx, ty = max(2, int(xyxy[0])), max(header_height, int(xyxy[1]) - 23)
        draw.rectangle((tx, ty, tx + int(draw.textlength(label, font=small)) + 6, ty + 22), fill=(0, 70, 20))
        draw.text((tx + 3, ty + 2), label, fill="white", font=small)
    for box in pred:
        xyxy = [v + (header_height if j in (1, 3) else 0) for j, v in enumerate(box["xyxy"])]
        dashed_rect(draw, xyxy, magenta, 4)
        label = f"Pred {NAMES[box['class_id']]} ({box['class_id']}) {box['confidence']:.2f}"
        tx, ty = max(2, int(xyxy[0])), min(height + header_height - 24, int(xyxy[1]) + 2)
        draw.rectangle((tx, ty, tx + int(draw.textlength(label, font=small)) + 6, ty + 22), fill=(90, 0, 80))
        draw.text((tx + 3, ty + 2), label, fill="white", font=small)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, quality=94, subsampling=0)


def contact_sheet(records: list[dict[str, Any]], root: Path, output: Path, columns: int = 3) -> None:
    if not records:
        return
    cell_w, cell_h, caption_h = 480, 360, 44
    rows = math.ceil(len(records) / columns)
    sheet = Image.new("RGB", (columns * cell_w, rows * (cell_h + caption_h)), "white")
    draw = ImageDraw.Draw(sheet)
    for index, row in enumerate(records):
        img = Image.open(root / row["visual_path"]).convert("RGB")
        img.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
        x = (index % columns) * cell_w + (cell_w - img.width) // 2
        y = (index // columns) * (cell_h + caption_h) + (cell_h - img.height) // 2
        sheet.paste(img, (x, y))
        caption_y = (index // columns) * (cell_h + caption_h) + cell_h
        categories = row.get("categories", row.get("review_categories", ""))
        if isinstance(categories, str):
            categories = [item for item in categories.split(";") if item]
        caption = f"{row['image']} | {', '.join(categories)}"
        draw.text(((index % columns) * cell_w + 7, caption_y + 3), caption[:75], fill="black")
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, quality=92)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--split-plan", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--device", default="mps")
    parser.add_argument("--imgsz", type=int, default=640)
    args = parser.parse_args()

    data_path = Path(args.data).expanduser().resolve()
    data = yaml.safe_load(data_path.read_text())
    names = data.get("names")
    if isinstance(names, dict):
        names = [names[k] for k in sorted(names, key=lambda k: int(k))]
    if names != NAMES:
        raise ValueError(f"Unexpected class mapping: {names}")
    val_root = resolve_split_path(data_path, "val")
    images = sorted(p for p in val_root.rglob("*") if p.is_file() and p.suffix.lower() in SUFFIXES)
    if len(images) != 611:
        raise ValueError(f"Expected 611 validation images, found {len(images)}")
    output = Path(args.output).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=False)
    for subdir in ("visual_examples/individual", "visual_examples/contact_sheets", "metrics"):
        (output / subdir).mkdir(parents=True, exist_ok=True)

    split_records = {}
    with Path(args.split_plan).expanduser().open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = Path(row["image_path"]).name
            split_records[key] = row
    for image in images:
        row = split_records.get(image.name)
        if row is None or row["split"] != "val":
            raise ValueError(f"Image missing from validation split plan: {image.name}")

    label_root = data_path.parent / "labels" / "val"
    ground_truth: dict[str, list[dict[str, Any]]] = {}
    image_sizes = {}
    for image in images:
        with Image.open(image) as im:
            width, height = im.size
        image_sizes[image.name] = (width, height)
        ground_truth[image.name] = read_labels(label_root / f"{image.stem}.txt", width, height)

    from ultralytics import YOLO
    model = YOLO(args.weights)
    # Passing the validation directory makes Ultralytics preserve each source
    # filename in Results.path; an explicit path list is renamed image0.jpg.
    results = model.predict(source=str(val_root), imgsz=args.imgsz, batch=16,
                            device=args.device, conf=PRED_CONF, iou=0.7, max_det=300,
                            stream=True, verbose=False, save=False)
    predictions: dict[str, list[dict[str, Any]]] = {}
    prediction_rows = []
    for result in results:
        key = Path(result.path).name
        if key not in ground_truth:
            raise ValueError(f"Inference returned an image outside validation set: {key}")
        boxes = []
        if result.boxes is not None:
            xyxy = result.boxes.xyxy.cpu().tolist()
            cls = result.boxes.cls.cpu().tolist()
            conf = result.boxes.conf.cpu().tolist()
            boxes = [{"class_id": int(c), "confidence": float(s), "xyxy": [float(v) for v in b]}
                     for b, c, s in zip(xyxy, cls, conf)]
        predictions[key] = boxes
        for box in boxes:
            prediction_rows.append({"image": key, "class_id": box["class_id"],
                                    "class_name": NAMES[box["class_id"]], "confidence": box["confidence"],
                                    "x1": box["xyxy"][0], "y1": box["xyxy"][1],
                                    "x2": box["xyxy"][2], "y2": box["xyxy"][3]})
    if set(predictions) != set(ground_truth):
        raise ValueError(f"Inference image count mismatch: {len(predictions)} predictions for {len(ground_truth)} GT")
    write_csv(output / "metrics/predictions.csv", prediction_rows,
              ["image", "class_id", "class_name", "confidence", "x1", "y1", "x2", "y2"])

    class_tp, class_fp, class_fn = Counter(), Counter(), Counter()
    class_tp75, class_fp75, class_fn75 = Counter(), Counter(), Counter()
    background_fp = Counter()
    confusion = Counter()
    outcome_by_pred: dict[tuple[str, int], str] = {}
    outcome_by_gt: dict[tuple[str, int], str] = {}
    match_rows = []
    date_stats = defaultdict(lambda: {"images": 0, "gt": 0, "tp": 0, "fn": 0, "fp": 0, "confusions": 0})
    image_summaries = {}
    for image in images:
        key = image.name
        gt = ground_truth[key]
        # Split-plan image_path points to the original date folder; generated
        # images all sit under a shared "images/val" directory.
        date = Path(split_records[key]["image_path"]).parent.name
        all_predictions = predictions[key]
        active = [p for p in all_predictions if p["confidence"] >= REPORT_CONF]
        matches, unmatched_gt, unmatched_pred = match_boxes(gt, active, MATCH_IOU)
        date_stats[date]["images"] += 1
        date_stats[date]["gt"] += len(gt)
        # Per-class precision/recall use same-class one-to-one matching.
        # Class-agnostic matching below is reserved for confusion diagnosis.
        same_matches, same_unmatched_gt, same_unmatched_pred = match_boxes(
            gt, active, MATCH_IOU, same_class=True)
        for m in same_matches:
            class_tp[gt[m["gt_index"]]["class_id"]] += 1
            date_stats[date]["tp"] += 1
        for gi in same_unmatched_gt:
            class_fn[gt[gi]["class_id"]] += 1
            date_stats[date]["fn"] += 1
        for pi in same_unmatched_pred:
            c = active[pi]["class_id"]
            class_fp[c] += 1
            date_stats[date]["fp"] += 1
        matches75, unmatched_gt75, unmatched_pred75 = match_boxes(
            gt, active, 0.75, same_class=True)
        for m in matches75:
            class_tp75[gt[m["gt_index"]]["class_id"]] += 1
        for gi in unmatched_gt75:
            class_fn75[gt[gi]["class_id"]] += 1
        for pi in unmatched_pred75:
            class_fp75[active[pi]["class_id"]] += 1
        for match in matches:
            g = gt[match["gt_index"]]
            p = active[match["pred_index"]]
            if g["class_id"] == p["class_id"]:
                status = "correct"
            else:
                status = "confusion"
                confusion[(g["class_id"], p["class_id"])] += 1
                date_stats[date]["confusions"] += 1
            outcome_by_pred[(key, match["pred_index"])] = status
            outcome_by_gt[(key, match["gt_index"])] = status
            match_rows.append({"image": key, "gt_class": NAMES[g["class_id"]],
                               "pred_class": NAMES[p["class_id"]], "confidence": p["confidence"],
                               "iou": match["iou"], "status": status})
        for gi in unmatched_gt:
            g = gt[gi]
            outcome_by_gt[(key, gi)] = "missed"
        for pi in unmatched_pred:
            outcome_by_pred[(key, pi)] = "false_positive"
            background_fp[active[pi]["class_id"]] += 1
        image_summaries[key] = {"date": date, "gt": gt, "active": active, "matches": matches,
                                "unmatched_gt": unmatched_gt, "unmatched_pred": unmatched_pred}

    class_rows = []
    confusion_rows = []
    for c, name in enumerate(NAMES):
        gt_count = sum(1 for boxes in ground_truth.values() for b in boxes if b["class_id"] == c)
        pred_count = sum(1 for boxes in predictions.values() for b in boxes
                         if b["class_id"] == c and b["confidence"] >= REPORT_CONF)
        tp, fp, fn = class_tp[c], class_fp[c], class_fn[c]
        class_rows.append({"class_id": c, "class_name": name, "gt_instances": gt_count,
                           "predictions_conf_ge_0_25": pred_count, "tp_iou50": tp,
                           "fp_iou50": fp, "fn_iou50": fn,
                           "precision_iou50_conf0_25": tp / (tp + fp) if tp + fp else 0.0,
                           "recall_iou50_conf0_25": tp / (tp + fn) if tp + fn else 0.0,
                           "tp_iou75": class_tp75[c], "fp_iou75": class_fp75[c],
                           "fn_iou75": class_fn75[c],
                           "recall_iou75_conf0_25": class_tp75[c] / (class_tp75[c] + class_fn75[c]) if class_tp75[c] + class_fn75[c] else 0.0})
        confusion_rows.append({"true_class": name, **{pred_name: confusion[(c, j)] for j, pred_name in enumerate(NAMES)},
                               "background_fn": sum(1 for key, gi in outcome_by_gt if ground_truth[key][gi]["class_id"] == c and outcome_by_gt[(key, gi)] == "missed")})
    write_csv(output / "metrics/class_metrics_iou50_conf025.csv", class_rows)

    matrix = []
    for c, name in enumerate(NAMES):
        row = {"true_class": name, **{NAMES[j]: confusion[(c, j)] for j in range(len(NAMES))},
               "background_fn": sum(1 for (key, gi), status in outcome_by_gt.items()
                                     if ground_truth[key][gi]["class_id"] == c and status == "missed")}
        matrix.append(row)
    fp_row = {"true_class": "background_fp", **{NAMES[j]: background_fp[j]
                                                   for j in range(len(NAMES))}, "background_fn": 0}
    matrix.append(fp_row)
    write_csv(output / "metrics/confusion_matrix_iou50_conf025.csv", matrix)
    write_csv(output / "metrics/matched_detections.csv", match_rows)

    # Confidence distributions by predicted class and error outcome, using all detections >= .001.
    conf_groups = defaultdict(list)
    for image in images:
        key = image.name
        active = image_summaries[key]["active"]
        active_ids = {id(p): i for i, p in enumerate(active)}
        for pi, pred in enumerate(predictions[key]):
            if pred["confidence"] < PRED_CONF:
                continue
            status = "below_report_threshold"
            if pred["confidence"] >= REPORT_CONF:
                status = outcome_by_pred.get((key, active_ids.get(id(pred), -1)), "false_positive")
            conf_groups[(pred["class_id"], status)].append(pred["confidence"])
    confidence_rows = []
    for (c, status), values in sorted(conf_groups.items()):
        ordered = sorted(values)
        def quantile(q: float) -> float:
            return ordered[min(len(ordered) - 1, int((len(ordered) - 1) * q))]
        confidence_rows.append({"class_id": c, "class_name": NAMES[c], "prediction_status": status,
                                "count": len(values), "mean_confidence": sum(values) / len(values),
                                "median_confidence": quantile(0.5), "q25": quantile(0.25), "q75": quantile(0.75)})
    write_csv(output / "metrics/confidence_distributions.csv", confidence_rows)

    # Per-class recall by scaled box-area bins; all scaling is to a nominal 640-pixel input.
    size_counts = defaultdict(lambda: {"gt": 0, "correct": 0})
    for image in images:
        key = image.name
        width, height = image_sizes[key]
        scale = INPUT_SIZE / max(width, height)
        same_matches, _, _ = match_boxes(ground_truth[key],
                                         [p for p in predictions[key] if p["confidence"] >= REPORT_CONF],
                                         MATCH_IOU, same_class=True)
        matched_gt = {m["gt_index"] for m in same_matches}
        for gi, g in enumerate(ground_truth[key]):
            x1, y1, x2, y2 = g["xyxy"]
            area = max(0, (x2 - x1) * scale) * max(0, (y2 - y1) * scale)
            size_bin = "small_lt_32sqpx" if area < 32 ** 2 else ("medium_32_to_96sqpx" if area < 96 ** 2 else "large_ge_96sqpx")
            row = size_counts[(g["class_id"], size_bin)]
            row["gt"] += 1
            if gi in matched_gt:
                row["correct"] += 1
    size_rows = [{"class_id": c, "class_name": NAMES[c], "size_bin": b, **vals,
                  "recall_iou50_conf0_25": vals["correct"] / vals["gt"] if vals["gt"] else None}
                 for (c, b), vals in sorted(size_counts.items())]
    write_csv(output / "metrics/object_size_recall.csv", size_rows)

    date_rows = []
    for date, stats in sorted(date_stats.items()):
        date_rows.append({"date_folder": date, **stats,
                          "recall_iou50_conf0_25": stats["tp"] / stats["gt"] if stats["gt"] else None,
                          "false_positives_per_image": stats["fp"] / stats["images"] if stats["images"] else None})
    write_csv(output / "metrics/date_metrics.csv", date_rows)

    # Training/validation class balance is measured from labels, not inferred
    # from prediction behavior. Also report image dimensions in validation.
    train_label_root = data_path.parent / "labels" / "train"
    train_instances, train_images_with_class = Counter(), Counter()
    for label_path in sorted(train_label_root.glob("*.txt")):
        present = set()
        for line in label_path.read_text().splitlines():
            fields = line.split()
            if fields:
                c = int(float(fields[0]))
                if 0 <= c < len(NAMES):
                    train_instances[c] += 1
                    present.add(c)
        train_images_with_class.update(present)
    class_balance_rows = []
    for c, name in enumerate(NAMES):
        val_instances = sum(1 for boxes in ground_truth.values() for b in boxes if b["class_id"] == c)
        val_images_with_class = sum(1 for boxes in ground_truth.values() if any(b["class_id"] == c for b in boxes))
        class_balance_rows.append({"class_id": c, "class_name": name,
                                   "train_instances": train_instances[c], "train_images_with_class": train_images_with_class[c],
                                   "val_instances": val_instances, "val_images_with_class": val_images_with_class})
    write_csv(output / "metrics/class_balance_train_val.csv", class_balance_rows)
    resolution_counts = Counter(image_sizes.values())
    write_csv(output / "metrics/validation_resolutions.csv",
              [{"width": w, "height": h, "image_count": n} for (w, h), n in sorted(resolution_counts.items())])

    summary = {
        "checkpoint": str(Path(args.weights).expanduser().resolve()),
        "dataset_yaml": str(data_path),
        "split": "val",
        "validation_images": len(images),
        "class_names": NAMES,
        "inference_confidence_floor": PRED_CONF,
        "discrete_error_confidence_threshold": REPORT_CONF,
        "match_iou_threshold": MATCH_IOU,
        "matching_method": "Discrete operating-point counts use greedy one-to-one confidence-ordered matching within each class at IoU 0.50 (and a separate IoU 0.75 sensitivity analysis). Confusion counts use class-agnostic IoU matching at 0.50 to identify overlapping wrong-class predictions; these are diagnostic and are not used for per-class P/R.",
        "class_metrics": class_rows,
        "confusion_pairs": [{"true_class": NAMES[i], "predicted_class": NAMES[j], "count": n}
                             for (i, j), n in confusion.most_common()],
        "date_metrics": date_rows,
        "class_balance_train_val": class_balance_rows,
        "validation_resolutions": [{"width": w, "height": h, "image_count": n} for (w, h), n in sorted(resolution_counts.items())],
    }
    (output / "metrics/analysis_summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    # Representative, deterministic, date-diverse examples.
    selected: dict[str, dict[str, Any]] = {}
    def add_image(image_name: str, category: str, reason: str) -> None:
        row = selected.setdefault(image_name, {"image": image_name, "categories": [], "reasons": []})
        if category not in row["categories"]: row["categories"].append(category)
        if reason not in row["reasons"]: row["reasons"].append(reason)

    correct_candidates = []
    for image in images:
        key = image.name
        for m in image_summaries[key]["matches"]:
            p, g = image_summaries[key]["active"][m["pred_index"]], ground_truth[key][m["gt_index"]]
            if p["class_id"] == g["class_id"]:
                correct_candidates.append({"image": key, "date": image_summaries[key]["date"], "confidence": p["confidence"]})
    correct_candidates.sort(key=lambda r: (r["confidence"], r["date"], r["image"]))
    if correct_candidates:
        for pos in [0.15, 0.5, 0.85, 0.98]:
            row = correct_candidates[min(len(correct_candidates)-1, int(pos * (len(correct_candidates)-1)))]
            add_image(row["image"], "correct_controls", f"Correct same-class match; confidence {row['confidence']:.2f}; deterministic confidence quantile {pos:.2f}.")

    for c, category in [(0, "tip_missed_or_misclassified"), (1, "half_inch_green_missed_or_misclassified")]:
        candidates = []
        for image in images:
            key = image.name
            for gi, g in enumerate(ground_truth[key]):
                if g["class_id"] == c and outcome_by_gt.get((key, gi)) != "correct":
                    candidates.append({"image": key, "date": image_summaries[key]["date"], "gi": gi,
                                      "status": outcome_by_gt.get((key, gi), "missed")})
        candidates.sort(key=lambda r: (r["date"], r["image"], r["gi"]))
        for row in choose_spread(candidates, 4):
            add_image(row["image"], category, f"GT {NAMES[c]} was {row['status']} at conf≥{REPORT_CONF}, IoU≥{MATCH_IOU}.")

    confusion_candidates = []
    for row in match_rows:
        if row["status"] == "confusion":
            confusion_candidates.append({"image": row["image"], "date": image_summaries[row["image"]]["date"],
                                         "gt_class": row["gt_class"], "pred_class": row["pred_class"],
                                         "confidence": row["confidence"], "iou": row["iou"]})
    confusion_candidates.sort(key=lambda r: (-r["iou"], -r["confidence"], r["image"]))
    for row in choose_spread(confusion_candidates, 6):
        add_image(row["image"], "stage_confusions", f"Matched at IoU {row['iou']:.2f}, but GT {row['gt_class']} predicted as {row['pred_class']} (conf {row['confidence']:.2f}).")

    fp_candidates = []
    for image in images:
        key = image.name
        for pi in image_summaries[key]["unmatched_pred"]:
            p = image_summaries[key]["active"][pi]
            fp_candidates.append({"image": key, "date": image_summaries[key]["date"], "confidence": p["confidence"]})
    fp_candidates.sort(key=lambda r: (-r["confidence"], r["date"], r["image"]))
    for row in choose_spread(fp_candidates, 4):
        add_image(row["image"], "false_positives", f"Unmatched prediction at conf {row['confidence']:.2f}; possible model FP or annotation-review candidate, not confirmed.")

    crowded = []
    for image in images:
        key = image.name
        boxes = ground_truth[key]
        overlaps = sum(1 for i in range(len(boxes)) for j in range(i + 1, len(boxes))
                       if box_iou(boxes[i]["xyxy"], boxes[j]["xyxy"]) >= 0.1)
        crowded.append({"image": key, "date": image_summaries[key]["date"], "count": len(boxes), "overlaps": overlaps})
    crowded.sort(key=lambda r: (-r["overlaps"], -r["count"], r["date"], r["image"]))
    for row in choose_spread(crowded, 4):
        add_image(row["image"], "crowded_examples", f"GT instances={row['count']}; overlapping GT pairs at IoU≥0.10={row['overlaps']}.")

    example_rows = []
    for index, (key, row) in enumerate(sorted(selected.items())):
        image_path = next(p for p in images if p.name == key)
        gt = ground_truth[key]
        preds = [p for p in predictions[key] if p["confidence"] >= REPORT_CONF]
        visual_rel = f"visual_examples/individual/{Path(key).stem}_review.jpg"
        annotate_image(image_path, gt, preds, f"{key} | date={image_summaries[key]['date']} | {', '.join(row['categories'])}", output / visual_rel)
        example_rows.append({"image": key, "date_folder": image_summaries[key]["date"],
                             "review_categories": ";".join(row["categories"]),
                             "review_reason": " ".join(row["reasons"]),
                             "image_path": str(image_path),
                             "label_path": str(label_root / f"{Path(key).stem}.txt"),
                             "visual_path": visual_rel,
                             "gt_count": len(gt), "prediction_count_conf_ge_0_25": len(preds)})
    write_csv(output / "visual_examples/example_manifest.csv", example_rows)
    categories = sorted({category for row in selected.values() for category in row["categories"]})
    for category in categories:
        rows = [r for r in example_rows if category in r["review_categories"].split(";")]
        contact_sheet(rows, output, output / f"visual_examples/contact_sheets/{category}.jpg", columns=2)
    contact_sheet(example_rows, output, output / "visual_examples/contact_sheets/all_examples.jpg", columns=3)

    print(f"Validation images: {len(images)}")
    print(f"Output directory: {output}")
    print(f"Discrete operating point: confidence >= {REPORT_CONF}; IoU >= {MATCH_IOU}")
    for row in class_rows:
        print(f"{row['class_name']}: GT={row['gt_instances']} TP={row['tp_iou50']} FP={row['fp_iou50']} FN={row['fn_iou50']} P={row['precision_iou50_conf0_25']:.3f} R={row['recall_iou50_conf0_25']:.3f}")
    print("Top confusions:", summary["confusion_pairs"][:8])
    print("Date metrics:", [{"date": r["date_folder"], "images": r["images"], "recall": r["recall_iou50_conf0_25"], "fp/image": r["false_positives_per_image"]} for r in date_rows])
    print(f"Visual examples: {len(example_rows)} unique images")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
