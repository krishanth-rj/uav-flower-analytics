# UAV-Based Flower Developmental Stage Detection and Spatial Bloom Analytics

This repository documents and preserves code from an earlier flower/bud segmentation prototype and the research records for the current AriAplBud project. The active research task is six-class object detection of flower developmental stages in UAV imagery.

## Current research dataset

The AriAplBud dataset is maintained outside this Git repository at `/Users/krishanth/uav-datasets/ariaplbud`. Its group-aware split plan and generated YOLO dataset configuration are also external. The audited split contains 6,120 images: 4,897 train, 611 validation, and 612 test. The split uses seed 42 and keeps audited source groups within one split. Class IDs are `0 tip`, `1 half-inch_green`, `2 tight_cluster`, `3 pink`, `4 bloom`, and `5 petal_fall`.

Dataset files, model checkpoints, training runs, predictions, and evaluation artifacts are intentionally kept outside this repository. See [dataset documentation](docs/dataset/ariaplbud.md) for provenance and limitations.

## Current implementation status

The files under [`archive/legacy_segmentation/`](archive/legacy_segmentation/) preserve the previous two-class `bud` / `flower` segmentation project. They are archived for provenance and are not an implementation of the current AriAplBud detector. A minimal reproducible launcher for individual configured YOLO detection experiments is now available at [`scripts/train_experiment.py`](scripts/train_experiment.py), with validation and overwrite safeguards in `src/training/`. The repository still has no separate spatial bloom analytics implementation. The Phase 2 YAML files under [`configs/experiments/phase2/`](configs/experiments/phase2/) are research records consumed by this launcher, not standalone Ultralytics configuration files.

## Baseline and research status

The completed E00 YOLO11n group-aware run and its final test evaluation are stored outside this repository. The reported test metrics are precision 0.598, recall 0.644, mAP@50 0.636, and mAP@50–95 0.338; validation metrics are precision 0.619, recall 0.607, mAP@50 0.632, and mAP@50–95 0.332. These are results from one completed run, not evidence of repeated-run variability or broad generalization. Reproducing the run requires the external dataset and the recorded software/device context. See [methodology and evaluation protocol](docs/methodology/split_and_evaluation.md).

A 28-image validation review generated provisional AI-assisted visual verdicts. No annotation corrections were confirmed, and original labels were preserved. This curated review is not a dataset-wide error-rate estimate; see [annotation review status](docs/research/annotation_review_status.md).

## Phase 2

Three controlled experiments are documented: a configuration-level YOLO11n baseline reproduction, a longer training duration, and a larger image size. E00 is completed: its saved metadata records 50 training epochs, and its frozen checkpoint received one independent final test evaluation. E00 is not a strict or bitwise reproduction. The original baseline used `optimizer=auto`; saved arguments, checkpoint version 8.4.106, implementation behavior, and LR history support an AdamW reconstruction. E01 and full E02 remain proposed and have not been run. A separate three-epoch 800-pixel E02 feasibility benchmark completed; it is not a full experiment or research result. Experiment configs use environment-style path placeholders and preserve validation-only model selection. See [Phase 2 plan](docs/experiments/phase2.md) and the config records. No claim of unseen-date generalization is made: all audited date folders are represented across the splits.

## Repository and external artifacts

The external legacy archive at `/Users/krishanth/uav-datasets/legacy_flower_segmentation_archive/` holds checksum-verified copies of the removed ignored dataset, weights, runs, and generated outputs. Its manifest records archived file paths, sizes, and SHA-256 hashes. The current AriAplBud data and checkpoints have not been copied into this repository.

The launcher trains only the selected experiment and performs Ultralytics' configured validation during training; it blocks test-split use for training and model selection. It writes runs to unique output directories and records resolved config, software/device metadata, logs, and epoch timing. It does not yet implement the project's spatial bloom analytics. See the Phase 2 README for local setup and commands. Do not treat the archived legacy code as the current six-class pipeline.
