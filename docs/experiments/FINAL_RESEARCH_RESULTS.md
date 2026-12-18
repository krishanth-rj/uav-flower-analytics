# E00 research results package

## Scope and evidence labels

This report consolidates the completed E00 YOLO11n run, its existing validation error analysis, the one-time independent test evaluation, the image-space density sample, and the validation-only temporal summary. It does not rerun training, inference, or evaluation. The test results are treated as final; no model or threshold changes are made from them.

- **Measured results** are values calculated or reported from the saved evaluation outputs.
- **Model-derived observations** describe predictions made by E00, not verified biological counts.
- **Interpretations** are plausible explanations or implications and are not causal findings.

## Dataset

AriAplBud contains **6,120 images** in a fixed group-aware split made with seed 42. The split audit records multi-image groups kept within one split. Each acquisition-date folder occurs across the splits, so this evaluation does not test generalization to unseen dates.

| Split | Images | Labeled instances |
|---|---:|---:|
| Train | 4,897 | 88,888 |
| Validation | 611 | 11,274 |
| Test | 612 | 10,305 |
| Total | 6,120 | 110,467 |

| Class ID | Developmental stage | Train instances | Validation instances | Test instances |
|---:|---|---:|---:|---:|
| 0 | tip | 374 | 72 | 59 |
| 1 | half-inch_green | 1,084 | 153 | 152 |
| 2 | tight_cluster | 15,424 | 2,409 | 1,934 |
| 3 | pink | 20,808 | 2,703 | 2,455 |
| 4 | bloom | 35,987 | 3,906 | 3,898 |
| 5 | petal_fall | 15,211 | 2,031 | 1,807 |

The test set includes 275 images with empty label files. All six classes are present in the test annotations. The class distribution is imbalanced: tip and half-inch_green make up 0.4% and 1.2% of training instances, while bloom makes up 40.5%.

## Model and training configuration

E00 is a YOLO11n **object detection** model initialized from `/Users/krishanth/Downloads/yolo11n.pt`. The saved run record reports 50 of 50 epochs completed, batch size 16, image size 640, MPS, seed 42, deterministic mode enabled, and 15-epoch patience. Recorded runtime was 15,068 seconds (about 4 h 11 min). The run used Ultralytics 8.4.106, Python 3.14.6, and PyTorch 2.13.0.

The resolved training settings include AdamW, `lr0=0.001`, momentum/beta1 0.9, `lrf=0.01`, weight decay 0.0005, and `warmup_bias_lr=0.0`. Recorded augmentations include HSV `(0.015, 0.7, 0.4)`, translation 0.1, scale 0.5, horizontal flip 0.5, mosaic 1.0 with mosaic closed for the last 10 epochs, RandAugment, and erasing 0.4. MixUp, CutMix, copy-paste, vertical flip, rotation, shear, and perspective were set to zero.

This is a **configuration-level reproduction**, not a strict reproduction of the earlier baseline. The earlier run used `optimizer=auto`; its original training log and optimizer state are unavailable. AdamW and its effective settings were reconstructed from saved arguments and the installed Ultralytics selection behavior, then declared explicitly for E00. MPS determinism warnings also mean bitwise reproducibility is not established.

**Record discrepancy:** `docs/experiments/phase2.md` still lists E00 as “proposed, not run,” and the source experiment YAML remains a proposal template. The external E00 `experiment_metadata.json` instead records `completed`, 50 executed epochs, no error, and a 50-row `results.csv`. This report treats the run metadata and artifacts as the execution record; the planning document should be reconciled before submission.

## Validation and independent test results

Validation metrics below are the completed E00 best-checkpoint results. Test metrics are from the single final evaluation of the frozen E00 `best.pt` checkpoint on the independent test split. Both standard evaluations used 640-pixel images, IoU 0.7, maximum 300 detections, and low confidence for AP calculation (`conf=0.001`). The test evaluator used MPS and batch 16.

| Metric | Validation | Test | Test − validation |
|---|---:|---:|---:|
| Precision | 0.619 | 0.5981 | −0.0209 |
| Recall | 0.607 | 0.6438 | +0.0368 |
| mAP@0.50 | 0.632 | 0.6360 | +0.0040 |
| mAP@0.50:0.95 | 0.332 | 0.3381 | +0.0061 |

The test evaluator also reports macro precision 0.5986 and recall 0.6355 at confidence 0.25, interpolated from Ultralytics confidence curves. These fixed-confidence values are distinct from the default precision/recall values reported at Ultralytics’ maximum-F1 operating point. The validation error analysis reports its own confidence-0.25 class metrics using a greedy same-class IoU matcher; those discrete values are not treated as directly comparable to the test confidence-curve values.

The validation aggregate P/R values are transcribed from the existing E00 validation report; that short report does not restate their operating-point definition. The saved evaluation protocol and Ultralytics reporting code use the standard confidence-curve/max-F1 convention, but the aggregate P/R delta should be interpreted less strongly than the AP comparison. No fixed-confidence validation aggregate is recomputed here.

### Per-class results

Per-class validation AP50 is available in the completed validation report. Per-class test P/R below are Ultralytics’ maximum-F1 operating-point values. Validation per-class AP50–95 was not found in the saved validation summary, so no validation AP50–95 comparison is supplied.

| Stage | Val AP50 | Test P (max F1) | Test R (max F1) | Test P @ .25 | Test R @ .25 | Test AP50 | Test AP50–95 | Test − val AP50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tip | 0.281 | 0.4799 | 0.3286 | 0.4623 | 0.3054 | 0.3119 | 0.1591 | +0.031 |
| half-inch_green | 0.432 | 0.4409 | 0.5329 | 0.4400 | 0.5215 | 0.4773 | 0.2659 | +0.045 |
| tight_cluster | 0.872 | 0.7171 | 0.8692 | 0.7220 | 0.8662 | 0.8727 | 0.5232 | +0.001 |
| pink | 0.759 | 0.6658 | 0.7821 | 0.6699 | 0.7762 | 0.7560 | 0.3524 | −0.003 |
| bloom | 0.837 | 0.7208 | 0.8127 | 0.7253 | 0.8100 | 0.8444 | 0.4561 | +0.007 |
| petal_fall | 0.609 | 0.5640 | 0.5374 | 0.5721 | 0.5335 | 0.5534 | 0.2717 | −0.056 |

**Measured performance pattern:** tip and half-inch_green have the lowest test AP50 (0.312 and 0.477), followed by petal_fall (0.553). tight_cluster and bloom have the highest test AP50 (0.873 and 0.844). Validation-to-test AP50 differences are small for tight_cluster, pink, and bloom; petal_fall is lower on test by 0.056. These are descriptive split results, not significance tests.

## Validation error analysis

The validation analysis covered all 611 validation images. Its discrete diagnostic operating point was confidence ≥0.25 and box IoU ≥0.50. Per-class counts used greedy one-to-one matching within class; a separate class-agnostic pass identified overlapping wrong-class predictions.

The largest class-agnostic matched confusions were pink → bloom (48), bloom → pink (46), and half-inch_green → tight_cluster (32). Other notable pairs were bloom → petal_fall (19) and tight_cluster → half-inch_green (15). At the same diagnostic threshold, 50 of 72 tip objects were unmatched, 74 of 153 half-inch_green objects were unmatched, and 876 of 2,031 petal_fall objects were unmatched. These are validation-set model outcomes under the stated matching rule, not confirmed annotation defects.

All 72 validation tip boxes were in the report’s nominal small box-area bin after scaling to 640 pixels; their recall was 0.306. For half-inch_green, recall was 0.509 for 112 small objects and 0.537 for 41 medium objects. This supports a size-related hypothesis for tip, but does not establish size as the cause. Training class counts provide a separate potential factor: tip and half-inch_green are very scarce relative to bloom and other classes.

At confidence 0.25, validation recall also decreased under the stricter IoU 0.75 criterion. This is a localization sensitivity observation, not AP, and may reflect localization quality, crowded scenes, or matching competition. The 28-image human/AI-assisted annotation review was curated and provisional; it confirmed no annotation changes and cannot estimate dataset-wide annotation error prevalence.

## Image-space density analysis

The E00 density utility counts predicted boxes by their center coordinates in an 8×8 grid at confidence 0.25. It is **image-space detection density only**. It does not use GPS, a georeferenced orthomosaic, or a world-coordinate transform and must not be described as geographic density mapping.

The saved visualization sample contains five validation images (all from folder 041920), with 40 detections total: 2 tip, 10 half-inch_green, 27 tight_cluster, and 1 pink. Per-image overlays and 8×8 cell counts are available. This small, date-limited sample demonstrates the representation and software workflow; it is not a representative density estimate for the dataset or orchard.

A separate manual reference pack selected 10 validation images across nine date folders and prepared 640 blank manual cell-count entries. The template remains unfilled; therefore no manual-reference MAE, RMSE, count bias, or cell-level MAE exists. Predicted-versus-manual density accuracy is not established.

## Temporal detection summary

The temporal analysis groups the **611 validation images** by their nine acquisition-date folders and counts saved E00 predictions at confidence 0.25. It reports 12,387 detections (20.27 per validation image). The date-level counts and dominant predicted stage proportions are:

| Date folder | Images | Detections | Detections/image | Dominant predicted composition |
|---|---:|---:|---:|---|
| 041920 | 36 | 325 | 9.03 | tight_cluster 77.2% |
| 042320 | 55 | 1,895 | 34.45 | tight_cluster 87.5% |
| 042820 | 52 | 1,599 | 30.75 | tight_cluster 55.0%; pink 44.7% |
| 050220 | 51 | 1,665 | 32.65 | pink 92.4% |
| 050720 | 36 | 2,390 | 66.39 | bloom 79.0% |
| 051320 | 38 | 1,618 | 42.58 | bloom 68.2%; petal_fall 16.8% |
| 051620 | 43 | 1,762 | 40.98 | bloom 52.4%; petal_fall 43.9% |
| 052120 | 53 | 1,132 | 21.36 | petal_fall 76.5% |
| 092520 | 247 | 1 | 0.004 | one detection; proportion is not informative |

**Model-derived observation:** the predicted stage composition changes across date folders, with tight_cluster more common in the April folders, bloom more common in early/mid-May folders, and petal_fall more common in the latest May folder. **Interpretation limit:** this pattern does not establish biological growth or a trajectory of the same flowers or trees. The images may represent different plants, views, image coverage, sampling conditions, visibility, and class composition. Date folders also occur in all three splits, so the results do not establish generalization to unseen dates. The 092520 proportion is based on a single detection across 247 images and should not be interpreted as a stage distribution.

## Limitations and threats to validity

1. **Single model run:** E00 is one seed/run. No repeated-seed variance, confidence intervals, or statistical significance analysis is available. MPS deterministic mode does not guarantee bitwise repeatability for operations without deterministic implementations.
2. **Class imbalance and stage boundaries:** very low training representation for tip and half-inch_green is associated with lower AP, while adjacent developmental stages are visually confusable. The current results do not isolate the effects of imbalance, scale, or label ambiguity.
3. **Annotation uncertainty:** the visual review was curated and provisional. No independent expert adjudication or confirmed relabeling is available.
4. **Temporal sampling:** there are no verified flower/tree identities or controlled repeated sampling records linking the same biological subjects across dates. Predictions alone cannot support growth-rate or phenology claims.
5. **Spatial scope:** image-space cells do not correspond to equal ground areas unless camera geometry and image-to-ground mapping are established. No georeferencing or spatial calibration is part of the current density workflow.
6. **Density verification:** the displayed grid sample has only five images, and the 10-image manual-count template is blank. Density-count agreement is unknown.
7. **Validation metric availability:** per-class validation AP50–95 is not present in the inspected validation report/output tables. It is intentionally left unavailable here.
8. **Baseline reconstruction:** the previous baseline’s original optimizer log/state was unavailable; E00 is a documented configuration-level reproduction using reconstructed AdamW settings.
9. **Test interpretation:** the one-time test result is final for this frozen E00 model. The test confusion matrix was produced at `conf=0.001`; its background false-positive counts should be interpreted with that low cutoff. No test-based threshold selection or further test analysis is included here.

## Recommended figures and tables for the paper

| Paper item | Recommended content | Existing output to reuse | Notes |
|---|---|---|---|
| Table 1 | Split sizes and per-class instance counts | E00 test `evaluation_metrics.json`; validation `class_balance_train_val.csv`; validation error report | Combine counts only after checking class totals and label definitions. |
| Table 2 | Training configuration and evaluation protocol | E00 `training/args.yaml`; `experiment_metadata.json`; this report | State explicit AdamW settings and configuration-level reproduction caveat. |
| Table 3 | Aggregate validation/test metrics | Validation report; `test_evaluation_final/evaluation_metrics.json` | Include confidence/IoU protocol and separate fixed-confidence P/R. |
| Table 4 | Per-class AP50 validation/test comparison | Validation AP50 in this report; `test_evaluation_final/per_class_metrics.csv` | Add validation AP50–95 only if an existing exact metric record is recovered; do not estimate it. |
| Figure 1 | Study/data split and evaluation workflow | No finished figure found | Create from recorded split counts; show group-aware split and reserved final test usage. |
| Figure 2 | Per-class PR curves or AP comparison | `final_validation/best_checkpoint/BoxPR_curve.png`; `test_evaluation_final/BoxPR_curve.png` | Preserve distinct split labels; test is for final reporting only. |
| Figure 3 | Confusion matrix | `final_validation/best_checkpoint/confusion_matrix_normalized.png`; `test_evaluation_final/confusion_matrix_normalized.png` | Caption the confidence settings; test matrix uses 0.001 and includes background. |
| Figure 4 | Qualitative detection errors and controls | `error_analysis_final_v2/visual_examples/individual/` and `contact_sheets/` | Use the deterministic 23-image sample with controls; caption examples as validation cases. |
| Figure 5 | Example image-space density grids | `image_space_density_sample_v2/overlays/` | Label image coordinates and confidence threshold; do not call it geographic mapping. |
| Figure 6 | Predicted stage composition and detections per image by date | `temporal_analysis_v2/stage_detection_proportions_by_date.png`; `stage_density_per_validation_image.png` | Clearly label these as validation predictions and include the one-detection 092520 caveat. |
| Table 5 | Date-level predicted detections, per-image density, and composition | `temporal_analysis_v2/date_summary.csv` | Model-derived descriptive counts, not ground-truth abundance or biological growth. |

The validation and test PR curves/confusion matrices can be reused as outputs. No combined per-class AP comparison plot or data-to-geography density figure was found. A density validation table should not be reported until manual counts are completed and the comparison script has produced metrics.

## Reproducibility and artifact locations

- E00 run root: `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660`
- E00 checkpoint: `training/weights/best.pt` under that run root.
- Dataset configuration: `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml`
- Group-aware split plan: `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/group_split_plan.csv`
- Test evaluation: `test_evaluation_final/`, including `evaluation_metrics.json`, `per_class_metrics.csv`, confusion matrix CSVs and plots.
- Validation error analysis: `error_analysis_final_v2/metrics/` and `error_analysis_final_v2/visual_examples/`.
- Five-image density demonstration: `image_space_density_sample_v2/`.
- Temporal prediction analysis: `temporal_analysis_v2/`.
- Manual density reference preparation: `manual_density_reference/`; manual counts remain blank.

## Source records reviewed

- `docs/experiments/E00_error_analysis.md`
- `docs/experiments/E00_test_evaluation.md`
- `docs/experiments/phase2.md` and `docs/methodology/split_and_evaluation.md`
- E00 `experiment_metadata.json`, `resolved_config.yaml`, `training/args.yaml`, and `training/results.csv`
- E00 validation `error_analysis_final_v2/metrics/analysis_summary.json`, class/error tables, and visual-example manifest
- E00 `test_evaluation_final/evaluation_metrics.json`, per-class metrics, confusion matrix CSVs, and plots
- E00 `image_space_density_sample_v2/run_metadata.json`, image manifest, grid-count CSVs, and `scripts/image_space_density.py`
- E00 `temporal_analysis_v2/report.md`, date/stage CSVs, metadata, plots, and `scripts/analyze_e00_temporal.py`
- E00 `manual_density_reference/README.md`, blank manual-count template, pending report, and `scripts/prepare_manual_density_reference.py` / `scripts/compare_manual_density.py`
- `scripts/analyze_e00_validation.py` and `scripts/evaluate_e00_final_test.py`

## Missing information before stronger claims

The current artifacts support detection performance and descriptive model-prediction trends. A journal claim about geographic bloom density would require georeferenced imagery and validated image-to-ground coordinates. A claim about temporal flower development would require linked subject/tree identities and consistent repeated sampling. A claim about density-count accuracy requires completed independent manual counts. Per-class validation AP50–95 and multi-run uncertainty are also missing. These gaps should be addressed before making those stronger claims.
