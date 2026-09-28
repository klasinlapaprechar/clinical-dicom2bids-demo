# Clinical DICOM to BIDS Pipeline

Through testing TotalSegmentator together with a rules-based approach for **type** and **acq**, we came up with a working pipeline. TotalSegmentator reads the image and says which part of the spine the scan covers. The rules read the header and say what the contrast is and which plane it was acquired in. Those two answers are merged into one row per scan, with a new BIDS path.

## How it runs

The input is a BIDS dataset that has already been converted. This stage does not turn DICOM into NIfTI again. It splits images from headers, runs the two branches in parallel, and joins them.

![Image acquisition and segmentation pipeline](assets/pipeline.png)


| Stage            | Input         | Output                           | What it produces                                                |
| ---------------- | ------------- | -------------------------------- | --------------------------------------------------------------- |
| 1 — Split        | BIDS dataset  | NIfTI-only set and JSON-only set | Images go one way, headers go the other                         |
| 2 — Segmentation | NIfTI volumes | `segmentation_results.csv`       | **pred VOI** from TotalSegmentator `vertebrae_mr`               |
| 3 — Rules        | JSON sidecars | `rules_results.csv`              | **pred type** and **pred acq** from TE, TR, TI, and orientation |
| 4 — Master merge | both CSVs     | `master.csv`                     | One row per scan, joined on the scan name, plus a new BIDS path |


Stage 2 and stage 3 run at the same time because VOI comes from the picture and type and acq come from the header, when the header is complete. Stage 4 is the check. Every scan gets one merged record before it is copied into the new BIDS tree.

These were the results of the pipeline as a whole.

## Results

On 264 scans, weighted accuracy was **96.6%** for VOI and **99.6%** for both acquisition and type. VOI is the harder label. Type and acquisition are nearly clean.


| Field       | Accuracy | Precision | Recall | F1     |
| ----------- | -------- | --------- | ------ | ------ |
| VOI         | 0.9659   | 0.9667    | 0.9659 | 0.9658 |
| Acquisition | 0.9962   | 0.9962    | 0.9962 | 0.9962 |
| Type        | 0.9962   | 0.9963    | 0.9962 | 0.9962 |


Metrics are weighted. The merge still writes `master.csv`: one row per scan, with the three predictions and the BIDS filename they imply.

![Confusion matrices for VOI, acquisition, and type](assets/pipeline-confusion.png)

## Interpretation

The pipeline works, and the headline numbers are  high. They are not all from one model. Type and acquisition come from rules on the header. VOI comes from TotalSegmentator. A 99.6% score on type or acquisition means the header fields were present and agreed with the reference on almost every scan. It does not mean we solved the original problem, which is a header that is missing or wrong. On this set the rules missed one axial scan and one t2w scan. That is a good result for clean metadata. It will not hold on the scans whose headers are the thing we cannot trust.

VOI is the part that actually reads the image, and it is the weak spot. Weighted accuracy of 96.6% looks strong because cervical and thoracic dominate the 264 scans. Full-spine had two scans, and both were wrong. The pipeline never predicted full-spine at all. The other misses sit on boundaries: one cervical scan called cervical-thoracic, and a few thoracic scans called lumbar or cervical. That is what a coverage rule does when a scan only partly overlaps a region. Lumbar, with 37 scans, was clean.

Two limits sit under these numbers. The set is imbalanced, so a weighted score flatters the common classes and hides a label we cannot call. And this check is one collection of scans. It does not show whether the same VOI calls hold on a different site or a different field of view. The pipeline is good enough to organize the data we labelled. It is not a general reader of every spine MRI.

## Public demo

```bash
pip install -r requirements.txt
python demo/run_demo.py
```

This writes `demo/output/manifest.csv` with a predicted VOI, acq, type, and target filename for each synthetic scan. It follows the same row-level idea as `master.csv`. It does not call TotalSegmentator, and it does not copy real volumes.

```text
synthetic NIfTI + sidecar JSON
        │
        ├─► rules metadata (type / acq from sidecar fields)
        ├─► anatomical coverage (TotalSegmentator vertebrae → VOI; mocked in this demo)
        └─► BIDS target filename + row-level audit CSV
```

## What is in this repo


| Stage                  | In this repo                                          | In the lab pipeline                                                                 |
| ---------------------- | ----------------------------------------------------- | ----------------------------------------------------------------------------------- |
| Rules for type and acq | a small stub that reads the synthetic sidecar         | header rules; **99.6%** weighted accuracy for type and for acquisition on 264 scans |
| VOI                    | mocked vertebra labels → cervical / thoracic / lumbar | TotalSegmentator `vertebrae_mr` plus coverage thresholds                            |
| Merge                  | `manifest.csv`                                        | `master.csv` and a new BIDS path per scan                                           |


## Intentionally omitted

Clinical runs, real DICOM trees, institution or site names, server paths, and TotalSegmentator caches.