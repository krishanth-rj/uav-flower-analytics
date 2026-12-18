# Phase 2 controlled experiment plan

This plan originally listed all three full experiments as proposed and not run. E00 has since completed; E01 and full E02 remain proposed and have not been run. The separate E02 three-epoch benchmark was a feasibility run only, not a full experiment or model-selection result. The table preserves the original planned scope while reporting current execution status. Configs are in `configs/experiments/phase2/configs/` and use path placeholders resolved by the launcher.

| ID | Model | Image size | Max epochs | Optimizer | Primary comparison | Status |
|---|---|---:|---:|---|---|---|
| E00 | YOLO11n | 640 | 50 | AdamW, LR 0.001, beta1 0.9 | Configuration-level reproduction of the group-aware baseline | Completed (50 epochs; initially proposed_not_run) |
| E01 | YOLO11n | 640 | 75 | AdamW, LR 0.001, beta1 0.9 | Maximum training duration only | Proposed, not run |
| E02 | YOLO11n | 800 | 50 | AdamW, LR 0.001, beta1 0.9 | Input resolution only | Proposed, not run; separate 3-epoch feasibility benchmark completed |

## Optimizer comparability and baseline reconstruction

The original group-aware baseline `args.yaml` records `optimizer=auto`, `lr0=0.01`, `momentum=0.937`, `nbs=64`, 50 epochs, batch 16, and 4,897 training images. Its checkpoint records Ultralytics 8.4.106, while its `results.csv` contains 50 epochs. The original optimizer-selection log was not retained, and the stripped checkpoint has no optimizer state. Therefore the optimizer cannot be directly read back from a saved optimizer object or original log.

Using the installed Ultralytics 8.4.106 selection code and the saved arguments, the effective baseline optimizer is reconstructed as AdamW. The selection code estimates iterations as `ceil(dataset_images / max(batch, nbs)) * epochs`; for this dataset that is `ceil(4897 / 64) = 77` per epoch. The expected totals are 3,850 for E00, 5,775 for E01, 3,850 for full E02, and 231 for the 3-epoch E02 benchmark. Each is below the 10,000 threshold. At six classes, the auto-selected settings are AdamW with LR 0.001 and beta1/momentum 0.9; `warmup_bias_lr` is set to 0.0. Saved LR history is consistent with this reconstruction but does not directly prove optimizer class.

For E00, E01, and E02, the configs now state those effective values explicitly: `optimizer: AdamW`, `lr0: 0.001`, and `momentum: 0.9`. Under the verified 8.4.106 selection behavior, this preserves the inferred effective optimizer settings while avoiding dependence on the `auto` threshold. `momentum` maps to AdamW beta1 in Ultralytics; beta2 remains 0.999. `lrf: 0.01`, `weight_decay: 0.0005`, and `warmup_bias_lr: 0.0` are preserved. The baseline's nominal `lr0: 0.01` and `momentum: 0.937` were ignored by auto-selection.

E00 is a configuration-level reproduction, not a strict or bitwise reproduction: the original log and optimizer state are unavailable, and MPS has warned that some operations lack deterministic implementations. The saved checkpoint version, arguments, source optimizer-selection code, and LR history support the reconstruction, but cannot substitute for the missing original runtime log.

E00 is the control configuration and completed for 50 epochs. Its saved metadata records completion, and the saved training results contain 50 epoch rows. The frozen E00 checkpoint was evaluated once on the independent test split; the test results are recorded in `docs/experiments/E00_test_evaluation.md` and the external run's `test_evaluation_final/` directory. E01 changes only maximum epochs to 75; the selected optimizer and initial LR remain the same, though the longer schedule changes the LR trajectory over training. Full E02 changes only resolution to 800 and remains unrun. The separate benchmark's three-epoch override and the full E02 config are both below the optimizer threshold and therefore use the same optimizer family and initial LR; the benchmark is not a performance result.

The planned experiments use the same group-aware dataset and validation protocol. Validation is used for model selection; test results are not used for tuning. For completed E00, the selected frozen model received one final test evaluation.

## Feasibility benchmark record

The 3-epoch E02 benchmark took 1,809.1 seconds (30m 9s), including validation and run finalization. Epochs took approximately 547.4, 613.7, and 620.0 seconds including per-epoch validation timing. Linear extrapolation gives about 8h 15m for 50 epochs; scaling the entire benchmark duration gives about 8h 23m. Actual time may vary with thermal conditions and system load. Ultralytics reported up to 14.5 GB in its MPS/GPU memory column on a 16 GB unified-memory Mac, without an OOM; this leaves limited headroom. The benchmark did not use the test split.

The benchmark console showed AdamW at LR 0.001 and momentum 0.9. The persisted `training.log` does not contain all Ultralytics logger messages, so its optimizer-selection line was not preserved there. Fixed seeds are set, but MPS nondeterminism warnings mean bitwise reproducibility is not assured.
