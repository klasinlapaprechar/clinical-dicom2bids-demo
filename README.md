# Clinical DICOM→BIDS Pipeline Demo

End-to-end organization of heterogeneous spine MRI into BIDS-like layouts when a fully supervised sequence classifier is not yet deployable across all contrasts.

> Synthetic fixtures only. No clinical DICOM/NIfTI, no PHI, no secure run artifacts.

## Motivation

Label scarcity blocks a universal CNN across T1/FLAIR/etc. Operational need remains: determine acquisition characteristics, refine FOV/VOI from anatomy, and emit deterministic BIDS names + audit manifests so datasets can grow under subject-safe discipline.

## Pipeline stages

**Production pipeline** (BIDS in → split → parallel segmentation + rules → master merge):

![Image acquisition and segmentation pipeline](assets/pipeline.png)

| Stage | Input | Output |
|-------|--------|--------|
| 1 — Split | BIDS dataset | NIfTI-only set · JSON-only set |
| 2 — Segmentation | NIfTI | `segmentation_results.csv` (pred VOI via TotalSegmentator) |
| 3 — Rules | JSON sidecars | `rules_results.csv` (pred type / acq from TE·TR·TI + orientation) |
| 4 — Master merge | both CSVs | `master.csv` + new BIDS path per scan |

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

Emits `demo/output/manifest.csv` with predicted VOI/acq/type and target filename for synthetic inputs.

## Honest scope

| Stage | Public demo | Production |
|-------|-------------|------------|
| Metadata rules | deterministic stub matching sidecar fields | same idea; aggregate joint type+acq accuracy **99.3%** on 138-scan eval |
| Anatomy / VOI | mocked vertebra presence → cervical/thoracic/lumbar(/joint) | TotalSegmentator `vertebrae_mr` + coverage thresholds |
| Learned contrast/orientation | interface stub | link [spine-mri-ml-benchmark](https://github.com/klasinlapaprechar/spine-mri-ml-benchmark) + HF weights |
| QA / splits / synthetic | examples only | full lab tooling (private) |

## Related

- Supervised bake-off: https://github.com/klasinlapaprechar/spine-mri-ml-benchmark
- Frozen-encoder probes: https://github.com/klasinlapaprechar/totalsegmentator-probe-study

## Intentionally omitted

Secure one-subject clinical runs, real DICOM trees, institution/site identifiers, server paths, production TotalSegmentator caches.
