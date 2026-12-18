# E00 final independent test evaluation

## Protocol

- Checkpoint: `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660/training/weights/best.pt`
- Dataset: `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml`; split: **test only**
- Test images: **612**; test instances: **10305**; empty-label images: 275
- Ultralytics: 8.4.106; image size 640; batch 16; device mps
- Standard AP evaluation used `conf=0.001`, `iou=0.7`, `max_det=300`.
- Fixed-threshold P/R are evaluated at confidence **0.25** via interpolation of Ultralytics class-wise confidence curves; the overall fixed-threshold values below are macro means across the six classes.
- No prior E00 test-evaluation artifacts were found in the E00 experiment root. The output directory was absent before this one-time run. No training or tuning was performed.

## Overall metrics

| Metric | Result |
|---|---:|
| Precision (Ultralytics max-F1 operating point) | 0.5981 |
| Recall (Ultralytics max-F1 operating point) | 0.6438 |
| Precision @ confidence 0.25 (macro) | 0.5986 |
| Recall @ confidence 0.25 (macro) | 0.6355 |
| mAP@0.50 | 0.6360 |
| mAP@0.50:0.95 | 0.3381 |

## Per-class metrics

P/R at max-F1 are Ultralytics default reported operating-point metrics. Fixed-threshold P/R and AP metrics are shown separately.

| Class | Test GT instances | P (max F1) | R (max F1) | P @ .25 | R @ .25 | AP50 | AP50–95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| tip | 59 | 0.4799 | 0.3286 | 0.4623 | 0.3054 | 0.3119 | 0.1591 |
| half-inch_green | 152 | 0.4409 | 0.5329 | 0.4400 | 0.5215 | 0.4773 | 0.2659 |
| tight_cluster | 1934 | 0.7171 | 0.8692 | 0.7220 | 0.8662 | 0.8727 | 0.5232 |
| pink | 2455 | 0.6658 | 0.7821 | 0.6699 | 0.7762 | 0.7560 | 0.3524 |
| bloom | 3898 | 0.7208 | 0.8127 | 0.7253 | 0.8100 | 0.8444 | 0.4561 |
| petal_fall | 1807 | 0.5640 | 0.5374 | 0.5721 | 0.5335 | 0.5534 | 0.2717 |

## Confusion matrix

Ultralytics confusion matrices at `conf=0.001` are exported in `confusion_matrix_counts.csv` and `confusion_matrix_normalized.csv`; rows are predicted classes and columns are true classes, including background. Standard plots are in `confusion_matrix.png` and `confusion_matrix_normalized.png`.

## Limitations

This is a single final evaluation of the frozen E00 checkpoint on the held-out group-aware test split. The aggregate precision/recall values at max F1 are not the fixed-threshold metrics; confidence-0.25 metrics are interpolated from Ultralytics confidence curves. Results describe this split and label set only and should not be interpreted as performance on unseen acquisition dates. No test-informed model, threshold, or configuration changes should follow.

Evaluation artifacts: `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660/test_evaluation_final`.
