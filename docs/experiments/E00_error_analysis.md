# E00 validation error analysis

## Scope and method

This is a validation-only analysis of E00's `best.pt` checkpoint (YOLO11n, 640 px). It covers all **611 validation images** and uses the generated group-aware dataset at `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline`. No test images were read. One low-floor prediction pass used confidence `0.001`; operating-point counts below use confidence `0.25` and box IoU `0.50`.

For class precision/recall, predictions are greedily matched one-to-one to ground truth **within the same class**, ordered by confidence. Thus a class mistake counts as an FP for the predicted class and an FN for the ground-truth class. A separate class-agnostic IoU matching pass is used to diagnose class confusions. Confusion counts are not the per-class precision/recall calculation. The IoU 0.75 column is a stricter localization sensitivity check at the same confidence, not AP. AP metrics below are the completed E00 validation results, not recalculated by this discrete analysis.

## Baseline performance

E00 validation aggregate results: precision **0.619**, recall **0.607**, mAP50 **0.632**, and mAP50–95 **0.332**. Per-class AP50 was: tip **0.281**, half-inch_green **0.432**, tight_cluster **0.872**, pink **0.759**, bloom **0.837**, and petal_fall **0.609**.

| Class | GT objects | TP @ IoU .50 | FP | FN | P @ conf .25 | R @ conf .25 | R @ IoU .75 |
|---|---:|---:|---:|---:|---:|---:|---:|
| tip | 72 | 22 | 17 | 50 | .564 | .306 | .222 |
| half-inch_green | 153 | 79 | 103 | 74 | .434 | .516 | .327 |
| tight_cluster | 2,409 | 2,067 | 790 | 342 | .723 | .858 | .618 |
| pink | 2,703 | 2,083 | 1,078 | 620 | .659 | .771 | .399 |
| bloom | 3,906 | 3,087 | 1,149 | 819 | .729 | .790 | .525 |
| petal_fall | 2,031 | 1,155 | 757 | 876 | .604 | .569 | .332 |

The fixed-threshold table is an error-analysis operating point and should not be compared directly with the run's aggregate validation P/R, which comes from Ultralytics' metric procedure and confidence operating point.

## Main measured patterns

### Class confusions and misses

At IoU ≥ .50, the most frequent class-agnostic matched confusions were:

| Ground truth → prediction | Count |
|---|---:|
| pink → bloom | 48 |
| bloom → pink | 46 |
| half-inch_green → tight_cluster | 32 |
| bloom → petal_fall | 19 |
| tight_cluster → half-inch_green | 15 |
| petal_fall → bloom | 15 |
| tip → half-inch_green | 7 |
| half-inch_green → tip | 4 |

Tip has the lowest fixed-threshold recall (**22/72**, with 50 unmatched ground-truth instances). Half-inch_green has **74/153** unmatched; its class precision is also low because 103 predictions did not match a half-inch_green ground truth. Petal_fall has 876 unmatched ground-truth objects. These are detection/classification outcomes under the stated matcher, not proof of bad labels.

### Object size

All **72 tip** ground-truth boxes fall in the “small” bin when scaled to a nominal 640-pixel longest side; 22 were matched at IoU .50 (recall **.306**). Of 153 half-inch_green objects, 112 (73%) are in that small bin, with recall **.509**; the 41 medium objects have recall **.537**. The small/medium difference for half-inch_green is small in this sample. This supports a plausible small-object difficulty for tip and a modest size association for half-inch_green, but does not establish size as the cause; size bins are a descriptive box-area proxy.

### Localization

At the same confidence threshold, recall at IoU .75 falls relative to IoU .50 for every class. The largest absolute drops are pink (.771 to .399), bloom (.790 to .525), and petal_fall (.569 to .332). Tip falls from .306 to .222 and half-inch_green from .516 to .327. This indicates that stricter localization matching is materially harder, although IoU .75 recall is not an AP metric and can reflect box quality, crowded overlaps, or matching competition.

### Class balance

Training labels contain **88,888 instances**: tip 374 (**0.4%**), half-inch_green 1,084 (**1.2%**), tight_cluster 15,424 (**17.4%**), pink 20,808 (**23.4%**), bloom 35,987 (**40.5%**), and petal_fall 15,211 (**17.1%**). Tip and half-inch_green are markedly underrepresented by instance count. This is a strong association with their weaker AP, not a causal finding; object size and stage ambiguity may also contribute. The CSV also records counts of training/validation images containing each class.

### Images and acquisition dates

All validation images are **1920 × 1080**. The eight validation dates containing labeled objects show class-aware recall from **.659** (051620) to **.880** (041920). False positives per image also vary (2.9 to 18.9 across these dates). These differences are descriptive and confounded by class mix, object density, and image content. The 092520 folder contributes **247 validation images with no labeled objects**; it has one unmatched detection total (0.004 per image). Recall is undefined for this background-only date. Its large share of the validation image count means image-level summaries that include it need to identify this composition explicitly.

## Visual examples

The deterministic example selection produced **23 unique images**, date-spread where practical, with correct detections as controls. Full-resolution GT/prediction overlays are in:

`/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660/error_analysis_final_v2/visual_examples/individual/`

Contact sheets are in the sibling `contact_sheets/` directory. The manifest `example_manifest.csv` gives each filename, category, and selection reason. Examples include tip misses (041920_0117, 042820_0091), half-inch_green misses/confusions (042320_0001, 042320_0142), pink/bloom stage confusions (050720_0003, 051320_0372), unmatched predictions (042320_0427, 052120_0267), crowded scenes (042320_0432, 050720_0097), and correctly detected controls (042820_0039, 052120_0262). Contact sheets are dense in the crowded examples; use individual images for close inspection.

## Annotation consistency and interpretation

This analysis does **not** confirm any annotation error. An unmatched prediction may be a false positive, an omitted object, an occlusion/visibility issue, or a boundary/class disagreement. A wrong-stage prediction may reflect genuine visual ambiguity or a model error. The previously completed 28-image human review was explicitly provisional and preserved all original labels; it does not provide independent expert confirmation. Any label change should follow blinded expert adjudication against the original full-resolution image and a written class-boundary protocol.

## Research directions ranked by evidence

1. **Address class representation and stage-boundary evaluation first.** Training instance counts show extreme scarcity for tip and half-inch_green, and measured confusions concentrate on adjacent stages. First inspect sampling and per-class training exposure; retain the fixed split and avoid test-based tuning.
2. **Review localization on dense scenes.** The IoU .50→.75 recall reductions and crowded examples justify examining box overlap and label geometry on validation cases before changing augmentation or image size.
3. **Run a controlled image-scale experiment after the above checks.** Small-object evidence is strongest for tip, but half-inch_green size-bin recall is similar across bins, so an image-size change should be tested as one isolated variable rather than assumed to solve both classes.
4. **Expert adjudication of ambiguous stages and apparent omissions.** Use the existing shortlist as candidate evidence only. Do not automatically relabel based on model disagreement.

## Reproducibility artifacts

Analysis script: `scripts/analyze_e00_validation.py`.

Output root: `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660/error_analysis_final_v2/`.

Key tables: `metrics/class_metrics_iou50_conf025.csv`, `metrics/confusion_matrix_iou50_conf025.csv`, `metrics/confidence_distributions.csv`, `metrics/object_size_recall.csv`, `metrics/class_balance_train_val.csv`, `metrics/date_metrics.csv`, and `metrics/validation_resolutions.csv`. The output also contains all validation predictions and `metrics/analysis_summary.json`.

No training or test-set evaluation was performed for this analysis. The script reads source images/labels and writes only to the separate analysis output directory.
