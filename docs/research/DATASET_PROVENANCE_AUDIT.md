# Dataset Provenance Audit: AriAplBud

**Audit date:** 2026-12-17  
**Scope:** Read-only review of the current six-class dataset's repository documentation, experiment configurations, external local dataset directory, generated YOLO configuration, split plan, and E00 records. This audit did not modify files or run training, inference, or evaluation.

## Executive summary

The project documentation calls the active dataset **AriAplBud** and describes it as six-class UAV imagery, but the inspected repository and local dataset artifacts do not establish that as the original dataset's official name or identify its original source. No publication, author list, DOI, official dataset URL, current-dataset license, or redistribution permission was found.

The evidence supports project-level facts about the local working copy: 6,120 image/label entries are used in a fixed group-aware split; the generated YOLO configuration maps six class IDs to developmental-stage names; the split plan records source paths, labels, split assignment, and group IDs; and E00 validation images are recorded as 1920 × 1080. The evidence does not establish where or when the imagery was collected, the orchard/site or cultivar, UAV/camera/sensor, flight altitude, image-collection procedure, annotation authors, or operational class-definition protocol.

**Publication consequence:** Treat the original dataset identity, provenance, usage rights, acquisition metadata, and annotation method as unverified. Do not cite, redistribute, or make collection-site claims until checked against the original provider/authoritative source. A separate legacy two-class Roboflow dataset in the archive is not evidence about the current AriAplBud dataset.

## 1. Findings by requested topic

| Topic | Finding | Status |
|---|---|---|
| Current project dataset name | Repository records call the current working dataset “AriAplBud.” This verifies the project's label for its working copy, not the upstream dataset's official/original name. | **Verified as project terminology; original name unknown** |
| Original source | No current-dataset provider, source repository, institutional repository, DOI landing page, or official download URL is identified in the inspected records. The path `/Users/krishanth/uav-datasets/ariaplbud` is a local directory, not provenance evidence. | **Unknown** |
| Publication, authors, DOI, official URL | No citation or bibliographic metadata for the current dataset was found in the repository, current raw dataset directory, generated YOLO data file, or inspected E00 provenance/configuration records. | **Unknown** |
| License / redistribution | No license or redistribution terms for the current dataset were found. Local possession or downloadability does not establish permission to redistribute imagery, labels, or derived exports. | **Unknown; permission must be obtained/verified** |
| Collection location, orchard/site, cultivar | No site, country/region, orchard, farm, tree, or cultivar is identified in current dataset documentation or dataset-level metadata reviewed. | **Unknown** |
| Collection dates | Source directory names are date-like tokens (`041920`, `042320`, `042820`, `050220`, `050720`, `051320`, `051620`, `052120`, `092520`), and the project describes them as date folders. Their calendar interpretation, year, timezone, and relation to capture dates are not documented by an authoritative source. | **Folder tokens verified; actual dates/year unknown** |
| UAV / aircraft | Project documents describe the images as UAV imagery, but no aircraft/platform make, model, or flight configuration was found. | **UAV context verified as project description; hardware unknown** |
| Camera / sensor | No camera make/model, sensor type, lens, focal length, or capture settings were found. Do not infer sensor specifications from image dimensions. | **Unknown** |
| Flight altitude / acquisition protocol | No altitude, flight path, speed, overlap, viewing angle, time-of-day, weather, or repeated-acquisition protocol was found. | **Unknown** |
| Image resolution | The E00 validation-resolution record lists all 611 validation images as 1920 × 1080; an inspected source JPEG is also 1920 × 1080. This establishes the recorded dimensions for the validation split/sample, not necessarily every original source file or upstream export history. | **Verified for project validation record/sample** |
| Annotation source / authors | Current labels are used as YOLO object-detection labels, but no annotator, annotation organization, original label source, or annotation tool is identified. | **Format/use verified; provenance unknown** |
| Six classes | Generated `data.yaml` defines class IDs 0–5 as `tip`, `half-inch_green`, `tight_cluster`, `pink`, `bloom`, and `petal_fall`. | **Verified** |
| Class definitions | The records provide class names and numeric IDs only. They do not provide operational visual criteria, a cited phenological scale, boundary rules, or examples defining each class. | **Names/IDs verified; definitions unknown** |
| Annotation methodology / quality | Project records describe a curated 28-image human/AI-assisted review as provisional; documented verdicts include ambiguous stages and possible missing annotation, with no confirmed original-label changes. This is not a full annotation protocol, independent expert adjudication, or dataset-wide label-quality estimate. | **Limited review record verified; original annotation method unknown** |

### Verified, inferred, and unknown distinctions

- **Verified local/project records:** “AriAplBud” is the repository's working name; the six class IDs/names; the 6,120-row group-aware split plan and split counts; local path references; project descriptions of UAV imagery; and 1920 × 1080 dimensions in the validation-resolution output.
- **Inferred, not established:** the date-like folder strings may encode month/day/year, but their meaning and year cannot be inferred safely from the names alone. “AriAplBud” may be a project-created shorthand; no evidence establishes that it is the source's official title.
- **Unknown:** original dataset title/source/authors/publication/DOI/URL; license and redistribution rights; orchard/site/country/cultivar; capture dates/year; UAV and camera/sensor details; altitude and acquisition protocol; annotation provider, instructions, tools, class definitions, inter-annotator agreement, and formal quality-control protocol.

## 2. Dataset configuration and split evidence

The external generated file `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml` specifies the generated dataset root, `images/train`, `images/val`, `images/test`, and the six class names. It contains no citation, provider, license, site, sensor, or acquisition metadata.

The external split file `/Users/krishanth/uav-datasets/group_split_plan.csv` has columns `split`, `group_id`, `image_path`, `label_path`, and `classes`; its 6,120 rows point to local image and label files. The project docs report seed 42, 4,897 train / 611 validation / 612 test images, and that audited multi-image groups were kept within a split. The CSV's generated `group_id` values and paths document this project's split organization; they do not establish original dataset provenance or define how source groups (e.g., tree, flight, or burst) were formed.

The generated dataset is a project-specific YOLO organization derived from the local raw directory. It is not evidence of an upstream release, license, citation, or permission to redistribute.

## 3. Repository/source inventory reviewed

### Current dataset records

- [`docs/dataset/ariaplbud.md`](../dataset/ariaplbud.md) — identifies the external local path, split counts, group-aware description, class IDs, and provisional review caveat. It states the active dataset, split plan, and generated configuration are external.
- [`README.md`](../../README.md) — calls the current work AriAplBud and describes the active task as six-class detection in UAV imagery; points to the local path and dataset record. It contains no upstream citation or license.
- [`docs/methodology/split_and_evaluation.md`](../methodology/split_and_evaluation.md) — describes split and evaluation policy; provides no original dataset citation, collection metadata, or license.
- [`configs/experiments/phase2/README.md`](../../configs/experiments/phase2/README.md), [`E00_yolo11n_reproduction.yaml`](../../configs/experiments/phase2/configs/E00_yolo11n_reproduction.yaml), and [`evaluation_protocol.yaml`](../../configs/experiments/phase2/configs/evaluation_protocol.yaml) — use environment paths to the generated data YAML/split plan; these are experiment/protocol records, not source metadata.
- External generated `data.yaml` and `group_split_plan.csv` described above.
- E00 `resolved_config.yaml`, `training/args.yaml`, and `experiment_metadata.json` — record the active generated data path and experiment status/configuration. They do not identify a dataset provider, original title, license, or collection protocol.
- E00 `error_analysis_final_v2/metrics/validation_resolutions.csv` — reports 611 validation images at 1920 × 1080.
- [`docs/research/annotation_review_status.md`](annotation_review_status.md) and E00 `error_analysis_final_v2/visual_examples/example_manifest.csv` — describe a curated, provisional review and selected validation examples, not the original annotation workflow.

### Missing current-dataset provenance materials

The repository inventory found no current AriAplBud download script, citation/BibTeX/RIS entry, dataset license/notice, or upstream dataset README. The raw local directory `/Users/krishanth/uav-datasets/ariaplbud` contains date-named folders with image/label files and an annotation-preview image; no dataset-level README, license, citation, source manifest, or acquisition metadata file was found in its inspected contents. The generated YOLO dataset directory contains `data.yaml`, split CSV, and split image/label directories, but no dataset citation or license record.

These are statements about the files and paths inspected on the audit date; they do not prove that no documentation exists with the original provider or elsewhere.

### Important distinction: archived legacy Roboflow dataset

The external `/Users/krishanth/uav-datasets/legacy_flower_segmentation_archive/data/raw/flower_dataset/` contains `README.dataset.txt` and `README.roboflow.txt` describing a **different legacy dataset**: “Flower Detection,” 667 images, two `bud`/`flower` segmentation classes, exported from Roboflow, and labeled CC BY 4.0 in that legacy attribution file. The archive README identifies it as the former two-class segmentation demo and explicitly distinguishes it from current AriAplBud.

That archived license, URL, image count, classes, and export details must **not** be attributed to AriAplBud. The legacy metadata describes only that archived dataset and does not grant rights to the current six-class dataset.

## 4. Exact evidence by requested finding

| Finding | Evidence |
|---|---|
| Working name and external storage | [`README.md`](../../README.md), “Current research dataset”; [`docs/dataset/ariaplbud.md`](../dataset/ariaplbud.md), “Location and preservation” |
| No upstream source/citation in project records | The above current-dataset records; E00 resolved config/metadata; repository search of README/docs/configs/scripts/archive for AriAplBud, source, citation, DOI, author, license, URL; no current-dataset source citation or download record found |
| No current dataset license identified | Repository file inventory for license/licence/notice/citation/bibliography files; current raw dataset and generated dataset directory inventory; no current-dataset license file or terms found |
| Class IDs and names | External `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml`; [`docs/dataset/ariaplbud.md`](../dataset/ariaplbud.md), “Classes” |
| Split paths, counts, and group fields | External `/Users/krishanth/uav-datasets/group_split_plan.csv`; external generated `data.yaml`; [`docs/methodology/split_and_evaluation.md`](../methodology/split_and_evaluation.md), “Split integrity”; [`configs/experiments/phase2/README.md`](../../configs/experiments/phase2/README.md) |
| Date-folder tokens and image resolution | Raw source directory names under `/Users/krishanth/uav-datasets/ariaplbud`; E00 `error_analysis_final_v2/metrics/validation_resolutions.csv`; [`docs/experiments/E00_error_analysis.md`](../experiments/E00_error_analysis.md) |
| UAV description, absent aircraft/camera/acquisition specifics | [`README.md`](../../README.md), “Current research dataset”; [`docs/experiments/FINAL_RESEARCH_RESULTS.md`](../experiments/FINAL_RESEARCH_RESULTS.md), dataset/method descriptions; E00 run metadata and configuration contain model/evaluation settings, not flight/camera protocol |
| Provisional annotation review | [`docs/research/annotation_review_status.md`](annotation_review_status.md); [`docs/dataset/ariaplbud.md`](../dataset/ariaplbud.md); [`docs/experiments/E00_error_analysis.md`](../experiments/E00_error_analysis.md), “Annotation consistency and interpretation” |
| Legacy Roboflow source/license is separate | External legacy archive `data/raw/flower_dataset/README.roboflow.txt`, `README.dataset.txt`, and archive `README.md`; [`archive/legacy_segmentation/ARCHIVE_README.md`](../../archive/legacy_segmentation/ARCHIVE_README.md) |

## 5. What must be verified with the original dataset source

Before journal submission or redistribution, obtain authoritative written evidence for:

1. The dataset's official/original name, provider/maintainer, stable landing-page URL, and version.
2. The original paper or technical report, complete author list, publication venue/year, DOI, and the citation format requested by the provider.
3. The dataset license applying to the exact images and labels used, including redistribution, derivative-work, and publication permissions. Confirm whether image rights differ from annotation rights; request written permission if terms are absent or unclear.
4. The actual geographic collection site(s), orchard/farm, country/region, cultivar(s), and the calendar dates/year associated with the folder tokens.
5. UAV/aircraft make/model, camera/sensor make/model and relevant capture settings, flight altitude, acquisition geometry, and protocol (including image overlap/view direction and any processing/export steps).
6. Who created the six-class annotations, which source labels or ontology were used, operational definitions and boundary rules for every class, annotation software, review/adjudication process, and any inter-annotator agreement or quality-control records.
7. Whether the distributed image files were resized, recompressed, cropped, augmented, or stripped of EXIF/geospatial metadata before the local copy was made.
8. Whether the project may publish example images, full-resolution imagery, labels, derived predictions, and the split manifest, and what attribution or access restrictions apply.

Until verified, manuscript language should say only that the project used a local dataset referred to in project records as AriAplBud, describe documented local split/class facts, and explicitly state that the upstream provenance and license could not be established from available records.

## Audit conclusion

The current records are adequate to describe the **project's local six-class working copy and split**, but not to establish its original dataset source, publication, authorship, license, collection setting, acquisition equipment/protocol, or annotation methodology. These are material provenance and permissions gaps. The original provider or dataset authors—not local folder names, the generated YAML, or the unrelated legacy Roboflow archive—must resolve them.

## 6. Dated follow-up investigation (2026-12-17)

This addendum preserves the original audit above and updates its unresolved-source conclusion based on local browser/download records, exact file matching, and public bibliographic/dataset metadata. No dataset, label, model, or experiment artifact was changed. No local image or label was uploaded to an external service.

### 6.1 Source identification

The six-class E00 data are the published **AriAplBud** dataset, hosted on the [Open Science Framework (OSF), project `wexu7`](https://osf.io/wexu7/overview). The OSF project is titled “AriAplBud” and its description links to the dataset paper. The paper is:

> Yuan, W. “AriAplBud: An Aerial Multi-Growth Stage Apple Flower Bud Dataset for Agricultural Object Detection Benchmarking.” *Data* 9(2), 36 (2024). https://doi.org/10.3390/data9020036.

The [Crossref DOI record](https://api.crossref.org/works/10.3390/data9020036) reports the title, author Wenan Yuan, journal, volume/issue/article number, publication date 2024-02-11, and DOI. The [OSF project record](https://api.osf.io/v2/nodes/wexu7/) identifies the project title and links to the paper. The [paper abstract indexed by Crossref](https://api.crossref.org/works/10.3390/data9020036) describes 3,600 apple-flower-bud images across six growth stages, 110,467 manual bounding-box annotations, and 2,520 additional empty orchard images. The article page/PDF itself returned HTTP 403 during this investigation, so claims below about the article's full methods are limited to its DOI metadata and indexed abstract.

This is not the archived two-class Roboflow segmentation dataset. No evidence found in this investigation attributes AriAplBud to Roboflow.

### 6.2 Evidence connecting this source to the local E00 data

| Evidence | Observation | What it establishes |
|---|---|---|
| Local Chrome history | Read-only inspection of `~/Library/Application Support/Google/Chrome/Default/History` found visits on 2026-12-09 to the MDPI article, OSF project `wexu7`, and OSF file page `https://osf.io/wexu7/files/fwjc9`. The file-page title was `041920_0001.jpg`. | The local browsing record points to the exact dataset project, paper, and a file with the same name as a local source image. |
| Local Chrome download record | The Chrome download database records a completed download from `osf.io` named `wexu7-osfstorage-archive.zip`, 3,163,787,954 bytes, started 2026-12-09 10:00:53 UTC. That archive is no longer present at its recorded `/Users/krishanth/Downloads/` path. | A complete OSF archive download was recorded. The browser record alone does not prove which files were later extracted, so it is considered together with the content checks below. |
| OSF file record and hash | The [OSF API record for `fwjc9`](https://api.osf.io/v2/files/fwjc9/) identifies `041920_0001.jpg`, materialized path `/041920/041920_0001.jpg`, size 469,052 bytes, and SHA-256 `c33b249d4e2296367d73447c83167729beb52738bea2140d1aac55651fe7e2a8`. | Identifies a specific file in the public OSF dataset with a content hash that can be checked locally. |
| Local file hash | `/Users/krishanth/uav-datasets/ariaplbud/041920/041920_0001.jpg` is 469,052 bytes and has the same SHA-256 as the OSF file record. | Direct byte-for-byte evidence that this local source image is the file published in the OSF AriAplBud project. |
| OSF directory structure | The OSF API lists nine top-level folders: `041920`, `042320`, `042820`, `050220`, `050720`, `051320`, `051620`, `052120`, and `092520`. The local raw dataset has those same nine folders. | The local directory structure matches the public source structure. |
| Composition and annotations | Local files comprise 6,120 JPGs and 6,120 label files: 3,600 non-empty label files, 2,520 empty label files, and 110,467 annotation rows. These counts match the paper abstract's 3,600 positive images, 2,520 empty images, and 110,467 manual boxes. | An independent exact count match strongly corroborates that the local tree is the published six-stage dataset, not merely a similarly named dataset. |
| E00 configuration | E00 `resolved_config.yaml`, `training/args.yaml`, and `experiment_metadata.json` point to `/Users/krishanth/uav-datasets/ariaplbud_yolo11n_group_aware_baseline/data.yaml`; its split plan and images are the project-generated copy derived from the local raw tree. | Establishes that E00 used the generated six-class data organization associated with this source. |

Taken together, the OSF source record, exact local file hash, matching nine-folder layout, and exact image/annotation totals establish the origin of the local E00 dataset with high confidence. The local name `ariaplbud` is consistent with the official OSF title; there is no evidence that it is a separate dataset renamed from another source. E00's generated YOLO directory is a local organization of the data, not a different upstream dataset.

### 6.3 License and sharing terms

The OSF node's license relationship resolves to **CC-By Attribution 4.0 International** (`https://creativecommons.org/licenses/by/4.0/legalcode`). The Crossref record for the article's version of record also reports a CC BY 4.0 license. This is materially different from the earlier audit's unknown status and is not based on the legacy Roboflow record.

Use the OSF dataset citation and provide the attribution, license link, and modification notice required by CC BY 4.0 when sharing covered material. The OSF license is project-level metadata; before redistributing particular images or derived materials, check the dataset's accompanying attribution and any third-party, privacy, or other rights that may apply. This audit is not a legal opinion.

### 6.4 Additional acquisition evidence in local image metadata

ImageIO and macOS image metadata inspection found embedded camera and GPS metadata in sampled original JPEGs. For example, `/Users/krishanth/uav-datasets/ariaplbud/041920/041920_0001.jpg` reports:

- Image size and color: 1920 × 1080 pixels, RGB.
- TIFF make/model: `DJI` / `ZENMUSE Z30`; software field `01.00.00.69`.
- EXIF `DateTimeOriginal`: `2020:04:19 16:35:23` (the EXIF value has no timezone field).
- GPS: 40.7079716667° N, 77.9545183333° W, WGS-84.
- GPS altitude field: 436.6 m.

Sampled first images from the other eight folders also report DJI / ZENMUSE Z30, 1920 × 1080 dimensions, and coordinates in the same local area. This supports a camera/sensor identification and the presence of geotags, but it does not identify a named orchard, farm, cultivar, or UAV airframe. The GPS altitude field is not a measured above-ground flight altitude; do not report it as flight altitude.

Date metadata needs reconciliation before using folder names as acquisition dates. For example, `092520_0001.jpg` is indexed with a 2020-09-24 timestamp, while `092520_2520.jpg` is indexed with a 2020-04-19 timestamp despite both being in folder `092520`. The folder token is therefore not sufficient evidence for every image's capture date. These examples do not establish whether the discrepancy is due to metadata, file organization, or another cause.

### 6.5 Searches performed and results

1. **Project files and configuration:** Searched documentation, scripts, YAML/JSON configuration, README files, and dataset-related records for AriAplBud names, source URLs, citations, DOI, downloads, licenses, and publisher clues. This found project paths and the E00 data wiring; no upstream citation or download script was present in the repository.
2. **Git history:** Inspected the available 28 commits, the history of `docs/dataset/ariaplbud.md`, and history searches for `AriAplBud`, `ARIAPLBUD_DATA_YAML`, and `/uav-datasets/ariaplbud`. The baseline commit `abc6f88` adds the dataset documentation and experiment configuration as new files, and the dataset record has no earlier tracked history. No original-source URL or publication appears in the available Git history; it does not retain the download's origin.
3. **Shell and terminal history:** Searched `~/.zsh_history`; no AriAplBud/source matches were present. `~/.bash_history` was absent. A Terminal preferences file exists, but it was not treated as a command transcript; no separate Terminal session transcript was examined.
4. **Browser and download records:** Opened Chrome's History database read-only and searched relevant title/URL/download fields, which revealed the MDPI and OSF visits and completed OSF archive download above. Safari's `History.db` could not be opened because macOS denied access; Safari history is therefore not covered. The downloaded ZIP is not currently at its recorded Downloads path.
5. **Dataset directories and file metadata:** Listed the raw dataset's directory structure and non-image sidecars; no README, citation, license, or acquisition manifest was present there. Inspected sample image names, label files, class IDs, annotation totals, and embedded image metadata. The annotation preview image contains no upstream citation or acquisition metadata.
6. **Public source metadata:** Queried the OSF project, license, file, and contributor APIs; Crossref DOI metadata; and Semantic Scholar's DOI record. These public records agree on the dataset title, paper, author, and source. The MDPI landing page/PDF returned HTTP 403, so the article's complete methods text was not independently reviewed.

### 6.6 Remaining unknowns and evidence boundaries

- **Now established:** official dataset name AriAplBud; OSF project source; paper citation and DOI; Wenan Yuan as author; OSF project-level CC BY 4.0; local-to-OSF identity supported by an exact file hash and matching dataset composition; DJI ZENMUSE Z30 metadata in sampled images; and the presence of GPS metadata.
- **Partially established:** image dates are available in EXIF for sampled files, but the folder/date mismatch means the complete acquisition-date mapping is unresolved. GPS coordinates indicate a repeated approximate capture area, but no authoritative evidence identifies its named site or orchard.
- **Still unknown from records accessed:** named collection location/orchard, cultivar, UAV airframe, flight altitude above ground, full acquisition/flight protocol, annotator identities, annotation tool and adjudication procedure, and operational class boundary definitions. The paper abstract confirms manual bounding boxes but not these details.
- **Not inspected:** Safari browser history due OS access restrictions; the now-absent ZIP archive; and the full MDPI article text because the publisher returned HTTP 403. No inference was made from the unrelated legacy Roboflow archive.

### Follow-up conclusion

The original source is no longer unknown: E00 used a local, group-split YOLO organization of the publicly hosted **AriAplBud** dataset from OSF project `wexu7`, described in Yuan (2024), DOI `10.3390/data9020036`. Cite that paper and dataset repository and observe the OSF CC BY 4.0 attribution terms. Retain the acquisition caveats above: the local images expose a camera model and geotags, but those facts do not establish an orchard/cultivar, flight altitude, or UAV airframe, and the `092520` folder's timestamps need reconciliation before being treated as verified collection dates.
