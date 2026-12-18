# Manuscript Figure Audit Report

## 1. Executive summary

Updated audit of the current six manuscript figures, all six standalone captions, E00 results, and supporting artifacts. All six PNGs are present with 300 dpi metadata; all six SVGs parse as valid XML. Figure 1 and Figure 4 have been revised since the earlier audit, and standalone captions are now present for Figures 1 and 2. The data reviewed support the figures' displayed metrics, counts, thresholds, and stated scientific limitations. No unsupported validation AP50–95 values or biological measurements were identified.

The revised Figure 1 separates dataset splits, model development, frozen-checkpoint final testing, and downstream validation-prediction analytics; lane labels are no longer clipped and primary flows do not cross. Figure 4 retains all six validation examples and omits per-instance text labels to improve readability while retaining boxes, including difficult/crowded examples and observed confusions. Dense box outlines still overlap where saved predictions overlap. Assess final type size and readability in the target journal layout, especially if figures are reduced to one column.

This report preserves historical audit findings where appropriate and distinguishes them from the current-state reassessment. No training, inference, or evaluation was run for this update.

## 2. Figure-by-figure audit

| Figure | PNG dimensions / resolution | SVG structure | Audit |
|---|---:|---|---|
| 1 — System architecture | 4830 × 3210 / 300 dpi | Valid XML; native SVG text; no embedded raster images | Current image and SVG verified. Train, validation, and independent test roles are distinct; validation supports selection/reporting, the frozen E00 checkpoint is used for one final test evaluation, and downstream validation-prediction analytics are separated. Labels fit in containers. The figure disclaims GPS/georeferencing, image-to-ground calibration, and individual-flower tracking. Standalone caption is present. |
| 2 — Per-class AP50 | 3593 × 2231 / 300 dpi | Valid XML; native SVG text; no embedded raster images | Grouped horizontal bars, readable class names, values, legend, axis labels, subtle gridlines, and 0–1 scale. Order is `tip`, `half-inch_green`, `tight_cluster`, `pink`, `bloom`, `petal_fall`. Displayed values match the reported validation AP50 and one-time test AP50 values at the shown precision. No significance markers or unsupported AP50–95 values. Standalone caption is present. |
| 3 — Confusion matrices | 4536 × 2240 / 300 dpi | Valid XML; 5 editable outer SVG text elements; 2 embedded raster matrix panels | Both panels include the six classes and background, clearly identify validation versus independent test, and label confidence 0.001 and IoU 0.7. Each matrix has its own color bar, with the same displayed 0–0.9 range. Matrix labels and values are rasterized from the source plots, not editable as SVG text; outer panel labels and threshold text are editable. Readable at full width, but matrix ticks are small at one-column width. |
| 4 — Qualitative validation examples | 4494 × 2540 / 300 dpi | Valid XML; editable panel/legend text; 6 embedded raster prediction images | All six selected validation examples remain. Panel headings distinguish correct-match controls, observed stage confusions, and a crowded scene. Ground-truth and prediction boxes use distinct solid/dashed encodings and a shared class-color key. Per-instance text is omitted, reducing label collisions; overlapping box outlines remain visible in dense scenes and faithfully retain difficult examples. Caption identifies the validation split and confidence ≥0.25 and does not present examples as an aggregate performance estimate. |
| 5 — Image-space density | 3788 × 2942 / 300 dpi | Valid XML; 179 editable SVG text elements; 5 embedded raster images | Two saved validation overlays are paired with 8 × 8 count grids. The caption and in-figure notes explain bounding-box-center cell assignment, confidence ≥0.25, the five-image/40-detection scope, model-prediction status, and absence of GPS or image-to-ground calibration. The two grids use the same absolute 0–2 count scale; overlay heat coloring is correctly described as per-image relative coloring. Overlay imagery is raster; grid graphics and surrounding labels remain vector/editable. |
| 6 — Temporal stage distribution | 4179 × 3097 / 300 dpi | Valid XML; 50 editable SVG text elements; no embedded raster images | Both panels use the same six class colors and order. The count panel shows dates and validation-image counts; the proportion panel visibly suppresses interpretation of the one-detection date `092520`. The figure and caption state the prediction threshold, totals, and limitations concerning different trees/views, unlinked identities, sampling, and detection error. Text is readable at full width; two-column placement is recommended, as scaling to one column will make date and legend labels small. |

SVG text is represented by native text elements and remains editable; all six SVGs parse as valid XML. Figures 3–5 include raster source plots or prediction imagery within vector layouts. Font files are not embedded; another system may substitute a font.

### Figure 4 source-image audit

The six panels use these manifest entries, all in the validation split:

- `042820_0039_review.jpg` — correct-match example.
- `051620_0200_review.jpg` — correct-match example.
- `050720_0003_review.jpg` — ground-truth pink predicted as bloom.
- `051320_0372_review.jpg` — pink/bloom stage-confusion example.
- `042320_0142_review.jpg` — half-inch_green predicted as tight_cluster.
- `042320_0432_review.jpg` — crowded scene with overlapping annotated objects.

The manifest records the first two as correct-control examples and the last as a crowded example. The confusion panels align with their manifest review categories. The current revised figure retains all six examples and omits per-instance text labels for legibility; it does not hide boxes, errors, or difficult cases. These are selected examples, not a random or independently sampled evaluation set.

## 3. Scientific accuracy checks

### Metrics and evaluation protocol

- **Figure 2:** The chart displays validation AP50 values `0.281, 0.432, 0.872, 0.759, 0.837, 0.609` and test AP50 values `0.3119, 0.4773, 0.8727, 0.7560, 0.8444, 0.5534`, in canonical class order. The test values agree with the saved `test_evaluation_final/evaluation_metrics.json` and `per_class_metrics.csv` when rounded as displayed; validation values agree with `E00_error_analysis.md`. The test set is identified as independent. There is no claim of multiple-run significance. Per-class validation AP50–95 is unavailable in the saved records and is not shown.
- **Figure 3:** `E00_test_evaluation.md` and the saved test evaluation metadata confirm test confusion-matrix confidence `0.001` and IoU `0.7`. The resolved E00 validation configuration confirms the same thresholds for validation. The test evaluator's normalized CSV divides each matrix entry by its true-class column total, including the background category; the source normalized plots and panels show this convention. The two panels therefore use compatible normalization and identical displayed color limits. They are descriptive outcomes on separate splits, not paired observations or significance tests. The caption's pink/bloom confusion statement is consistent with the error-analysis records.
- **Figure 4:** The manifest identifies all displayed examples as validation images. The original prediction overlays encode the ground-truth/prediction distinction and the caption states confidence ≥0.25. The selected examples support the stated correct-match, confusion, and crowding categories without asserting that all detections are correct.
- **Figure 5:** The saved density metadata and grid-count CSV support a five-image demonstration with 40 detections: tip 2, half-inch_green 10, tight_cluster 27, pink 1; the other two classes have zero. The shown examples are `041920_0037` (3 detections) and `041920_0059` (14 detections), totaling 17 in the panels. The caption correctly separates these two examples from the five-image sample total and states the image-space-only, no-GPS/calibration limitation. These are model predictions, not verified flower counts.
- **Figure 6:** The saved temporal summary confirms 611 validation images, nine acquisition-date folders, confidence ≥0.25, and 12,387 predictions. Per-date totals are:

  | Date folder | Validation images | Predictions |
  |---|---:|---:|
  | 041920 | 36 | 325 |
  | 042320 | 55 | 1,895 |
  | 042820 | 52 | 1,599 |
  | 050220 | 51 | 1,665 |
  | 050720 | 36 | 2,390 |
  | 051320 | 38 | 1,618 |
  | 051620 | 43 | 1,762 |
  | 052120 | 53 | 1,132 |
  | 092520 | 247 | 1 |
  | **Total** | **611** | **12,387** |

  The date totals sum to the metadata total. The single `092520` detection is one `tight_cluster` prediction; the figure marks its proportion as not interpreted. Its caution is appropriate and avoids treating the one observation as a meaningful distribution.

### Architecture and scope

Figure 1 split counts (4,897 train, 611 validation, 612 test; 6,120 total) and labeled-instance counts (88,888; 11,274; 10,305; 110,467 total) match `FINAL_RESEARCH_RESULTS.md`. The approximate split is 80/10/10 and groups are stated to stay within one split. The current diagram clearly separates train, validation, and independent test roles, identifies the frozen checkpoint and single final evaluation, places downstream analyses on saved validation predictions, and disclaims geographic mapping and linked flower identities. The earlier clipped lane label and tangled model/split arrows are corrected.

## 4. Cross-figure consistency

- The canonical stage names and order are consistent where displayed: `tip`, `half-inch_green`, `tight_cluster`, `pink`, `bloom`, `petal_fall`. Figure 3 adds `background` as required for the confusion matrices.
- Figure 6 uses consistent class colors across its two panels. Figure 2 uses separate colors for validation and test, not stage categories; Figure 4 uses green for ground truth and magenta for prediction. No cross-figure class-color contradiction was found.
- Terms such as “image-space,” “model-predicted,” “validation,” and “independent test” are used consistently. Figure 5 explicitly denies geographic interpretation; Figures 1 and 6 explicitly deny flower identity tracking or longitudinal biological claims.
- Figure 6 describes date-wise model predictions and states factors other than biological variation that may contribute. It does not claim individual-flower development, growth trajectories, or transitions.
- All six figures have standalone caption text files. Figure 1 and Figure 2 caption files are present and describe methodology/evaluation scope without unsupported claims.

## 5. Issues requiring correction, ranked

### Critical

None found in the inspected artifacts.

### Major

None identified in the current figure files during this update. The earlier Figure 1 flow/layout issues were corrected. Figure 4 keeps all six source examples and retains overlapping boxes only where detections overlap in the original scenes.

### Minor

1. **All six figures** — Verify text size and legibility at the target journal's final layout. Figures 3–6 contain dense content that may require full-width placement; the appropriate size depends on the journal's production requirements.
2. **All six SVG files** — SVG XML is valid and text is native/editable, but fonts are not embedded. Confirm font availability or follow the journal's font-conversion policy. Figures 3–5 contain raster source plots or imagery within otherwise vector layouts.

## 6. Publication-readiness verdict

**Content and file-integrity checks pass; final typesetting review remains.** The current six PNGs and SVGs are present, PNGs have 300 dpi metadata, SVGs parse as valid XML, and all six standalone captions are present. The underlying metrics, split counts, thresholds, density totals, and temporal totals are consistent with the inspected E00 evidence, and no scientific overclaim was found in the captions. Figure 1's previous layout concerns are resolved. Figure 4 retains all examples and communicates their categories, though box outlines necessarily overlap in dense scenes. Check font size and placement at the target journal's final layout before submission.

### Historical findings retained

The preceding audit identified clipped Figure 1 text and crossed arrows, crowded Figure 4 per-instance labels, and missing standalone captions for Figures 1 and 2. Those findings describe an earlier figure revision and are retained for provenance; the current files and captions have since been revised and verified as summarized above.

## Sources inspected

- `docs/experiments/FINAL_RESEARCH_RESULTS.md`
- `docs/experiments/MANUSCRIPT_PREPARATION_AUDIT.md`
- `docs/experiments/E00_error_analysis.md`
- `docs/experiments/E00_test_evaluation.md`
- E00 `resolved_config.yaml`
- E00 `test_evaluation_final/evaluation_metrics.json`, `per_class_metrics.csv`, and `confusion_matrix_normalized.csv`
- E00 `error_analysis_final_v2/visual_examples/example_manifest.csv`
- E00 `image_space_density_sample_v2/run_metadata.json`, `image_manifest.csv`, and `per_image_grid_counts.csv`
- E00 `temporal_analysis_v2/run_metadata.json`, `date_summary.csv`, `stage_by_date.csv`, and `validation_image_counts.csv`
- All six PNGs, all six SVGs, and all six caption text files in `docs/figures/`
