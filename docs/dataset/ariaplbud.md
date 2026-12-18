# AriAplBud dataset record

## Location and preservation

The source dataset is external to this repository: `/Users/krishanth/uav-datasets/ariaplbud`. Its images and YOLO labels were not moved or edited during repository cleanup. The group split plan is `/Users/krishanth/uav-datasets/group_split_plan.csv`; the generated group-aware YOLO dataset and YAML are maintained outside the repository.

## Dataset and split

The audited collection has 6,120 valid images, assigned with seed 42:

| Split | Images |
|---|---:|
| Train | 4,897 |
| Validation | 611 |
| Test | 612 |

The split is group-aware: audited multi-image source groups remain intact within one split. Integrity checks previously reported no group leakage. Date folders are represented across all three splits, so this split does not test generalization to dates unseen during training.

## Classes

| ID | Developmental stage |
|---:|---|
| 0 | tip |
| 1 | half-inch_green |
| 2 | tight_cluster |
| 3 | pink |
| 4 | bloom |
| 5 | petal_fall |

## Scope and limitations

This record describes the audited split and class mapping. The repository does not contain the active dataset, generated dataset YAML, split CSV, or a current AriAplBud data loader. Refer to the external files as the authoritative artifacts. The preliminary 28-image human review produced provisional visual flags only; it did not establish confirmed label errors or authorize annotation changes.
