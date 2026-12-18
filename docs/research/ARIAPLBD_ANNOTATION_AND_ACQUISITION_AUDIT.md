# AriAplBud Annotation and Acquisition Audit

**Audit date:** 2026-12-17  
**Scope:** Original AriAplBud paper and supplement, OSF project metadata/files, local raw dataset/labels and EXIF metadata, and the E00 data configuration/split.  
**Restrictions observed:** No dataset, model, experiment output, or figure was changed. No training, inference, or evaluation was run. Local files were inspected in place; no private image or label was uploaded to an external service.

## Executive summary

The original paper provides unusually specific annotation rules and acquisition details. It defines six merged apple-flower developmental-stage classes, specifies Darknet-format bounding boxes, names YOLO-Label as the annotation tool, and says the author and four trained research assistants annotated 3,600 positive images, with all annotations double-checked and reannotated by the author when necessary. It does not report annotator qualifications beyond “trained research assistants,” individual annotation assignments, agreement statistics, a formal adjudication protocol, or treatment of uncertain inter-annotator cases beyond explicit omission rules.

The paper reports a 25 September 2020 date folder for 2,520 negative images. Local images in `/Users/krishanth/uav-datasets/ariaplbud/092520/` match OSF checksums, but the EXIF `DateTimeOriginal` values do not consistently match that folder label: all 2,520 files have date tags, with 2,270 tagged 24 September 2020 and the rest spread across other dates. The original paper calls this the September empty-image collection; it does not explain the timestamp mismatch. Until clarified, `092520` is a source folder/cohort label, not a verified per-image capture date.

All 6,120 local source JPGs contain DJI / ZENMUSE Z30 metadata, 1920 × 1080 dimensions, GPS latitude/longitude, altitude and WGS-84 map datum. The image EXIF includes no GPS timestamp or horizontal accuracy. The image metadata does not independently establish whether coordinates are camera positions versus another onboard GPS position, their measurement accuracy, image-to-ground geometry, or calibration. These geotags are not sufficient evidence for geographic density estimation.

The local source image/label counts and all six class totals exactly match the paper. E00, however, uses a different split than the paper’s supplementary YOLOv8 tutorial: E00 divides positive and negative images across train/validation/test using a group-aware split, while the tutorial puts all negative images in training and splits the positive images 70/20/10. Describe the E00 split as this project’s evaluation design, not as the paper’s tutorial split.

## 1. Sources examined

### Original article

Wenan Yuan, “AriAplBud: An Aerial Multi-Growth Stage Apple Flower Bud Dataset for Agricultural Object Detection Benchmarking,” *Data* 9(2), 36 (2024), DOI [10.3390/data9020036](https://doi.org/10.3390/data9020036).

- Full publisher PDF: [direct PDF](https://mdpi-res.com/d_attachment/data/data-09-00036/article_deploy/data-09-00036-v2.pdf)
- Publisher HTML article: [MDPI article](https://www.mdpi.com/2306-5729/9/2/36)
- Page references below refer to the printed page number in the PDF, not the PDF viewer’s page index.
- The PDF was fetched from the publisher’s direct `mdpi-res.com` host and its text was read locally with macOS PDFKit. The MDPI landing page/PDF URL previously returned 403 via a web fetch client, but direct retrieval succeeded. Article evidence below is from the full PDF, not only its abstract.

### Supplement and dataset source

- The paper’s Supplementary Materials section (PDF p. 12) links the “Google Colab AriAplBud YOLOv8 Python tutorial”: [supplement page](https://www.mdpi.com/article/10.3390/data9020036/s1). The linked ZIP contains `data-2828852-supplementary.ipynb`; its notebook cells were inspected in memory.
- OSF project: [AriAplBud, `wexu7`](https://osf.io/wexu7/); [OSF API node metadata](https://api.osf.io/v2/nodes/wexu7/). The node title is `AriAplBud`, its description links to the paper, and its root contains the nine source folders. The OSF node has no wiki pages and no registrations.
- An OSF file record for `041920/041920_0001.jpg` was compared with the local source file; filename, byte size, and SHA-256 match. The OSF listing was also checked for selected files in the `092520` folder, and selected local JPG hashes match their OSF file records.

### Local and E00 records

- Raw images and Darknet labels: `/Users/krishanth/uav-datasets/ariaplbud/`
- E00 generated dataset YAML: `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml`
- E00 group split: `/Users/krishanth/uav-datasets/group_split_plan.csv`
- Project split documentation: [`split_and_evaluation.md`](../methodology/split_and_evaluation.md) and [`ariaplbud.md`](../dataset/ariaplbud.md)
- E00 config and run metadata: `resolved_config.yaml`, `training/args.yaml`, and `experiment_metadata.json` under the E00 run directory. These identify the generated E00 YAML as the data configuration; they do not supply the original acquisition or annotation protocol.

## 2. Six developmental-stage definitions

Section 2.3, “Image Annotation” (PDF pp. 3–4), first notes the conventional nine stages: silver tip, green tip, half-inch green, tight cluster, first pink, full pink, first bloom, full bloom, and petal fall. The paper merges silver tip + green tip into `tip`, first pink + full pink into `pink`, and first bloom + full bloom into `bloom`. It notes that development is continuous and some stages were difficult to distinguish. These are the paper’s operational annotation rules; they should not be expanded into more precise biological thresholds than the text states.

| Class used in E00 | Definition explicitly stated in the paper | Source |
|---|---|---|
| `tip` | The leaves of the flower bud are **not open at all**. The class combines silver tip and green tip. | §2.3, PDF p. 4 |
| `half-inch_green` | The leaves of the flower bud are **open**, but the florets are **not visible**. | §2.3, PDF p. 4 |
| `tight_cluster` | The florets are **visible** but show **no pink color**. | §2.3, PDF p. 4 |
| `pink` | For a bud, florets show pink; for a flower, petals have **not yet turned mostly white**. The class combines first pink and full pink. | §2.3, PDF pp. 3–4 |
| `bloom` | Flower petals are **mostly white**, or **at least one petal remains attached** to the flower receptacle. The class combines first bloom and full bloom. | §2.3, PDF p. 4 |
| `petal_fall` | For a bud/cluster, no petals are attached to the receptacles of all its flowers; for a flower, no petals are attached to its receptacle. | §2.3, PDF p. 4 |

The paper spells the combined class names with spaces and capitalization (e.g. “Half-inch green”); the E00 YAML uses `half-inch_green`. This is a naming/serialization difference, not evidence of different class semantics. The paper text contains the apparent typo “sliver tip” once when describing the merge; the established stage is silver tip.

## 3. Annotation representation, tool and procedure

### Representation and format

- The paper abstract reports 110,467 **manual bounding-box annotations** for 3,600 positive images (abstract; also §3, PDF pp. 4–5).
- Section 3 (PDF p. 5) specifies one Darknet-format text record per box:
  `<object_class> <x_center> <y_center> <x_width> <y_height>`.
- Class IDs are zero-based 0–5, in the order `tip`, `half-inch green`, `tight cluster`, `pink`, `bloom`, `petal fall`; the four coordinates/dimensions are normalized to image width/height.
- The paper describes rectangles, not segmentation masks or polygon contours. The local raw `.txt` files use the corresponding five-field normalized YOLO/Darknet bounding-box representation. E00’s generated dataset has the same six class IDs/names; the training input path is the generated `data.yaml`.

### Box inclusion and grouping rules (paper §2.3, PDF p. 4)

- At or before tight cluster, include the entire flower bud in the box; at or after pink, exclude the bud leaves.
- At or before tight cluster, one box should contain only one flower bud; at bloom, one box should contain only one flower.
- For pink and petal fall, nearby flowers belonging to the same flower bud may be grouped in one box; otherwise annotate each flower with one box.
- Do not annotate a bud/flower whose complete shape cannot be identified because of blur or dense distribution.
- Do not annotate when uncertain whether a bud is vegetative or a flower bud.
- The paper’s example (image `041920_0041.jpg`, §3, PDF pp. 5–6) says buds facing away were intentionally left unannotated when florets could not be observed well enough to distinguish flower buds from vegetative buds.

The explicit omission rules matter when interpreting recall and apparent missing labels: not every visible bud-like structure is intended to have a ground-truth box.

### Annotators and quality control

Section 2.3 (PDF p. 4) says:

- 450 images were randomly selected from each of the first eight dates because of resource constraints, totaling 3,600 annotated images.
- The author and **four trained research assistants** annotated in Darknet format using **YOLO-Label**, described as an open-source annotation tool.
- The author double-checked all flower-bud annotations and reannotated them when necessary to ensure style consistency, accuracy, and completeness.

The paper does **not** report the assistants’ horticultural/phenology qualifications, training curriculum, independent versus shared assignments, inter-annotator agreement, a formal adjudication workflow, the number/frequency of corrections, or a quantified annotation error rate. It does not explain how annotators resolved uncertainty beyond the omission instructions above. It is not documented that all ambiguous items were adjudicated; some categories of ambiguity are explicitly excluded from the labels.

## 4. Acquisition protocol and location

Section 2.1, “Orchard Location,” and §2.2, “Data Collection” (PDF p. 3) document:

| Item | Paper statement | Evidence status / limitation |
|---|---|---|
| Site | Russell E. Larson Agricultural Research Center of Penn State, at 40.707918° N, 77.954370° W; paper says the orchard no longer exists. | Explicit paper statement. Local GPS tags fall in the same approximate area, but this does not independently prove a named site. |
| Orchard/cultivars | 25 m × 15 m; Jonagold and Daybreak Fuji; 32 trees of each cultivar in two rows; approximate 1.7 m tree spacing and 2.7 m tree height. | Explicit paper statement. |
| UAV airframe | Matrice 600 Pro (DJI, Shenzhen, China). | Explicit paper statement. |
| Camera | Zenmuse Z30 (DJI, Shenzhen, China), RGB; selected for close-up images and optical zoom. | Explicit paper statement; all local images have EXIF make/model `DJI` / `ZENMUSE Z30`. Image EXIF identifies the camera, not the airframe. |
| Flight/collection | Manually controlled flight; hover above trees at 10 m or 15 m above ground level; traverse the orchard at no faster than 0.1 m/s to avoid disturbing canopies and preserve image quality. | Explicit paper statement. The two altitudes are given as alternatives; no per-image altitude assignment or flight log was found. |
| Sessions | Eight sessions in April and May 2020; typically 40–90 minutes; roughly 600–1,100 images per session; camera zoomed 30× at a 90° pitch angle. | Explicit paper statement. |
| Dates of positive-image sessions | 19 Apr, 23 Apr, 28 Apr, 2 May, 7 May, 13 May, 16 May, 21 May 2020. | Table 1 and §3 (PDF pp. 4–5); 450 positive images annotated per date. |
| Negative-image session | Additional session in September to collect empty orchard imagery with no apple flower buds as negative training samples. | Explicit paper statement. Table 1 and §3 call its folder/date `092520`, i.e. 25 September 2020. |
| Image resolution | 1920 × 1080 JPG. | Explicit paper statement in §3 (PDF p. 5); independently observed for all 6,120 local JPGs. |

The paper does not state a UAV flight path/overlap, camera-to-subject distance, per-image zoom/altitude log, time-of-day/weather, calibration procedure, or how image EXIF/GPS values were generated. No orchard imagery or model outputs should be described as ground-calibrated from these facts alone.

## 5. GPS metadata and spatial-analysis suitability

### Observed local metadata

ImageIO was used to read metadata from all 6,120 local source JPGs. Counts below describe the current local copies, not a separate survey of the OSF archive:

- All 6,120 have 1920 × 1080 dimensions, TIFF make/model `DJI` / `ZENMUSE Z30`, EXIF `DateTimeOriginal`, and GPS latitude/longitude.
- All 6,120 contain GPS altitude and a WGS-84 map-datum tag.
- None of the 6,120 exposes GPS date, GPS time, or a horizontal-positioning-error field in the GPS metadata.
- There are 3,111 distinct coordinate pairs when rounded to 7 decimal places; the coordinate extent is about 40.707767–40.708047° N and −77.954518–−77.954228° longitude.
- The GPS altitude metadata ranges from 271.9 to 439.1 m. It is not interchangeable with the paper’s 10 m / 15 m above-ground flight height: the EXIF field is not an AGL measurement, and the paper gives no mapping between an image and a measured flight altitude.

For example, `041920/041920_0001.jpg` reports a GPS position and GPS altitude, but the paper does not describe the meaning, source, accuracy, or synchronization of these embedded GPS fields. It is reasonable to describe them as **GPS fields embedded in the image metadata**. Without flight/controller logs or authoritative camera documentation, this audit does not establish whether each coordinate is the camera’s physical optical-center position, the UAV GNSS antenna position, or another recorded device position.

### Conclusion on geographic use

The files contain geotags, but **the available evidence does not establish sufficient accuracy or calibration for geographic density analysis**. No horizontal accuracy estimate, GPS time, camera-to-GNSS lever-arm calibration, image orientation/pose record, terrain model, ground-control points, orthomosaic, or image-to-ground projection is documented here. In addition, the images are close-up views with varying viewpoints/zoom. Coordinates alone do not locate detected flowers on the ground or convert image-space boxes/counts to area-based orchard density. The manuscript may report that local JPEGs contain GPS metadata; it must not claim calibrated geographic mapping or orchard-level density from these tags.

## 6. Published dataset composition and local comparison

Table 1 (PDF p. 4) reports the number of annotated instances by stage and date. Section 3 (PDF p. 5) reports 3,600 positive images, 2,520 negative images, 6,120 total JPGs at 1920 × 1080, with one TXT file per image; the negative-image TXT files are empty.

| Stage | Paper Table 1 instances | Local raw-label rows | Difference |
|---|---:|---:|---:|
| tip | 505 | 505 | 0 |
| half-inch green | 1,389 | 1,389 | 0 |
| tight cluster | 19,767 | 19,767 | 0 |
| pink | 25,966 | 25,966 | 0 |
| bloom | 43,791 | 43,791 | 0 |
| petal fall | 19,049 | 19,049 | 0 |
| **Total boxes** | **110,467** | **110,467** | **0** |

| Composition item | Paper | Local raw copy | Result |
|---|---:|---:|---|
| Positive/annotated images | 3,600 | 3,600 non-empty label files | Match |
| Negative images | 2,520 | 2,520 empty label files | Match |
| Total images | 6,120 | 6,120 JPGs | Match |
| Per-date positive images | 450 on each of first 8 dates | 450 in each corresponding folder | Match |
| September folder | 2,520 negatives in `092520` | 2,520 images and empty label files in `092520` | Match by folder/count; timestamp caveat in §7 |

Local class counts were computed by counting each non-empty line’s zero-based class ID in the raw `.txt` labels. They match Table 1 exactly. The generated E00 YOLO dataset has a subsequent group-aware split and should not be confused with these original dataset totals.

## 7. `092520` folder name versus image timestamps

The original paper calls the final folder `092520` and describes it as the 25 September 2020 empty-orchard collection (Table 1 and §3, PDF pp. 4–5). The OSF directory has the same folder and 2,520 JPG/TXT pairs. Selected local image hashes match the OSF file records, including `092520_0001.jpg` and `092520_2520.jpg`, so the discrepancy is present in the published files rather than arising only from a local rename.

Across all 2,520 local JPGs in `092520`, EXIF `DateTimeOriginal` values are:

| EXIF date | Images in `092520` |
|---|---:|
| 2020-09-24 | 2,270 |
| 2020-04-19 | 210 |
| 2020-04-25 | 10 |
| 2020-04-28 | 6 |
| 2020-04-23 | 4 |
| 2020-05-02 | 8 |
| 2020-05-07 | 2 |
| 2020-05-13 | 2 |
| 2020-05-16 | 2 |
| 2020-05-21 | 4 |
| 2020-05-25 | 2 |
| **Total** | **2,520** |

Thus, 250 files in the `092520` folder have April/May 2020 EXIF dates, while 2,270 are dated 24 September 2020 rather than 25 September. The paper does not discuss EXIF dates or explain the one-day and mixed-date discrepancy. All 2,520 TXT labels are empty, consistent with the paper’s interpretation of the folder as negative images, but that does not resolve capture dates or whether each image belongs to one acquisition session.

For context, all first eight positive folders have matching folder-token and EXIF calendar dates for their 450 images each. The date mismatch is concentrated in the negative `092520` folder.

**Interpretation:** Do not silently “correct” the folder name or rewrite the dates. Until the dataset author/provider clarifies this, report the folder as `092520` / the paper-designated negative-image cohort, and avoid treating all its files as images captured on 25 September 2020. This also applies to E00 date-wise summaries: folder membership is known, but interpreting that folder as a specific acquisition date needs qualification.

## 8. Paper, OSF, and local/E00 discrepancies

| Topic | Paper / supplement | OSF metadata/files | Local/E00 evidence | Assessment |
|---|---|---|---|---|
| Dataset identity and files | Paper names AriAplBud and gives composition. | Node title `AriAplBud`; nine date-named folders. Selected file hashes and OSF metadata match local copies. | Local raw folder `ariaplbud`; exact image/label totals and class counts match. | Strong evidence local raw data are the published dataset. |
| Class names | Paper uses title-style names with spaces and capitalization. | Files encode class IDs in Darknet labels; OSF node has no separate ontology document. | Generated E00 YAML uses lowercase names and underscore in `half-inch_green`. | Formatting difference only; IDs/order match. |
| Positive/negative distribution | Paper: first eight date folders contain 3,600 positive images; `092520` contains 2,520 negatives. | Same folder structure and counts. | E00 group split distributes both positive and negative images across all splits: train 2,899 positive/1,998 negative; validation 364/247; test 337/275. | E00 intentionally uses a different group-aware evaluation design. |
| Split recipe | Supplementary YOLOv8 tutorial (not a general dataset requirement) randomly splits positives 70/20/10 and puts all negatives in training. | OSF provides source folders, not the E00 split. | E00 uses 4,897/611/612 approximately 80/10/10 group-aware image splits, with negatives represented in validation and test. | Must not claim E00 reproduces the tutorial split. The tutorial is illustrative, and its negative-only-in-training design differs materially from E00. |
| Annotation process | Five annotators including the author; YOLO-Label; author double-checks/reannotates as needed. | No separate OSF annotation guide/wiki or registrations were found; file labels are present. | Local label review is a separate provisional review; it does not reveal the original annotation session history. | Original annotator qualifications/agreement and correction logs remain unavailable. |
| `092520` timing | Paper labels the cohort 25 September 2020, but only says an additional September session for negatives. | Folder/file metadata dates are OSF upload dates, not acquisition dates. | 2,270 EXIF dates are 24 September; 250 have April/May dates. Selected OSF hashes match. | Unresolved discrepancy in source image metadata/folder assignment. |
| GPS and spatial interpretation | Paper gives orchard coordinates and site description, but no per-image GPS accuracy/calibration methodology in the sections reviewed. | OSF metadata identifies dataset/file records, not per-image coordinate accuracy. | GPS fields exist on all local JPGs; no GPS timestamp or horizontal accuracy field. | Geotags do not establish georeferenced detections or area density. |

## 9. Evidence boundaries and unresolved details

### Explicitly documented by the paper

- The six operational class definitions, the stage merges, and box inclusion/grouping/omission rules.
- Darknet bounding-box format and class-ID order.
- YOLO-Label, the author plus four trained research assistants, and author double-check/reannotation when necessary.
- Orchard location/coordinates, cultivars, tree layout, airframe, RGB camera, nominal flight heights/speed, sessions, zoom/pitch, and image resolution.
- 3,600 positive images, 2,520 negative images, and all six class totals.
- The paper’s designation of the `092520` folder as the September negative-image folder.

### Observed in the local files

- Exact agreement with OSF on selected image hashes; exact agreement with paper totals, per-date positive-image counts, and all six class totals.
- All local JPGs are 1920 × 1080 and contain DJI/ZENMUSE Z30, DateTimeOriginal, GPS coordinates, GPS altitude, and WGS-84 metadata.
- No local JPG’s GPS metadata contains GPS date/time or a horizontal-accuracy field.
- The `092520` EXIF date distribution shown above.
- E00’s generated group-aware split distributes positive and negative images across all three splits.

### Not established

- A named orchard identity beyond the paper’s statement that Russell E. Larson Agricultural Research Center orchard no longer exists; present-day land-use equivalence is not established.
- Per-image mapping to Jonagold versus Daybreak Fuji, individual tree, or row.
- Which 10 m/15 m height applies to each image, the actual airframe position at exposure, or the camera optical-center position.
- GPS coordinate error, clock synchronization, orientation/pose, or camera-to-GNSS offset.
- Whether every EXIF date/time is accurate and in a common timezone; the EXIF `DateTimeOriginal` strings have no timezone attached.
- Why `092520` has 250 images whose embedded calendar dates are in April/May and 2,270 that say 24 September; whether these are metadata errors, copied/renamed images, or dates from multiple sessions.
- Annotator identities beyond the paper author, the assistants’ professional qualifications, independent agreement, adjudication records, annotation software version/settings, and correction counts.
- Whether each set of rules was applied identically to all images and whether any source labels have changed since publication.

## 10. Prioritized evidence required before manuscript submission

### Priority 1 — Resolve source-date meaning and report the temporal analysis carefully

Ask the dataset author/provider to explain the `092520` folder against the per-image EXIF dates, including the 250 non-September timestamps, timezone, and intended acquisition-session membership. Preserve source files unchanged. Until clarified, call it the paper-designated negative-image folder/cohort, not a verified single-date capture. Revisit any manuscript figure or analysis that labels `092520` as a temporal observation.

### Priority 2 — Confirm GPS semantics and explicitly limit spatial claims

Obtain camera/UAV metadata documentation or original flight logs identifying which device/location the embedded GPS coordinates represent, their accuracy, clock synchronization, and relation to camera pose at exposure. Determine whether flight logs, calibration, ground control, or image-to-ground transforms exist. Unless such evidence establishes a calibrated projection, keep density results explicitly image-space only and do not infer geographic orchard density.

### Priority 3 — Obtain annotation protocol and quality evidence

Request the annotation instructions/version, YOLO-Label version/settings, annotator roles/training, image assignment process, independent double-annotation status, adjudication/correction records, and any agreement or quality assessment. If unavailable, describe only the paper’s reported author-plus-four-assistant workflow and its stated double-check/reannotation step; disclose that agreement and annotator qualifications were not reported.

### Priority 4 — Make the E00 split distinction explicit

Document that E00 uses a group-aware 80/10/10 approximately split across both positive and negative images, unlike the supplementary tutorial’s 70/20/10 split of positive images with all negatives in training. Keep the one-time independent test role clear and avoid implying the E00 split is the paper tutorial’s prescribed split.

### Priority 5 — Confirm redistribution and figure-image permissions

Retain the OSF/project citation and CC BY 4.0 attribution record, and check whether any image-level third-party/privacy or journal-specific requirements apply to publishing example orchard images and derived predictions. This audit’s source match does not certify every downstream redistribution right beyond the repository’s stated license metadata.

## Audit conclusion

The paper supports a precise description of AriAplBud’s six annotation classes, Darknet bounding boxes, stated annotation workflow, and nominal acquisition protocol. Local source counts and class totals match the publication exactly. The central unresolved data issue is the `092520` cohort: the paper calls it 25 September negatives, while local files carry mixed EXIF dates, predominantly 24 September; selected local files are byte-identical to OSF, so this is not explained by a local-only copy change. Local GPS fields are comprehensive as tags but lack accuracy/timing/pose evidence and do not support geographic density claims. For a case-study manuscript, cite the original source methods exactly, report the E00 split as a distinct project design, qualify the date-folder interpretation, and keep downstream density strictly image-space.
