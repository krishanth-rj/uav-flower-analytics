# Manuscript Preparation Audit

Audit date: 2026-12-17
Scope: read-only inspection of existing E00 records, outputs, and manuscript figure recommendations.

## Executive findings

1. The E00 run is present and completed, but `docs/experiments/phase2.md` and the live E00 source YAML still describe it as proposed/not run.
2. Exact per-class validation AP50 values are preserved in `docs/experiments/E00_error_analysis.md`.
3. Exact per-class validation AP50–95 values were not found in JSON, CSV, Markdown, or saved E00 validation outputs. They must remain unavailable; no values were estimated.
4. Exact test per-class AP50 and AP50–95 values are available in the one-time test evaluation artifacts.
5. Every existing figure path recommended in `FINAL_RESEARCH_RESULTS.md` was accessible. The only recommended Figure 1 output is absent because the report correctly states that no finished figure existed.

## E00 completion discrepancy

The completed run record is:

- Run root: `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660`
- Metadata: `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660/experiment_metadata.json`
- Status: `completed`
- Planned/executed epochs: 50/50
- `results.csv` rows: 50
- Runtime: 15,068.309085 seconds
- Error: none
- Ultralytics: 8.4.106
- PyTorch: 2.13.0
- Device: MPS

The metadata and training record conflict with:

- `docs/experiments/phase2.md`: E00 row says “Proposed, not run.”
- `configs/experiments/phase2/experiment_register.csv`: E00 status is `proposed_not_run`.
- `configs/experiments/phase2/configs/E00_yolo11n_reproduction.yaml`: status is `proposed_not_run`.

These latter records should be treated as historical planning artifacts. Recommended correction: add explicit status reconciliation notes to `phase2.md`, the experiment register, and the live YAML, or add a separate completed-run reference, without deleting or rewriting proposal history. A later completed-run row or linked metadata field should be used so the original proposal record remains auditable.

## Exact per-class AP50 and AP50–95 values

### Validation AP50

Exact per-class validation AP50 values found in `docs/experiments/E00_error_analysis.md`:

| Class | Validation AP50 |
|---|---:|
| tip | 0.281 |
| half-inch_green | 0.432 |
| tight_cluster | 0.872 |
| pink | 0.759 |
| bloom | 0.837 |
| petal_fall | 0.609 |

Supporting aggregate validation metrics were also present:

- Precision: 0.619
- Recall: 0.607
- mAP50: 0.632
- mAP50–95: 0.332

### Validation AP50–95

No exact per-class validation AP50–95 values were found. The search covered saved validation reports, `training/results.csv`, `final_validation/`, `error_analysis_final_v2/metrics/`, other E00 JSON/CSV artifacts, and relevant Markdown records.

The validation AP50–95 result is therefore:

| Class | Validation AP50–95 |
|---|---:|
| tip | unavailable |
| half-inch_green | unavailable |
| tight_cluster | unavailable |
| pink | unavailable |
| bloom | unavailable |
| petal_fall | unavailable |

This is an absence of evidence in the inspected saved artifacts, not a set of zero values.

### Test AP50 and AP50–95

Exact test values found in:

- `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660/test_evaluation_final/evaluation_metrics.json`
- `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660/test_evaluation_final/per_class_metrics.csv`

| Class | Test AP50 | Test AP50–95 |
|---|---:|---:|
| tip | 0.3119149290080807 | 0.15907876378156086 |
| half-inch_green | 0.47728508780798556 | 0.2659490933941532 |
| tight_cluster | 0.8727113434451492 | 0.5231779083885111 |
| pink | 0.755996971225448 | 0.3523930831752103 |
| bloom | 0.844441618786777 | 0.45610144891298443 |
| petal_fall | 0.5534404315295689 | 0.27174049347110824 |

The test overall values are 0.6359650636338349 mAP50 and 0.3380734651872547 mAP50–95.

## Figure-path verification

Run root:
`/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E00_yolo11n_reproduction_run_20261215T143431334299+0530_dcd49660`

| Recommended item | Verified path | Status |
|---|---|---|
| Figure 1 | No finished figure | Missing by recommendation, not an accessible artifact |
| Figure 2 validation PR | `final_validation/best_checkpoint/BoxPR_curve.png` | Accessible |
| Figure 2/test PR | `test_evaluation_final/BoxPR_curve.png` | Accessible |
| Figure 3 validation confusion matrix | `final_validation/best_checkpoint/confusion_matrix_normalized.png` | Accessible |
| Figure 3/test confusion matrix | `test_evaluation_final/confusion_matrix_normalized.png` | Accessible |
| Figure 4 individual examples | `error_analysis_final_v2/visual_examples/individual/` | Accessible; 23 files |
| Figure 4 contact sheets | `error_analysis_final_v2/visual_examples/contact_sheets/` | Accessible; 7 files |
| Figure 5 density overlays | `image_space_density_sample_v2/overlays/` | Accessible; 5 files |
| Figure 6 stage proportions | `temporal_analysis_v2/stage_detection_proportions_by_date.png` | Accessible |
| Figure 6 stage density | `temporal_analysis_v2/stage_density_per_validation_image.png` | Accessible |
| Table 5 date summary | `temporal_analysis_v2/date_summary.csv` | Accessible |

No recommended existing PNG or CSV figure/table path was inaccessible. Figure 1 is intentionally marked missing in `FINAL_RESEARCH_RESULTS.md`; no substitute should be claimed as finished.

## Manuscript correction recommendation

- Preserve all proposal/status fields and add reconciliation language instead of overwriting historical records.
- State that E00 is a completed, configuration-level reproduction.
- Retain exact test AP50–95 values.
- Do not publish per-class validation AP50–95 values without a recovered exact source artifact.
- Treat validation fixed-confidence P/R and test fixed-confidence P/R as separate operating-point measurements.
- Reuse only the verified plots and image examples listed above.
- Keep density and temporal interpretations explicitly model-derived until independent biological or coordinate-grounded validation is available.

## Read-only audit conclusion

No training, inference, test re-evaluation, dataset modification, weight modification, report deletion, overwrite, commit, or push was performed.
