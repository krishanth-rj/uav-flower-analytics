# Legacy segmentation source archive

This directory preserves the tracked source and dependency snapshot from the repository's earlier two-class `bud` / `flower` segmentation project. The original README is retained verbatim as `legacy_project_README.md`; the original pinned environment is retained as `requirements.txt`; source modules are under `src/`. These files were moved from their original tracked locations without staging.

The ignored dataset, model weights, run checkpoints, evaluation plots, prediction images, and generated garden result were copied and checksum-verified in the external archive at `/Users/krishanth/uav-datasets/legacy_flower_segmentation_archive/`. Its `ARCHIVE_MANIFEST.csv` records all archived file sizes and SHA-256 hashes. The archived data README and Roboflow attribution remain with the copied dataset.

The current AriAplBud dataset, split plan, checkpoints, and experiment outputs remain outside this repository. The archived code is retained for reference; it is not the active six-class detector implementation.
