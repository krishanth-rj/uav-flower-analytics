# Structured Literature Review: UAV Apple Flower Analytics

**Review date:** 2026-12-18  
**Scope:** Literature relevant to AriAplBud, apple flower phenology recognition, UAV orchard vision, agricultural object detection, imbalance/uncertainty, flower counting/density, and temporal or spatial generalization.  
**Evidence basis:** Primary DOI/publisher pages, OpenAlex/Crossref metadata, Semantic Scholar metadata, and full text inspected where openly available. This report does not run experiments or modify project artifacts.

## 1. Search scope and evidence rules

### Searches performed

- DOI verification through Crossref and OpenAlex for the seven starting references and AriAplBud.
- Primary article and metadata checks for Yuan (2024), the 2025 AriAplBud GAN study, AppleGrowthVision, the 2023 orchard-UAV systematic review, and the 2026 UAV spatial-variability study.
- OpenAlex title/search queries for “AriAplBud,” apple flower detection, inflorescence recognition, UAV apple flower counting, apple phenology detection, flower counting/density, and growth-stage object detection.
- Crossref/OpenAlex/Semantic Scholar checks for AriAplBud-using papers and related dataset/phenology studies.

The date of search is 2026-12-18. 2026 records are included only as indexed/primary records and are not treated as established mature literature if publication or final text is uncertain.

### Evidence labels

- **Full text inspected:** Main methods, tables, and limitations were read from an openly accessible primary PDF or HTML.
- **Abstract/metadata only:** DOI/title/journal metadata and/or an indexed abstract were verified, but the full text was not accessible.
- **Abstract unavailable:** DOI and bibliographic metadata were verified, but no abstract or full text was available.
- **Project evidence:** Data and E00 values come from the project reports and are not literature citations.

## 2. Apple flower phenology and developmental-stage recognition

### Yuan (2024), AriAplBud dataset

**Full title / authors / year / venue:** Wenan Yuan, “AriAplBud: An Aerial Multi-Growth Stage Apple Flower Bud Dataset for Agricultural Object Detection Benchmarking,” *Data* 9(2), 36, 2024.  
**DOI / stable URL:** https://doi.org/10.3390/data9020036; https://osf.io/wexu7/  
**Evidence level:** Full text inspected.  
**Dataset and image source:** UAV RGB imagery; close-up apple flower buds at a Penn State Russell E. Larson Agricultural Research Center orchard. The paper describes Matrice 600 Pro and Zenmuse Z30 RGB camera acquisition.  
**Composition:** 6,120 JPG images; 3,600 positive, 2,520 negative; 110,467 manual bounding boxes; 1920 × 1080. Eight 450-image date folders contain positive images; `092520` contains negative images.  
**Classes:** Six merged stages: tip, half-inch green, tight cluster, pink, bloom, petal fall. The paper combines silver/green tip, first/full pink, and first/full bloom.  
**Annotation:** Darknet-format normalized bounding-box TXT records. YOLO-Label was used. The author and four trained research assistants created annotations; the author double-checks/reannotates. The paper reports explicit omission and grouping rules.  
**Split/protocol:** The paper describes only an illustrative model tutorial using random 70/20/10 positive-image splits and all negative images in training. This is not the group-aware E00 protocol.  
**Quantitative results:** The paper’s YOLOv8n proof of concept reported per-stage AP50 test values: tip 0.524, half-inch green 0.542, tight cluster 0.886, pink 0.772, bloom 0.863, petal fall 0.600; mAP50 0.698. These values use the paper’s own split/model and are not direct benchmarks for E00.  
**Explicit authors’ limitations:** Late first collection date leads to few tip/half-inch-green instances; bloom and later classes are much more abundant. The paper notes continuous stage transitions and annotation ambiguity. It also notes that only 450 images from each of the first eight dates were annotated due to resource constraints.  
**Relevance:** Provides the exact source dataset, stage ontology, acquisition context, class imbalance, and bounding-box definitions needed for Methods.  
**AriAplBud:** Yes, original dataset paper.

### Chen et al. (2023), improved YOLOv7 phenology recognition

**Full title / authors / year / venue:** Jincheng Chen, Ben-Xue Ma, Chaoying Ji, Jing Zhang, Qing-Chun Feng, Xin Liu, Yu-Jie Li, “Apple inflorescence recognition of phenology stage in complex background based on improved YOLOv7,” *Computers and Electronics in Agriculture* 211, 108048, 2023.  
**DOI / stable URL:** https://doi.org/10.1016/j.compag.2023.108048  
**Evidence level:** DOI and title/author metadata verified. Abstract and open full text were not accessible in this review; the SSRN landing page and PDF were restricted.  
**Dataset and source:** Not established here beyond the title. Do not infer AriAplBud or an independent dataset.  
**Number of images/annotations/classes/model/split/results:** Not reported in this evidence entry because full text was inaccessible. No unsupported estimates are included.  
**Explicit authors’ limitations:** Not established by accessible primary evidence.  
**Relevance:** Potentially relevant to class-boundary recognition and improved YOLO performance in complex orchard backgrounds, but its protocol and dataset must be verified before synthesis.  
**AriAplBud:** Unverified. The title/available metadata do not establish use of AriAplBud.

### AppleGrowthVision (von Hirschhausen et al., 2025)

**Full title / authors / year / venue:** Laura-Sophia von Hirschhausen, Jannes S. Magnusson, Mykyta Kovalenko, Fredrik Boye, Tanay Rawat, Peter Eisert, Anna Hilsmann, Sebastian Pretzsch, Sebastian Bosse, “AppleGrowthVision: A large-scale stereo dataset for phenological analysis, fruit detection, and 3D reconstruction in apple orchards,” CVPR 2025 Agriculture-Vision Workshop, pp. 5443–5450.  
**DOI / stable URL:** https://fraunhoferhhi.github.io/AppleGrowthVision/  
**Evidence level:** Project page and official BibTeX inspected; primary workshop project page includes dataset and abstract.  
**Dataset and image source:** Stereo RGB imagery from two German orchards: Brandenburg and Pillnitz. 9,317 high-resolution stereo images across a growth cycle and 777 densely annotated images containing 21,934 apple labels.  
**Classes:** Six agriculturally validated growth stages, described with BBCH metadata. The stage ontology differs from AriAplBud’s six flower-bud labels and should not be treated as identical.  
**Model/architecture:** Dataset study; project page reports VGG16, ResNet152, DenseNet201, and MobileNetV2 stage-classification experiments above 95% accuracy, and YOLOv8/Faster R-CNN augmentation experiments.  
**Experimental split:** Not established in accessible project summary. A split protocol and independent-split details must be taken from the primary proceedings PDF before quantitative comparison.  
**Quantitative results:** The project summary reports YOLOv8 F1 improvement of 5% when extending MinneApple and Faster R-CNN improvement of 28% when adding AppleGrowthVision to MinneApple and MAD. The authors also report >95% growth-stage classification accuracy. These are augmentation comparisons, not direct AriAplBud object-detection benchmarks.  
**Explicit authors’ limitations:** The project page identifies incomplete secondary-BBCH-stage annotations, semi-automatic-label reliability, difficult 3D reconstruction under dense/occluded/windy scenes, model difficulty under occlusion/lighting/scale, limited edge-device efficiency, limited modalities, and lack of benchmarking against some transformer architectures.  
**Relevance:** Strong contrast for expert-validated phenology metadata and stereo/calibrated orchard monitoring. It reinforces the need to distinguish dataset curation, stage ontology, classification, detection, and 3D reconstruction.  
**AriAplBud:** No; independent dataset.

### Yuan 2022/2025 AriAplBud follow-on literature

The AriAplBud paper itself cites prior AriAplBud experiments on YOLOv4/YOLOv7 and image annotation quality/distortion. These references establish that AriAplBud has a prior experimental context, but the current literature report does not include them as structured evidence entries until their DOIs, authors, full methods, and exact results are verified. This is a remaining search gap.

## 3. UAV-based orchard computer vision

### Shang et al. (2024), UAV RGB tree-level apple flower counting

**Full title / authors / year / venue:** Yuying Shang, Ming-Yang Geng, Hongyuan Fang, Min Cai, Jia-Chen Wang, Huaibo Song, “Using unmanned aerial vehicle acquired RGB images and Density-Cluster-Count model for tree-level apple flower quantification,” *Computers and Electronics in Agriculture* 226, 109389, 2024.  
**DOI / stable URL:** https://doi.org/10.1016/j.compag.2024.109389  
**Evidence level:** DOI/title/author and venue metadata verified. Primary full text and abstract were not openly accessible.  
**Dataset and image source:** UAV-acquired RGB images are established by the title. Site, cultivar, altitude, image count and annotation protocol require full text.  
**Model/architecture:** Density-Cluster-Count model, established by the title; implementation details require full text.  
**Evaluation protocol/results/limitations:** Not established here. Do not infer tree-level accuracy, correlation, or limitations from the title.  
**Relevance:** Directly relevant to counting and tree-level aggregation, but it cannot be used as evidence for image-space density validation until protocol and ground-truth validation are confirmed.  
**AriAplBud:** Unverified and likely not established by available metadata; do not classify as AriAplBud.

### Popescu, Ichim and Stoican (2023), UAV orchard monitoring systematic review

**Full title / authors / year / venue:** Dan Popescu, Loretta Ichim, Florin Stoican, “Orchard monitoring based on unmanned aerial vehicles and image processing by artificial neural networks: a systematic review,” *Frontiers in Plant Science* 14, 2023, DOI 10.3389/fpls.2023.1237695.  
**Evidence level:** Full abstract and open full HTML/PDF inspected through Frontiers.  
**Scope:** Review of 2017–2022 UAV and neural-network orchard-monitoring literature. Topics include UAV trajectories/flights, orchard/trees/crowns, disease/pests, fruit production, and development conditions.  
**Dataset/architecture:** Broad literature review rather than a single benchmark. It summarizes databases, software and neural-network implementations across studies.  
**Limitations:** The review is limited by its 2017–2022 review window and the heterogeneity of trajectory, imaging, datasets and task protocols. It does not establish a specific apple flower benchmark or a direct spatial-density validation standard.  
**Relevance:** Supports the broader UAV orchard-vision framing but not a direct apple phenology detection gap.  
**AriAplBud:** No; systematic review.

### Shukla et al. (2026), UAV spatial variability of apple flowering

**Full title / authors / year / venue:** Y. Shukla, S. Sharma, V. Gupta, S.K. Himanshu, “UAV-based assessment of spatial variability in apple flowering under contrasting climatic conditions using deep learning segmentation,” *Smart Agricultural Technology* 14, 102414, 2026.  
**DOI / stable URL:** https://doi.org/10.1016/j.atech.2026.102414  
**Evidence level:** Indexed abstract/full abstract checked; full publisher text was blocked by access control.  
**Dataset and source:** UAV imagery from three apple orchards at different elevations in Himachal Pradesh, India.  
**Model:** YOLOv8 instance segmentation, with Mask R-CNN comparison.  
**Quantitative results reported in abstract:** Independent test F1 73.6%, mAP50 76.3%; tree-level flower counts from 134 trees showed R² 0.88 against manual counts. Mask R-CNN precision 0.6288, recall 0.8902, F1 0.7370, mean IoU 0.7596.  
**Established limitations from the abstract:** The abstract reports segmentation robustness and dense-canopy false positives but does not provide a complete discussion of annotation uncertainty or generalization. A full-text limitations section was not inspected.  
**Relevance:** Stronger direct evidence for image-based spatial variability and manual-count validation; also demonstrates that flower stage/flower visibility and climate context can be combined. It is not a geographic-density calibration method unless camera/ground mapping is explicitly established.  
**AriAplBud:** No; independent study/dataset.

### Wang et al. (2025), uncertainty-driven phenology-aware flower counting

**Full title / authors / year / venue:** Yu Wang, Xiang Shen, Yunfei Mao, Jingzhong Huang, Chengyu Chen, Xiangfei Zhuge, Wen Chu, Manman Zhang, Xia Hao, Xuchao Guo, “Uncertainty-driven semi-supervised learning for phenology-aware apple flower counting,” *Computers and Electronics in Agriculture* 239, 110919, 2025.  
**DOI / stable URL:** https://doi.org/10.1016/j.compag.2025.110919  
**Evidence level:** DOI/title/author metadata verified. No abstract or full text was accessible.  
**Dataset/source, protocol, results, limitations:** Not established from accessible primary evidence. Do not infer semi-supervised gains, phenology stages, ground truth, or uncertainties from the title.  
**Relevance:** Relevant to semi-supervised learning and uncertainty-aware flower counting, but no manuscript synthesis should depend on it without the primary text.  
**AriAplBud:** Unverified.

## 4. Object detection architectures in agricultural imagery

The literature supports a common pipeline of CNN/YOLO object detection for apple flowers and other agricultural targets. However, model names and mAP values cannot be compared across studies unless they share dataset, stage ontology, positive/negative composition, split, confidence/IoU settings, and ground-truth/annotation protocol.

- **AriAplBud/Yuan:** YOLOv8n proof of concept on the published dataset. Not a comparable direct baseline for E00’s configuration-level YOLO11n work.
- **Chen (2023):** Improved YOLOv7 phenology-stage recognition is relevant but inaccessible in full text for method/result verification.
- **Gan-assisted AriAplBud study (2025):** A directly comparable YOLO11n baseline can be established only after harmonizing splits and hyperparameters. It is not a control for E00 until its exact protocol is compared.
- **2026 high-quality apple flower dataset:** Uses ground-level images and classes `bud`/`flower`, with YOLOv11n, RT-DETR, and DEIMv2 baselines. It is independent and structurally narrower than AriAplBud’s six stages.
- **AppleGrowthVision:** Adds BBCH stage classification and augmentation evidence but is primarily stereo phenology/detection data, not a YOLO11n AriAplBud reproduction.

The defensible E00 contribution is an independently documented model/evaluation on one specific AriAplBud split, not a state-of-the-art ranking.

## 5. Class imbalance, small objects and annotation uncertainty

### Yuan and Peng Li (2025), lightweight GAN-assisted class imbalance

**Full title / authors / year / venue:** Wenan Yuan and Peng Li, “Lightweight GAN-Assisted Class Imbalance Mitigation for Apple Flower Bud Detection,” *Big Data and Cognitive Computing* 9(2), 28, 2025.  
**DOI / stable URL:** https://doi.org/10.3390/bdcc9020028  
**Evidence level:** Full text inspected from the open MDPI PDF.  
**AriAplBud:** Yes, uses AriAplBud. It explicitly states that negative samples did not meaningfully affect prior detection performance and develops its detector using only the 3,600 positive samples.  
**Dataset/split:** Standard random 70/20/10 positive-image split for training/validation/test. Baseline YOLO11n was trained on the positive split. This differs from E00’s group-aware split and negative-image distribution.  
**Architecture:** YOLO11n plus six dedicated FastGAN models for the six stages, trained on target-stage-containing training/validation subsets.  
**Results:** The abstract reports the best tip AP improvement of 30.13%, half-inch-green improvement of 14.02%, and mAP improvement of 2.83% for retrained models. The full text reports baseline YOLO-Test mAP50 0.589 and mAP50-95 0.303. Synthetic-data quantity/quality relationships were not resolved.  
**Explicit limitations in full text:** None of the small FastGAN training datasets converged successfully as measured by training loss/discriminator behavior. Synthetic data quality improved with iterations and training-image count, but remained limited. At high confidence, synthetic positive sample rates for rare stages were low. Pseudo-labeling/threshold choice creates a quality/quantity trade-off. The study observed no established monotonic relationship between synthetic instance quantity and detector performance.  
**Relevance:** Direct evidence that AriAplBud is highly imbalanced and that tip/half-inch-green are difficult. It also shows that pseudo-label quality and synthetic quantity need careful treatment. It cannot validate E00 due to its random 70/20/10 split and exclusion of negative images from YOLO training.

### Dataset annotation uncertainty

Yuan (2024) gives explicit stage rules and omission rules and says author plus four trained assistants used YOLO-Label. The paper does not report inter-annotator agreement or correction counts. AppleGrowthVision’s project page explicitly reports incomplete secondary-stage annotations and imperfect semi-automated labeling. The 2026 ground-level dataset describes dense/partially occluded buds and flowers and performance gaps due to morphology/occlusion. These sources establish that annotation quality and stage ambiguity are recurring concerns, but they do not establish an annotation-error prevalence for AriAplBud.

**Relevance to E00:** E00’s curated 28-image annotation review is provisional and not random. It should not be used to estimate dataset-wide label-error prevalence or to claim a specific annotation-quality improvement.

## 6. Flower counting and spatial density estimation

### Established literature signals

- Shang (2024) directly studies UAV RGB tree-level apple flower quantification, but the primary text was not accessible here.
- The 2026 Shukla et al. abstract reports segmentation of blossoms and manual-count validation for 134 trees, with R² 0.88, in three independent orchards.
- Popescu et al. (2023) reviews UAV/AI orchard monitoring but not a specific validated density method.
- Distance or spatial coordinates cannot be inferred from image detections without camera pose, ground projection or a validated ground correspondence.

### E00-specific evidence

E00’s five-image 8×8 grid sample is a model-prediction demonstration, not measured flower abundance. It uses a confidence threshold of ≥0.25 and has no validated manual-count reference. A separate manual-count template remains incomplete. Therefore, E00 should not be compared numerically to Shang or Shukla as a density-estimation method.

## 7. Temporal monitoring and generalization

### AppleGrowthVision

AppleGrowthVision is the strongest reviewed example of a dataset explicitly built to support phenological growth stages and temporal analysis; however, the project summary establishes expert-validated BBCH metadata and multi-view data rather than linked individual-flower trajectories.

### AriAplBud

AriAplBud provides nine date-folder cohorts and positive/negative composition. The project uses 611 validation images and date-folder predictions for descriptive summaries. The folders occur across train/validation/test splits, so E00 does not test unseen-date generalization. The `092520` folder has a verified source timestamp discrepancy and must not be represented as an exact acquisition-date category until clarified.

### E00 temporal figure

The date-folder prediction summary is a composition of model outputs, not biological stage measurements. It contains no individual-flower identity, repeated-subject sampling, or ground-truth phenology. It should not support growth trajectories or biological transitions.

## 8. Comparison of existing studies

| Study | Data/source | Stages/task | Model | Split/evaluation | Main evidence | AriAplBud? |
|---|---|---|---|---|---|---|
| Yuan 2024 | AriAplBud, 6,120 UAV RGB, 110,467 boxes | Six flower-bud stages | YOLOv8n/X proof of concept | Random 70/20/10 positive tutorial; negatives in training | YOLOv8n AP50 and mAP50; benchmark/dataset | Yes |
| Chen 2023 | Not established from accessible evidence | Apple inflorescence phenology | Improved YOLOv7 | Not established | Title and DOI verified; full text unavailable | Unverified |
| Shang 2024 | UAV RGB; tree-level quantification | Apple flower counts | Density-Cluster-Count | Not established from accessible evidence | Protocol/results unavailable | Unverified |
| AppleGrowthVision 2025 | 9,317 stereo, 777 labeled; two German orchards | Six BBCH stages and fruit/phenology | VGG/ResNet/DenseNet/MobileNet; YOLOv8/Faster R-CNN | Project summary does not provide final benchmark split | Expert-stage dataset; augmentation improvements; >95% stage accuracy | No |
| Wang 2025 | Not established | Phenology-aware apple flower counting | Uncertainty-driven semi-supervised method | Not established | Abstract/full text unavailable | Unverified |
| Yuan & Li 2025 | AriAplBud | Six-stage detection, rare-class augmentation | YOLO11n + FastGAN | Random 70/20/10 positive images; 3600 positives only | 30.13% tip AP and 14.02% half-inch AP improvement; mAP50 +2.83% | Yes |
| Popescu et al. 2023 | 2017–2022 UAV orchard literature | Orchard monitoring review | Neural-network literature | Systematic review | Scope and limitations by protocol | No |
| Shukla et al. 2026 | Three orchards, UAV, India | Spatial flowering variability/segmentation | YOLOv8 instance seg.; Mask R-CNN | Independent test and 134 manual-count trees | F1/mAP; R² 0.88 | No |
| Wang & Wang 2026 | Ground-level commercial orchard, Shaanxi, 3,117 images, 52,181 instances | Bud/flower detection | YOLOv11n, RT-DETR, DEIMv2 | 8:1:1; abstract only | Bud/flower performance gap; no exact metrics supplied here | No |

## 9. Relevance to our E00 experiment

### What E00 can legitimately demonstrate

- YOLO11n performance on the completed AriAplBud group-aware split:
  - test mAP50 0.6360,
  - test mAP50-95 0.3381,
  - validation and test per-class AP50 and error patterns as recorded in `FINAL_RESEARCH_RESULTS.md`.
- The impact of class imbalance and stage similarity in a documented split.
- A reserved-test evaluation of the frozen E00 checkpoint.
- Descriptive confidence-thresholded validation errors and confusion categories.
- Exploratory image-space and date-folder visual summaries with explicit non-biological/non-geographic limitations.

### What E00 cannot demonstrate

- Superiority over another model unless a directly comparable baseline and split exist.
- Repeated-run statistical significance or generalization to unseen dates/orchards.
- Ground-truth geographic density or calibrated spatial variability.
- Linked flower development or individual biological trajectories.
- Annotation prevalence or expert-confirmed label quality at dataset scale.
- Strict reproducibility of the earlier AriAplBud baseline.

### Closest literature comparison

The 2025 Yuan & Li study is the closest directly relevant AriAplBud study, because it also uses AriAplBud and YOLO11n. It is not directly comparable because it uses a random 70/20/10 positive-image split and excludes negatives from YOLO training. AppleGrowthVision is relevant as a multi-stage phenology/dataset contrast, but it uses expert-validated BBCH categories and stereo data. Shukla et al. 2026 is relevant to validated spatial flowering counts, but it is a separate independent UAV segmentation study with ground/manual count calibration.

## 10. Defensible research gap and contribution

The literature establishes strong work in UAV orchard monitoring, apple flower counting, phenology datasets and class-imbalance mitigation. It does not establish that every relevant gap is absent. The available evidence supports only a narrower, defensible gap:

**Potential gap statement:** AriAplBud has a published six-stage benchmark and prior YOLO demonstrations, but a documented, group-aware E00 YOLO11n evaluation that reserves an independent test split and explicitly distinguishes detection performance from downstream image-space/date-folder summaries is a focused case-study contribution.

This is defensible only if the manuscript accurately reports that the 2025 GAN study, the original Yuan study and prior AriAplBud references differ in split/model/protocol. It should not claim that no one has tested AriAplBud or that no group-aware or class-imbalance method exists.

### Legitimate contribution claims

1. A configuration-level YOLO11n case-study reproduction with documented 4,897/611/612 group-aware split and frozen independent test checkpoint.
2. Exact aggregate/per-class validation and test metrics, confusion matrices and qualitative error examples.
3. A transparent failure analysis of rare/small stages and adjacent-stage confusions.
4. A reproducible but explicitly exploratory 8×8 image-space grid and date-folder distribution demonstration.
5. An evidence-led limitation framework for annotation uncertainty, split leakage, repeated-run uncertainty and spatial/temporal interpretation.

## 11. Remaining literature-search gaps

1. **Primary text for Chen (2023), Shang (2024), and Wang (2025):** Obtain DOI PDFs or publisher versions to verify datasets, split, metrics and limitations.
2. **Prior AriAplBud YOLOv4/YOLOv7 studies:** Verify the exact 2022 DOI(s), authors, dataset split, negative-image policy and metrics cited by Yuan (2024).
3. **AriAplBud downstream uses:** Perform a complete citation/reference search to distinguish all studies that directly use AriAplBud from studies that merely cite it.
4. **Apple flower phenology studies:** Verify stage ontologies and determine whether they use BBCH, nine traditional stages, merged six classes or independent binary bud/flower categories.
5. **Small-object detection and imbalance:** Add primary studies on small-object agricultural detection and group-aware leakage, rather than relying only on AriAplBud-specific GAN work.
6. **Spatial density validation:** Identify studies that validate image detections against ground counts or calibrated ground geometry and identify the unit of validation.
7. **Temporal phenology:** Identify studies with repeated individual/tree observations or verified ground phenology and quantify sample independence.
8. **Split methodology:** Build a small evidence table of random, group-aware, date-aware, site-aware and image-aware splits in agricultural vision.

## 12. Five most relevant papers

1. **Yuan (2024), AriAplBud dataset:** Essential for source, stage ontology, annotation and acquisition context.
2. **Yuan & Li (2025), FastGAN class imbalance:** Direct AriAplBud + YOLO11n class-imbalance comparison and a clear methodological contrast.
3. **AppleGrowthVision (von Hirschhausen et al., 2025):** Independent expert-validated multi-stage phenology/stereo dataset that clarifies how phenology and 3D calibration can be framed.
4. **Shukla et al. (2026), UAV spatial variability:** Relevant primary example of UAV segmentation plus manual flower-count validation at tree scale.
5. **Shang et al. (2024), Density-Cluster-Count:** Relevant nearest architectural/spatial comparison, but full primary text must be obtained before use.

## 13. Legitimate contribution, novelty claims to avoid, and needed evidence

### What the research can legitimately contribute

- A bounded case-study result for one completed YOLO11n reproduction on AriAplBud.
- A clear split/evaluation protocol and per-class/confusion/qualitative result record.
- Demonstrations of image-space grid counts and date-folder prediction summaries, explicitly framed as model-derived exploratory analyses.
- A stronger source- and limitation-aware discussion of stage imbalance and annotation ambiguity.

### Novelty claims to avoid

- “First study” to detect/quantify apple flowers or analyze AriAplBud.
- “First” UAV apple phenology study.
- State-of-the-art claims without direct, protocol-matched baselines.
- Generalized geographic orchard-density or spatial-variability claims.
- Individual flower tracking or developmental trajectories.
- Validated biological phenology transitions from date folders.
- Pollination, bloom readiness or management recommendations.
- Statistical significance or repeated-seed reliability from one E00 run.

### Additional evidence required before manuscript submission

- Full primary texts for the 2023 Chen, 2024 Shang and 2025 Wang papers.
- Verified AriAplBud prior YOLOv4/YOLOv7 studies and direct-citation list.
- Independent expert and dataset-level annotation uncertainty evidence.
- Repeated E00-equivalent seeds or uncertainty analysis for publication-quality generalization claims.
- A manual ground-count validation for density analyses.
- Flight-log/ground-control or image-to-ground calibration before spatial mapping.
- A confirmed `092520` date/EXIF interpretation and a date-aware generalization analysis.

## 14. Conclusion

The strongest defensible literature position is a case-study evaluation of YOLO11n on the AriAplBud six-stage dataset, situated alongside prior AriAplBud demonstrations and independent UAV apple-flower/phenology work. The project can contribute reproducible E00 results and clearly bounded exploratory analyses, but it does not yet support broad novelty, statistical, spatial, or longitudinal claims. The most important manuscript-risk issue is not lack of literature; it is the need to distinguish directly comparable AriAplBud studies, independent protocols and downstream analyses that do not share the same evidentiary status.
