# Split and evaluation methodology record

## Split integrity

The current AriAplBud work uses the fixed group-aware split generated with seed 42: 4,897 train, 611 validation, and 612 test images out of 6,120. Audited multi-image source groups are kept within a single split. Previously reported integrity checks found no group leakage. All audited date folders occur in all splits; results must not be described as performance on unseen dates.

## Model selection and evaluation

Validation is the model-selection split. The test split is reserved for final evaluation after experiment selection is frozen and must not be used for confidence or hyperparameter tuning. Reports should include precision, recall, AP/mAP@50, AP/mAP@50–95 per class, confusion matrices, and relevant error examples. Record confidence, IoU, image size, and maximum detections with each evaluation.

## Recorded baseline

The external YOLO11n group-aware baseline reported validation precision 0.619, recall 0.607, mAP@50 0.632, mAP@50–95 0.332; test precision 0.598, recall 0.644, mAP@50 0.636, mAP@50–95 0.338. Per-class baseline results and the original run artifacts remain in the external run directory. These values are transcribed historical results; this repository presently has no active AriAplBud evaluation runner to reproduce them.

## Annotation review

The 28 validation samples reviewed were curated difficult examples, not a random sample. Human/AI-assisted visual verdicts are provisional and cannot estimate dataset-wide error prevalence. No annotation edits were confirmed; original labels remain authoritative pending expert verification.
