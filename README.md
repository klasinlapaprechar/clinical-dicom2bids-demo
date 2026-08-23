# Clinical DICOM→BIDS Pipeline Demo

**Step 3** of a three-part portfolio: the **production merge pipeline** that turns an already-converted BIDS corpus into per-scan predictions and target paths. Upstream research: [spine-mri-ml-benchmark](https://github.com/klasinlapaprechar/spine-mri-ml-benchmark) (supervised classifiers) · [totalsegmentator-probe-study](https://github.com/klasinlapaprechar/totalsegmentator-probe-study) (frozen-encoder alternative).

> Synthetic fixtures only. No clinical DICOM/NIfTI, no PHI, no secure run artifacts.

## Pipeline overview

The final system does **not** re-run DICOM conversion in this stage. Input is a **BIDS dataset (already converted)**. The pipeline splits modalities, runs **parallel** anatomy and metadata branches, then merges into one auditable master table with a new BIDS path per scan.

**Production pipeline** (BIDS in → split → parallel segmentation + rules → master merge):

![Image acquisition and segmentation pipeline](assets/pipeline.png)

| Stage | Input | Output | What it produces |
|-------|--------|--------|------------------|
| 1 — Split | BIDS dataset | NIfTI-only set · JSON-only set | Decouple image segmentation from sidecar rule passes |
| 2 — Segmentation | NIfTI volumes | `segmentation_results.csv` | **pred VOI** — vertebra coverage via TotalSegmentator `vertebrae_mr` → cervical / thoracic / lumbar (and joint labels where applicable) |
| 3 — Rules | JSON sidecars | `rules_results.csv` | **pred type / pred acq** — deterministic fields (TE·TR·TI + orientation); ~99.3% joint accuracy on 138-scan eval in production |
| 4 — Master merge | both CSVs | `master.csv` | Join on scan stem → one row per scan with predictions + **new BIDS path** |

Stage 2 and 3 run in parallel because VOI comes from **images** while type/acq come from **metadata** (when sidecars are complete). Stage 4 is the audit surface: every scan gets a single merged record before rename/copy into the target BIDS tree.

**Optional learned adapter (production):** when rules are insufficient, type/acq can be overridden or augmented by weights from [spine-mri-ml-benchmark](https://github.com/klasinlapaprechar/spine-mri-ml-benchmark) + [Hugging Face](https://huggingface.co/klasinlapaprechar/spine-mri-vision-model-training). TotalSegmentator probing ([totalsegmentator-probe-study](https://github.com/klasinlapaprechar/totalsegmentator-probe-study)) informed that decision but is not the deployed classifier.

**Public demo** (synthetic stub — manifest only, no real DICOM or TotalSegmentator):

```text
synthetic NIfTI + sidecar JSON
        │
        ├─► rules metadata (type / acq from sidecar fields)
        ├─► anatomical coverage (TotalSegmentator vertebrae → VOI; mocked in public demo)
        ├─► optional hook: learned type/acq classifier weights (sibling benchmark repo / HF)
        └─► BIDS target filename + row-level audit CSV
```

Supporting tooling (described; synthetic stubs here): dataset QA, diversity checks, subject-safe split construction, synthetic-data generators for CI without PHI.

## Public demo

```bash
pip install -r requirements.txt
python demo/run_demo.py
```

Emits `demo/output/manifest.csv` with predicted VOI/acq/type and target filename for synthetic inputs — same **row-level audit idea** as production `master.csv`, without copying real volumes or calling TotalSegmentator.

## Honest scope

| Stage | Public demo | Production |
|-------|-------------|------------|
| Metadata rules | deterministic stub matching sidecar fields | same idea; aggregate joint type+acq accuracy **99.3%** on 138-scan eval |
| Anatomy / VOI | mocked vertebra presence → cervical/thoracic/lumbar(/joint) | TotalSegmentator `vertebrae_mr` + coverage thresholds |
| Learned contrast/orientation | interface stub | [spine-mri-ml-benchmark](https://github.com/klasinlapaprechar/spine-mri-ml-benchmark) + [HF weights](https://huggingface.co/klasinlapaprechar/spine-mri-vision-model-training) |
| QA / splits / synthetic | examples only | full lab tooling (private) |

## Portfolio flow

```text
[1] spine-mri-ml-benchmark     problem + constraints → supervised bake-off
[2] totalsegmentator-probe-study   alternative: frozen-encoder probes
[3] clinical-dicom2bids-demo (this repo)   final merge → master.csv + BIDS paths
```

## Intentionally omitted

Secure one-subject clinical runs, real DICOM trees, institution/site identifiers, server paths, production TotalSegmentator caches.
