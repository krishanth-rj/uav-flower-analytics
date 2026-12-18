# Journal Manuscript Blueprint

**Status:** Research-planning document, not a manuscript or a claim that the study is submission-ready.  
**Evidence base:** Completed E00 records and current manuscript figures/captions inspected on 2026-12-17.  
**Core scope:** UAV-acquired orchard imagery, six-class flower developmental-stage object detection, and descriptive downstream analyses of model predictions in image space and by acquisition-date folder.

## 1. Proposed title

Choose a title only after the target journal, dataset attribution, and final scope are settled.

1. **UAV-Based Detection of Apple Flower Developmental Stages with Image-Space Density and Date-Wise Prediction Summaries**
2. **Six-Class Apple Flower Developmental-Stage Detection in UAV Imagery: A Group-Aware YOLO11n Evaluation**
3. **Object Detection of Apple Flower Developmental Stages from UAV Imagery and Descriptive Image-Space Analysis**

All three titles avoid implying geographic density, biological tracking, pollinator monitoring, or prediction of future bloom readiness.

## 2. Abstract outline

Draft the abstract only after the mandatory evidence and reporting gaps in Section 15 are addressed. Target a structured abstract if required by the journal.

- **Background:** Explain the practical value of observing apple flower developmental stages and the potential of UAV imagery for image-based observation. Support motivation with cited horticulture and computer-vision literature; do not imply that this study measures orchard-level flower abundance.
- **Objective:** Evaluate a YOLO11n detector for six annotated stages in UAV imagery and demonstrate descriptive image-space grid counts and date-folder summaries from saved validation predictions.
- **Methods:** Identify AriAplBud, the 6,120-image group-aware split (4,897 train / 611 validation / 612 test), six classes, YOLO11n at 640-pixel input, the configuration-level reproduction caveat, and evaluation protocol. Explain that test was a one-time evaluation of the frozen checkpoint.
- **Results:** Report aggregate validation and test precision, recall, mAP@0.50, and mAP@0.50:0.95. Explicitly disclose that the source validation summary does not restate the aggregate P/R operating point, while test P/R are reported at max F1; keep fixed-confidence test P/R separate. Describe the per-class AP50 pattern and main validation confusions. State that density and temporal analyses are model-derived demonstrations, including their sample sizes and thresholds—not biological ground truth.
- **Conclusion:** Limit conclusions to detection performance on the available split and descriptive visualization of saved predictions. Explicitly state that no ground-calibrated density, individual-flower trajectories, unseen-date generalization, or biological transitions were established.
- **Keywords to consider:** apple; flower developmental stage; object detection; UAV imagery; YOLO11n; group-aware evaluation; image-space analysis. Confirm journal indexing terminology.

Do not include uncertainty intervals or significance claims unless a suitable repeated-run or sampling analysis is completed and described.

## 3. Research problem and motivation

Apple flower development is represented in the dataset by six visually labeled categories: `tip`, `half-inch_green`, `tight_cluster`, `pink`, `bloom`, and `petal_fall`. Identifying these stages in orchard imagery is a potentially useful computer-vision task, but adjacent stages can be visually similar, small objects can be difficult to localize, and detections in dense scenes can overlap.

The current work asks whether a compact YOLO11n detector can recognize these six labeled categories in UAV-acquired images under a group-aware image split, and whether its saved validation predictions can be summarized transparently as image-space cell counts and acquisition-date-folder distributions. The latter analyses illustrate output representations; they do not measure verified flower abundance or individual biological change.

Motivation must be connected to cited evidence about orchard phenology, flower-stage observation, UAV imaging, and agricultural object detection. Avoid general claims about labor savings, yield improvement, pollination, or operational readiness unless directly supported by measured outcomes or cited and clearly distinguished as motivation.

## 4. Research gap

### Defensible provisional framing

The available project artifacts establish a **project-specific evaluated case**, not a literature-wide research gap. A defensible gap statement may be developed around the need to evaluate six-stage apple-flower detection under a group-aware split and to distinguish detector metrics from exploratory downstream summaries in image coordinates and date folders. Whether this combination is novel, under-studied, or technically distinctive must be established through a documented literature search.

### Evidence needed to establish the gap

Search and synthesize peer-reviewed work on:

1. Apple and other fruit-tree flower/phenology stage recognition, including label definitions and stage-boundary ambiguity.
2. UAV and close-range orchard imaging for flower or fruit detection, including acquisition conditions, scale, occlusion, and viewpoint.
3. Object-detection evaluation in agriculture, with attention to group-, tree-, plot-, site-, and date-aware split design.
4. Class imbalance and small-object detection in agricultural imagery.
5. Image-plane spatial summaries and the evidence required to convert image coordinates to ground-referenced density.
6. Temporal phenology monitoring designs, especially subject identity, repeated observations, sampling structure, and biological validation.
7. Dataset provenance, annotation protocols, inter-annotator agreement, and uncertainty reporting for agricultural vision datasets.

Use an explicit search strategy (databases, date searched, search strings, inclusion/exclusion criteria, and screening process). Record bibliographic details and verify primary sources. Do not invent references, summarize papers from titles alone, claim “first,” or assert that existing systems lack a capability until the search supports that conclusion.

## 5. Research objectives and research questions

### Objectives

1. Document the data, six stage labels, group-aware split, training configuration, and evaluation protocol reproducibly.
2. Quantify the E00 YOLO11n model's aggregate and per-class detection performance on validation and the independent test split.
3. Characterize validation-set errors, including observed class confusions, misses, localization sensitivity, and the influence of class imbalance as a descriptive association.
4. Demonstrate how saved validation predictions can be summarized in 8 × 8 image-space grids and by acquisition-date folders, while explicitly bounding what those summaries mean.
5. Identify which claims require additional annotation validation, baselines, repeated runs, or ground-referenced/longitudinal data.

### Research questions

- **RQ1:** What aggregate and per-class detection performance does the E00 YOLO11n configuration achieve on the group-aware validation split and the one-time independent test split?
- **RQ2:** Which developmental stages and error types (misses, class confusions, localization sensitivity, and crowded-scene outcomes) are most evident in the saved validation analysis?
- **RQ3:** What descriptive image-space count patterns and date-folder prediction distributions can be produced from saved validation predictions, and what limitations prevent interpreting them as ground-truth density or biological trajectories?

RQ3 is exploratory and descriptive. The current evidence cannot answer whether flowers develop over time, whether density estimates are accurate, or whether the date distributions generalize to other dates, orchards, or trees.

## 6. Explicit contributions

Subject to literature verification and completion of the mandatory items, the manuscript may claim these bounded contributions:

1. A documented six-class apple-flower detection evaluation on 6,120 UAV-acquired images using a fixed group-aware train/validation/test split.
2. A transparent configuration-level reproduction of a YOLO11n detection setup, with aggregate and per-class validation and one-time independent test results.
3. A validation error analysis describing observed stage confusions, difficult classes, and crowded-scene examples without treating model disagreement as confirmed annotation error.
4. Demonstrations of image-space 8 × 8 prediction counts and date-folder summaries from saved validation predictions, with explicit boundaries between model outputs and biological measurements.

Do **not** claim a new detection architecture, strict or bitwise reproduction, a comparative state of the art, validated orchard density measurement, geographic mapping, individual flower tracking, pollination detection, pollinator visitation monitoring, bloom-readiness prediction, yield prediction, or biological growth trajectories.

## 7. Related-work structure and evidence required

Organize the review from the biological observation problem to the technical evaluation and then the limits of downstream interpretation.

### 7.1 Apple flowering and stage definitions

- Cite authoritative horticultural/phenology sources for the six stage names and their accepted definitions.
- Establish whether `half-inch_green` and the other labels match a recognized scale, local annotation convention, or dataset-specific taxonomy.
- Explain the biological relevance of stage identification without treating image labels as direct measurements of flowering intensity or tree state.

### 7.2 UAV and orchard imagery

- Review UAV/close-range orchard imaging for flowers, buds, fruit, and canopy structure.
- Report acquisition setups only when the cited study or project records actually document them.
- Discuss viewpoint, illumination, occlusion, object scale, image resolution, and date sampling as potential factors.
- Project-specific UAV model, camera, flight altitude, overlap, weather, site, cultivar, and acquisition protocol are not established in the current manuscript evidence and must be obtained or clearly reported unavailable.

### 7.3 Agricultural object detection

- Review relevant detector families and evaluation practices used in orchard/agricultural vision.
- Establish why YOLO11n and 640-pixel input were selected; cite primary/official sources and date/version the software used.
- Compare like with like: task, class definitions, dataset split, IoU/confidence protocol, and evaluation metrics.
- Identify appropriate, reproducible baselines before making claims of relative advantage.

### 7.4 Imbalance, small objects, and adjacent-stage confusions

- Review evidence on long-tailed agricultural classes, small-object detection, occlusion, and visually adjacent categories.
- Use the E00 class counts and error analysis as project results, not as proof that imbalance or object size caused the measured performance.

### 7.5 Evaluation validity and annotation quality

- Review group-aware splits and leakage risks in image collections with related views, acquisition dates, trees, or source groups.
- Review annotation protocols, expert adjudication, agreement metrics, and treatment of uncertain stage boundaries.
- Explain why the current curated provisional review does not estimate label error prevalence.

### 7.6 Spatial and temporal interpretation

- Review methods that convert image detections into ground-referenced density and what calibration/georeferencing is required.
- Review longitudinal plant/flower monitoring requirements, including linked identities and repeated observation protocols.
- Use this literature to state why the current grid and date-folder outputs remain image-space and prediction summaries only.

## 8. Methodology structure

### 8.1 Study design and scope

Describe this as a retrospective computer-vision evaluation and descriptive analysis of saved validation predictions. State the task boundaries and distinguish measured model metrics from model-derived demonstrations.

### 8.2 Dataset and labels

- Dataset: AriAplBud, 6,120 valid images; source location and authoritative external artifacts are documented in [the dataset record](../dataset/ariaplbud.md).
- Classes, in canonical order: `tip`, `half-inch_green`, `tight_cluster`, `pink`, `bloom`, `petal_fall`.
- Image dimensions in the validation error analysis: 1920 × 1080.
- Report the class counts by split and imbalance. Training instances: tip 374; half-inch_green 1,084; tight_cluster 15,424; pink 20,808; bloom 35,987; petal_fall 15,211.
- Cite the data source, permission/license, collection location/site, cultivar(s), sensor/camera and acquisition details if recoverable. Do not guess missing values.
- Include the label ontology, annotation instructions, annotator qualifications, quality control, treatment of ambiguous boundaries, and missing/empty-label conventions. These are not fully established by current documentation.

### 8.3 Group-aware split

The audited split uses seed 42 and keeps audited multi-image source groups within one split; reported integrity checks found no group leakage. Counts are 4,897 training / 611 validation / 612 test images and 88,888 / 11,274 / 10,305 labeled instances. Every audited acquisition-date folder occurs across splits. Therefore the test is not a date-held-out generalization test. Describe the split unit precisely and include the actual group construction/algorithm from the external split plan before submission.

### 8.4 Detector and training

Describe YOLO11n object detection, initialized from the documented pretrained checkpoint, input size 640, batch size 16, 50 epochs completed, seed 42, patience 15, MPS device, and Ultralytics 8.4.106 / Python 3.14.6 / PyTorch 2.13.0. Include the resolved training settings from the saved configuration, including AdamW, initial learning rate 0.001, momentum/beta1 0.9, and other relevant optimizer and augmentation settings. Confirm whether each value is reproducible and identify the source artifact.

State prominently: **E00 is a configuration-level reproduction, not a strict or bitwise reproduction of the earlier baseline.** The earlier optimizer log and optimizer state were unavailable; the effective AdamW settings were reconstructed from saved arguments and Ultralytics selection behavior. MPS deterministic warnings preclude claiming bitwise determinism.

### 8.5 Downstream prediction analyses

- **Image-space density:** saved predictions from five validation images in one date folder; confidence ≥0.25; each detection assigned to an 8 × 8 grid cell using its bounding-box center. This is a workflow demonstration only, not a representative sample or verified count.
- **Temporal summary:** saved validation predictions from 611 images in nine date folders; confidence ≥0.25; 12,387 predictions. Images may be different trees or views and have no linked flower identities. The `092520` folder contains 247 images and one detection; its single prediction must not be interpreted as a meaningful stage distribution.
- State that neither analysis uses GPS/georeferencing, image-to-ground calibration, manual verification of predicted abundance, or linked repeated individual-flower observations.

## 9. Experimental design and evaluation protocol

### Completed E00 evidence

- E00 completed 50/50 epochs. The run is a configuration-level reproduction.
- Validation best-checkpoint evaluation: 640-pixel images, IoU 0.7, max detections 300, AP confidence floor 0.001 as described in the research-results package.
- Final test evaluation: frozen E00 `best.pt`, test split only, 612 images / 10,305 instances; 640 pixels, batch 16, MPS, `conf=0.001`, IoU 0.7, max detections 300. Test evaluation was performed once; no test-informed tuning.
- Confusion matrices use confidence 0.001 and IoU 0.7 and include background.
- Validation error diagnostics use confidence ≥0.25 and IoU ≥0.50, greedy same-class matching for class precision/recall, and a separate class-agnostic matching pass to identify class confusions. Do not conflate these discrete diagnostic metrics with the standard aggregate validation metrics.
- Test P/R at confidence 0.25 are interpolated from Ultralytics class-wise confidence curves and macro-averaged. They are distinct from max-F1 operating-point P/R.

### Metrics and reporting

Report precision, recall, mAP@0.50, and mAP@0.50:0.95 with exact evaluation settings. Include per-class AP50 for validation and test. Per-class validation AP50–95 is unavailable in inspected records and must not be estimated. Keep validation/test splits explicit. Treat results as descriptive for this dataset/split; there is no repeated-seed uncertainty or statistical-significance analysis.

## 10. Results section structure using actual E00 results

### 10.1 Dataset composition and split

Present split sizes, total labeled instances, class distribution, and empty-label images. Note the extreme training imbalance (tip 0.4%, half-inch_green 1.2%, bloom 40.5%) and that all dates occur across splits.

### 10.2 Aggregate validation and independent test performance

| Metric | Validation | Independent test |
|---|---:|---:|
| Precision | 0.619 (validation source operating point not restated) | 0.5981 (max-F1 operating point) |
| Recall | 0.607 (validation source operating point not restated) | 0.6438 (max-F1 operating point) |
| mAP@0.50 | 0.632 | 0.6360 |
| mAP@0.50:0.95 | 0.332 | 0.3381 |

Use the source report's operating-point caveat: validation's short report does not restate its aggregate P/R definition. Test max-F1 P/R is 0.5981/0.6438, while macro P/R at confidence 0.25 is 0.5986/0.6355. Do not assert that the validation aggregate values were calculated identically to test max-F1 values or compare test fixed-confidence P/R with validation error-analysis greedy-matcher P/R as if calculated identically.

### 10.3 Per-class AP50

| Class | Validation AP50 | Test AP50 | Test AP50–95 |
|---|---:|---:|---:|
| tip | 0.281 | 0.3119 | 0.1591 |
| half-inch_green | 0.432 | 0.4773 | 0.2659 |
| tight_cluster | 0.872 | 0.8727 | 0.5232 |
| pink | 0.759 | 0.7560 | 0.3524 |
| bloom | 0.837 | 0.8444 | 0.4561 |
| petal_fall | 0.609 | 0.5534 | 0.2717 |

Per-class test values above are rounded from the saved test evaluation. Per-class validation AP50–95 is not reported because exact values were not found. Describe the lower AP50 for tip and half-inch_green and the observed validation/test differences descriptively, not as statistically meaningful.

### 10.4 Validation error analysis

Report the main class-agnostic matched confusions at IoU ≥0.50 and confidence ≥0.25: pink→bloom (48), bloom→pink (46), and half-inch_green→tight_cluster (32). Describe the many unmatched tip and half-inch_green instances, localization sensitivity, and crowded scenes with the exact matching definitions. Do not infer annotation defects or causality from disagreement.

### 10.5 Image-space density demonstration

Report the five-image, one-date validation sample with 40 detections (tip 2, half-inch_green 10, tight_cluster 27, pink 1) at confidence ≥0.25. State the 8 × 8 cell assignment rule. Explicitly state that this is a demonstration of image-space model-prediction counts, not measured geographic or orchard density and not validated biological abundance.

### 10.6 Date-folder prediction summary

Report 611 validation images, nine date folders, and 12,387 predictions at confidence ≥0.25. Summarize the descriptive composition changes without calling them growth or transitions. Flag `092520`: 247 images but only one prediction. Refer to it as non-interpretable as a distribution.

## 11. Discussion structure

1. **Main findings:** Summarize the measured six-class detector performance, relative class results, and observed confusions; distinguish validation evidence from the one-time final test.
2. **Class-specific interpretation:** Discuss tip and half-inch_green performance in relation to class imbalance, small-object distribution, and stage ambiguity as possible explanations, not causal findings.
3. **Localization and crowded scenes:** Interpret differences between IoU thresholds and visual examples cautiously; discuss matching competition/overlap and annotation ambiguity as alternatives.
4. **Relation to literature:** Compare only after the related-work search and only when datasets, labels, splits, and protocols are sufficiently comparable.
5. **Downstream analysis meaning:** Describe the grid and date-folder charts as reproducible summaries of model predictions. Explain why they are not geographic density estimates, verified counts, or longitudinal biological observations.
6. **Practical scope:** Restrict implications to the evaluated imagery and protocol. Do not claim operational readiness, orchard management benefits, or generalization to unseen dates/sites without evidence.
7. **Threats to validity:** Address dataset composition, split design, one-run evaluation, optimizer reconstruction, annotation quality, and external artifact reproducibility.

## 12. Limitations

- **Dataset representativeness and provenance:** the active dataset and split artifacts are external to the repository. Site, cultivar, acquisition setup, permissions/license, and full collection protocol are not established in the current documentation.
- **No unseen-date generalization:** every date folder appears across train, validation, and test.
- **Class imbalance:** tip and half-inch_green are scarce; bloom is the largest training category.
- **Annotation uncertainty:** stage boundaries and possible omissions remain uncertain. A curated 28-image review (16 ambiguous, 11 legitimate model errors, 1 possible missing annotation) was provisional, not independent expert adjudication, and cannot estimate dataset-wide error prevalence.
- **Single model/configuration:** one E00 training run and one test evaluation; no repeated-seed analysis, uncertainty intervals, or statistical tests.
- **No comparative baselines or ablations:** no completed controlled comparison against alternative detectors, input sizes, training durations, or component changes. E01 and full E02 remain proposed; the E02 three-epoch benchmark is feasibility-only.
- **Reproduction caveat:** configuration-level reproduction, missing original optimizer state/log, reconstructed effective AdamW settings, and MPS nondeterminism warnings.
- **Metric availability/consistency:** per-class validation AP50–95 unavailable; validation aggregate P/R operating-point details are not fully restated; diagnostic P/R and standard P/R use different procedures.
- **Density validity:** five images from one date; no manual grid counts or count-error metrics. The separate 10-image manual-reference template is blank. Image-grid cells are not equal ground areas.
- **Temporal validity:** predictions are grouped by folder, not linked by flower or tree identity. Views, trees, lighting, sampling, visibility, and prediction error may explain date differences. The one-detection date is not interpretable.
- **Reproducibility/access:** dataset, checkpoints, and some authoritative E00 outputs reside outside the repository; submission must provide a stable, permission-compliant access or archival plan.

## 13. Future research directions

Clearly label these as proposed work, not capabilities demonstrated here:

1. Obtain qualified, blinded expert adjudication of a representative sample and a written six-stage annotation protocol; quantify inter-annotator agreement and adjudication outcomes.
2. Establish independent external validation across held-out acquisition dates, trees, orchards, cultivars, and/or sites, with split units chosen to match the intended generalization claim.
3. Compare the selected detector against justified, documented baselines under matched data splits, input resolution, compute budgets, tuning rules, and evaluation protocol.
4. Conduct controlled ablations for image scale, training duration, class-aware sampling/loss, and other justified interventions; use validation-only selection and preserve the final test set.
5. Repeat training across prespecified seeds and report variability/uncertainty; use statistical procedures that respect the sampling unit and avoid treating correlated images as independent.
6. Complete blinded manual cell-count references for the prepared validation examples; quantify count bias/error and inter-rater reliability before claiming density accuracy.
7. For geographic density, acquire/derive georeferencing and image-to-ground calibration and validate ground-area estimates against independent measurements.
8. For biological temporal development, prospectively link trees/branches/flowers, repeat observations under a documented protocol, and validate model labels against experts. Do not infer individual growth trajectories from the current date-folder aggregate.
9. Study confidence calibration, detection operating-point selection, and robustness to illumination/viewpoint only with predefined protocols and appropriate held-out data.

## 14. Proposed manuscript figure and table placement

### Figures

Place figures close to first mention, in this order; adapt numbering to the journal template.

| Item | Proposed location | Purpose and interpretation |
|---|---|---|
| Figure 1 — Methodology/system architecture | Methods, after dataset split and evaluation overview | Show acquisition, annotation, exact group-aware split counts, training/validation/model selection, frozen checkpoint and independent test, then clearly separate validation prediction analytics. Retain no-GPS and no-flower-identity limitations. |
| Figure 2 — Per-class AP50 | Results, after aggregate metrics | Compare validation and independent-test per-class AP50 using separate series; values are descriptive, with no uncertainty or significance implication. |
| Figure 3 — Confusion matrices | Results, after per-class results | Show validation and independent-test matrices at their documented confidence/IoU settings, including background; interpret as descriptive outcomes. |
| Figure 4 — Qualitative examples | Results, following error analysis | Retain controls, classification errors, and crowded scene; state validation-only and selected-example scope. |
| Figure 5 — Image-space density | Results, after explaining the demonstration | Label 8 × 8 image-space cell counts and confidence; prominently state the five-image scope and no-GPS/no-calibration limits. Do not call it orchard or geographic density. |
| Figure 6 — Date-wise prediction distributions | Results, after temporal summary method | Show model-predicted counts/proportions by date; flag `092520` and state that no linked flower identities or trajectories exist. |

Figure assets and captions are in [`docs/figures/`](../figures/). Use captions as a starting point and check all final manuscript wording against the journal's style.

### Tables

1. **Table 1 — Dataset split and class composition:** image and labeled-instance counts by split and class; disclose 275 empty-label test images and class imbalance. Reconcile all totals with the authoritative dataset outputs.
2. **Table 2 — Training configuration and reproducibility:** model/checkpoint provenance, input size, epochs, batch, optimizer, relevant augmentation settings, software/device, seed, runtime, and configuration-level reproduction caveat.
3. **Table 3 — Aggregate metrics and evaluation protocol:** validation/test P, R, mAP@0.50, mAP@0.50:0.95; define P/R operating points and separate fixed-confidence from max-F1 values.
4. **Table 4 — Per-class results:** validation/test AP50 and available test AP50–95; explicitly mark validation per-class AP50–95 unavailable rather than filling or estimating it.
5. **Table 5 — Date-folder predictions:** image counts, predicted detections, detections per image, and class proportions; identify all values as model-derived validation predictions and flag the one-detection folder.

Do not construct a table comparing different studies until labels, test protocols, and splits are demonstrably comparable.

## 15. Evidence still missing before journal submission

### Mandatory for a credible, reproducible submission

1. **Literature-backed gap and contribution:** complete and document the search; cite verified primary sources; narrow claims to what the search and results support.
2. **Dataset provenance and rights:** establish source citation, access/redistribution terms, collection location/site and cultivar if available, collection dates, UAV/camera details, and any ethics/permissions. Keep unknown fields explicitly unknown.
3. **Annotation method:** recover label definitions, annotator workflow, quality checks, and policy for ambiguous stages, empty-label images, occlusion, and missing objects. Obtain expert adjudication or make annotation uncertainty a prominent limitation with no label-quality claim.
4. **Reproducible protocol and artifact package:** archive or provide permitted access to the dataset/split definition, configs, checkpoint provenance, exact source versions, software environment, and result records. Explain external paths that will not exist for readers.
5. **Resolve status inconsistency:** `docs/experiments/phase2.md` and the experiment register still mark E00 as proposed/not run while the run metadata records completion. Reconcile this with an additive audit/status note that preserves the historical proposal record.
6. **Metric traceability:** confirm per-class ordering, exact values, units/rounding, confidence and IoU settings, max detections, and operating-point definitions in the manuscript tables. Do not report unavailable validation AP50–95.
7. **Claim boundary:** present Figures 5–6 as prediction demonstrations only. Do not report validated density accuracy or biological change. Figure 4 is curated, not a performance sample.
8. **Journal checks:** confirm target journal scope, article type, word/figure/table limits, data/code availability requirements, image DPI/typeface requirements, and reference style. Finalize figure sizing and standalone captions.

### Mandatory if the manuscript makes stronger comparative or measurement claims

- **Comparative detector-performance claims:** run prespecified baseline comparisons under the same split and fair tuning/compute protocol; without these, do not claim superiority or state-of-the-art performance.
- **Causal claims about imbalance, size, augmentation, resolution, or training duration:** run controlled ablations with validation-only selection; otherwise frame these factors as hypotheses.
- **Density accuracy or abundance claims:** complete independent manual counts with a predefined sampling and adjudication protocol; report count agreement/error. Geographic density additionally requires georeferencing and image-to-ground calibration.
- **Individual temporal development or transition claims:** collect linked, repeated flower/tree observations and validate stage transitions independently. The current date-wise aggregate cannot support these claims.
- **Uncertainty or significance claims:** conduct repeated training seeds and an appropriate uncertainty/statistical analysis at the correct sampling unit. A single split/run cannot support inferential comparisons.

### Prioritized research-work plan

**Priority 0 — Before drafting/submission**

1. Reconcile E00's completed status with the historical phase-2 proposal records without erasing history.
2. Secure dataset attribution, permissions, annotation protocol, and a reader-accessible reproducibility package.
3. Complete the literature search and state a narrowly supported research gap.
4. Freeze a results table from exact saved artifacts; preserve the distinction between standard and fixed-threshold P/R and unavailable validation AP50–95.
5. Decide the intended paper claim. If it is a single-model descriptive case study, disclose the lack of baselines/repeats and avoid comparative claims. If it claims methodological or performance advantage, add controlled baselines before submission.

**Priority 1 — Strongly recommended for journal strength**

1. Obtain expert review of ambiguous labels using a written protocol and representative sampling; preserve original labels and report adjudication separately.
2. Run fair detector baselines and prespecified ablations on validation, then perform at most one final evaluation on a frozen test set according to the agreed protocol.
3. Repeat model training with prespecified seeds and report variability; check reproducibility on the target compute stack.
4. Conduct external or date-/tree-held-out validation if the intended conclusion concerns generalization beyond this fixed split.

**Priority 2 — Required for expanded application claims**

1. Complete manual density references and quantify model-count agreement before discussing density accuracy.
2. Add geographic calibration/ground reference only for a future geospatial-density study.
3. Design linked repeated biological sampling only for a future individual-flower or phenology-trajectory study.

## Publication-readiness assessment

The project has a coherent applied detection result and sufficient saved evidence for a carefully bounded descriptive manuscript draft. **It is not yet ready for journal submission as a strong comparative or measurement-validation paper.** Current support is one YOLO11n configuration-level reproduction, one group-aware split, one final test evaluation, curated error examples, a five-image image-space demonstration, and validation-date prediction summaries. There are no completed alternative-model baselines, ablations, repeated-seed uncertainty estimates, expert-confirmed annotation-quality estimates, density reference counts, unseen-date evaluation, geographic calibration, or linked flower identities.

A narrow case-study submission may be feasible after the mandatory provenance, annotation, literature, status-reconciliation, and reproducibility items are addressed and all claims are constrained to the available evidence. Any claim of superiority, calibrated density, biological development over time, or generalization beyond the evaluated split requires additional experiments or data.

## Project records consulted

- [`FINAL_RESEARCH_RESULTS.md`](../experiments/FINAL_RESEARCH_RESULTS.md)
- [`MANUSCRIPT_PREPARATION_AUDIT.md`](../experiments/MANUSCRIPT_PREPARATION_AUDIT.md)
- [`E00_error_analysis.md`](../experiments/E00_error_analysis.md)
- [`E00_test_evaluation.md`](../experiments/E00_test_evaluation.md)
- [`phase2.md`](../experiments/phase2.md)
- [`ariaplbud.md`](../dataset/ariaplbud.md)
- [`split_and_evaluation.md`](../methodology/split_and_evaluation.md)
- [`annotation_review_status.md`](../research/annotation_review_status.md)
- [`FIGURE_AUDIT_REPORT.md`](../figures/FIGURE_AUDIT_REPORT.md)
- All six figure captions in `docs/figures/figure_1_caption.txt` through `figure_6_caption.txt`
