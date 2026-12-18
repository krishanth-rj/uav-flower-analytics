"""Serialization helpers for validation metrics returned by Ultralytics."""
from __future__ import annotations

from typing import Any


def detection_metrics_report(metrics: Any, *, image_count: int | None = None) -> dict[str, Any]:
    """Return JSON-friendly aggregate and per-class detection metrics.

    Ultralytics ``DetMetrics`` does not expose a ``seen`` attribute. The image
    count is therefore included only when supplied by the caller from the
    dataset split itself; it is never guessed from metric internals.
    """
    if image_count is not None and (not isinstance(image_count, int) or image_count < 0):
        raise ValueError("image_count must be a non-negative integer or None")

    box = metrics.box
    report: dict[str, Any] = {
        "precision": float(box.mp),
        "recall": float(box.mr),
        "map50": float(box.map50),
        "map50_95": float(box.map),
        "per_class": [],
    }
    if image_count is not None:
        report["image_count"] = image_count

    names = metrics.names
    class_ids = list(box.ap_class_index)
    arrays = (box.p, box.r, box.ap50, box.ap)
    if any(len(values) != len(class_ids) for values in arrays):
        raise ValueError("Per-class metric arrays do not match ap_class_index")

    for index, class_id in enumerate(class_ids):
        class_id = int(class_id)
        report["per_class"].append({
            "class_id": class_id,
            "class_name": str(names[class_id]),
            "precision": float(box.p[index]),
            "recall": float(box.r[index]),
            "ap50": float(box.ap50[index]),
            "ap50_95": float(box.ap[index]),
        })
    return report
