#!/usr/bin/env python3
"""Create validation-only image-space YOLO detection density grids."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def color_for(value: int, maximum: int) -> tuple[int, int, int]:
    """Small deterministic blue-cyan-yellow-red heat palette."""
    if maximum <= 0:
        return (40, 80, 180)
    t = max(0.0, min(1.0, value / maximum))
    stops = [(35, 60, 180), (20, 190, 220), (250, 220, 45), (220, 35, 35)]
    pos = t * (len(stops) - 1)
    i = min(int(pos), len(stops) - 2)
    f = pos - i
    return tuple(round(stops[i][c] * (1 - f) + stops[i + 1][c] * f) for c in range(3))


def font(size: int) -> ImageFont.ImageFont:
    for candidate in ("Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    return ImageFont.load_default()


def save_overlay(image_path: Path, counts: list[list[int]], threshold: float,
                 output_path: Path) -> None:
    image = Image.open(image_path).convert("RGB")
    width, height = image.size
    rows, cols = len(counts), len(counts[0])
    max_count = max((v for row in counts for v in row), default=0)
    heat = Image.new("RGBA", image.size, (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(heat)
    for row in range(rows):
        for col in range(cols):
            x0, x1 = round(col * width / cols), round((col + 1) * width / cols)
            y0, y1 = round(row * height / rows), round((row + 1) * height / rows)
            rgb = color_for(counts[row][col], max_count)
            alpha = 0 if counts[row][col] == 0 else 88 + round(70 * counts[row][col] / max_count)
            hdraw.rectangle((x0, y0, x1, y1), fill=(*rgb, alpha))
    image = Image.alpha_composite(image.convert("RGBA"), heat)
    draw = ImageDraw.Draw(image, "RGBA")
    grid_font = font(max(16, min(width, height) // 45))
    line_color = (255, 255, 255, 210)
    for col in range(cols + 1):
        x = round(col * width / cols)
        draw.line((x, 0, x, height), fill=line_color, width=2)
    for row in range(rows + 1):
        y = round(row * height / rows)
        draw.line((0, y, width, y), fill=line_color, width=2)
    for row in range(rows):
        for col in range(cols):
            x0, x1 = round(col * width / cols), round((col + 1) * width / cols)
            y0, y1 = round(row * height / rows), round((row + 1) * height / rows)
            label = str(counts[row][col])
            box = draw.textbbox((0, 0), label, font=grid_font)
            tw, th = box[2] - box[0], box[3] - box[1]
            tx, ty = (x0 + x1 - tw) // 2, (y0 + y1 - th) // 2
            draw.rounded_rectangle((tx - 6, ty - 3, tx + tw + 6, ty + th + 3),
                                   radius=5, fill=(0, 0, 0, 150))
            draw.text((tx, ty), label, fill="white", font=grid_font)

    header = 64
    canvas = Image.new("RGB", (width, height + header), (24, 24, 24))
    canvas.paste(image.convert("RGB"), (0, header))
    title_draw = ImageDraw.Draw(canvas)
    title_draw.text((12, 9), f"{image_path.name} | image-space detection density | conf ≥ {threshold:.2f}",
                    fill="white", font=font(max(17, min(width, height) // 40)))
    title_draw.text((12, 36), f"{cols}×{rows} grid; numbers are detections per cell; relative heat scale 0–{max_count}",
                    fill=(230, 230, 230), font=font(max(13, min(width, height) // 55)))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, quality=94)


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", required=True, type=Path)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--grid-size", type=int, default=8, help="Square grid dimension; default 8")
    parser.add_argument("--confidence", type=float, default=0.25)
    parser.add_argument("--max-images", type=int, default=5,
                        help="Process at most this many sorted validation images (default 5)")
    parser.add_argument("--device", default="mps")
    parser.add_argument("--imgsz", type=int, default=640)
    args = parser.parse_args()
    if args.grid_size < 1 or args.max_images < 1:
        parser.error("--grid-size and --max-images must be positive")
    if not 0 <= args.confidence <= 1:
        parser.error("--confidence must be in [0, 1]")
    weights, data_path, output = (p.expanduser().resolve() for p in (args.weights, args.data, args.output))
    if not weights.is_file() or not data_path.is_file():
        raise FileNotFoundError(f"Missing model or dataset YAML: {weights}, {data_path}")
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite output: {output}")
    data = yaml.safe_load(data_path.read_text())
    val_value = data.get("val")
    if not val_value:
        raise ValueError("Dataset YAML has no validation split")
    val_root = Path(val_value).expanduser()
    if not val_root.is_absolute():
        val_root = Path(data.get("path", data_path.parent)) / val_root
    val_root = val_root.resolve()
    images = sorted(p for p in val_root.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)
    if not images:
        raise FileNotFoundError(f"No validation images found under {val_root}")
    images = images[:args.max_images]
    output.mkdir(parents=True)

    # Directory-source streaming preserves original filenames and bounds work
    # to the sample size (default five); validation only is passed to predict.
    from ultralytics import YOLO
    model = YOLO(str(weights))
    results = model.predict(source=str(val_root), imgsz=args.imgsz, batch=1,
                            device=args.device, conf=args.confidence, stream=True,
                            verbose=False, save=False)
    image_names = {p.name for p in images}
    per_cell_rows, image_rows = [], []
    aggregate = [[0] * args.grid_size for _ in range(args.grid_size)]
    class_counts: Counter[str] = Counter()
    processed = 0
    for result in results:
        image_path = Path(result.path)
        if image_path.name not in image_names:
            continue
        with Image.open(image_path) as im:
            width, height = im.size
        grid = [[0] * args.grid_size for _ in range(args.grid_size)]
        detection_count = 0
        if result.boxes is not None:
            for xyxy, cls in zip(result.boxes.xyxy.cpu().tolist(), result.boxes.cls.cpu().tolist()):
                cx, cy = (xyxy[0] + xyxy[2]) / 2, (xyxy[1] + xyxy[3]) / 2
                col = min(args.grid_size - 1, max(0, int(cx / width * args.grid_size)))
                row = min(args.grid_size - 1, max(0, int(cy / height * args.grid_size)))
                grid[row][col] += 1
                aggregate[row][col] += 1
                class_counts[str(int(cls))] += 1
                detection_count += 1
        for row in range(args.grid_size):
            for col in range(args.grid_size):
                per_cell_rows.append({"image": image_path.name, "row": row, "column": col,
                                      "count": grid[row][col]})
        overlay_path = output / "overlays" / f"{image_path.stem}_density.jpg"
        save_overlay(image_path, grid, args.confidence, overlay_path)
        image_rows.append({"image": image_path.name, "width": width, "height": height,
                           "detections": detection_count, "overlay": str(overlay_path)})
        processed += 1
        if processed >= len(images):
            break
    if processed != len(images):
        raise RuntimeError(f"Expected {len(images)} sampled images, processed {processed}")
    write_csv(output / "per_image_grid_counts.csv", per_cell_rows,
              ["image", "row", "column", "count"])
    write_csv(output / "aggregate_grid_counts.csv",
              [{"row": r, "column": c, "count": aggregate[r][c]} for r in range(args.grid_size)
               for c in range(args.grid_size)], ["row", "column", "count"])
    write_csv(output / "image_manifest.csv", image_rows,
              ["image", "width", "height", "detections", "overlay"])
    (output / "run_metadata.json").write_text(json.dumps({
        "task": "image-space detection density; not geographic mapping",
        "split": "validation", "validation_directory": str(val_root),
        "checkpoint": str(weights), "confidence_threshold": args.confidence,
        "grid_rows": args.grid_size, "grid_columns": args.grid_size,
        "max_images": args.max_images, "processed_images": processed,
        "image_size": args.imgsz, "device": args.device,
        "detection_counts_by_class_id": dict(sorted(class_counts.items())),
    }, indent=2) + "\n")
    print(f"Processed {processed} validation images (sample limit {args.max_images})")
    print(f"Output: {output}")
    print(f"Grid: {args.grid_size}×{args.grid_size}; confidence: {args.confidence:.2f}")
    print(f"Detections by class ID: {dict(sorted(class_counts.items()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
