# Phase 2 experiment launcher and records

These YAML files are research configuration records for three controlled experiments. They are not standalone Ultralytics `cfg` files; the repository launcher reads them, validates the options, and invokes Ultralytics. The runner resolves these required environment variables:

- `ARIAPL_BUD_DATA_YAML`: generated six-class group-aware data config.
- `ARIAPL_BUD_SPLIT_PLAN`: group-aware split provenance CSV.
- `YOLO11N_PRETRAINED`: local pretrained YOLO11n checkpoint.
- `PHASE2_OUTPUT_DIR`: external output root. Each launch gets a unique timestamped subdirectory and refuses a collision.

The configs use fixed seed 42, explicit AdamW, `lr0: 0.001`, and `momentum: 0.9` (AdamW beta1), with `lrf: 0.01`, `weight_decay: 0.0005`, and `warmup_bias_lr: 0.0` unchanged. E01 changes maximum epochs to 75; E02 changes image size to 800. The original baseline used `optimizer=auto`; from the saved baseline args, checkpoint version 8.4.106, installed selection code, dataset size, and LR history, we infer it selected AdamW with these effective settings. The optimizer state was stripped and the original log is unavailable, so this is a reconstruction from saved evidence. E00 is a configuration-level reproduction, not a strict reproduction. Details and limits are in [the experiment methodology record](../../../docs/experiments/phase2.md).

All three configs and the validation-only evaluation protocol were validated using Python 3.14.6, PyTorch 2.13.0, and Ultralytics 8.4.106. Their training arguments are supported by that Ultralytics version. The source group-aware split audit found 4,897 train, 611 validation, and 612 test images, zero missing label files, and zero cross-split source groups. The launcher additionally requires valid existing train/validation caches to prevent Ultralytics from writing rebuilt caches into source data.

## Completed feasibility benchmark

E02 was run for a maximum of three epochs at 800 pixels, batch 16, on MPS. This was a runtime/memory feasibility benchmark only, not a research experiment or a basis for model selection. It used train and validation only; it did not use the test split. The run and full logs are at `/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments/E02_yolo11n_img800_benchmark_20261214T220613725453+0530_ec0957f8/`. See `experiment_metadata.json` and `training.log` there for measured times and device observations. The generated dataset fingerprint was unchanged before versus after training.

The three-epoch benchmark used `optimizer=auto`; its console showed AdamW at LR 0.001 and momentum 0.9, ignoring the nominal `lr0=0.01` and `momentum=0.937`. The local and external E00/E01/E02 configs now explicitly record the reconstructed effective AdamW settings. Exact pre-change config copies are preserved under `configs/experiments/phase2/configs/backups/pre_adamw_clarification/` locally and `backups/pre_adamw_clarification/` in the external framework. The external framework README was also backed up there before its status and optimizer documentation were updated.

## Commands

Run from the repository root with the project virtual environment. A benchmark is capped at three epochs; omit `--benchmark` only when an approved full experiment is intended.

```sh
ARIAPLBUD_DATA_YAML="/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml" \
YOLO11N_PRETRAINED="/Users/krishanth/Downloads/yolo11n.pt" \
PHASE2_OUTPUT_DIR="/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments" \
.venv/bin/python scripts/train_experiment.py \
  --experiment-id E02_yolo11n_img800 --benchmark
```

After approval, the exact E00 full-run command is:

```sh
ARIAPLBUD_DATA_YAML="/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml" \
YOLO11N_PRETRAINED="/Users/krishanth/Downloads/yolo11n.pt" \
PHASE2_OUTPUT_DIR="/Users/krishanth/Downloads/runs/detect/runs/ariaplbud/phase2_controlled_experiments" \
.venv/bin/python scripts/train_experiment.py \
  --experiment-id E00_yolo11n_reproduction
```

`experiment_register.csv` continues to mark full E00/E01/E02 experiments `proposed_not_run`. No training was started by this optimizer clarification.
