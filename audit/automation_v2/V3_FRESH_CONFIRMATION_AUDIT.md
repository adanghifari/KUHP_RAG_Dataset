# V3 fresh confirmation checkpoint

Date: 2026-12-14 (Asia/Jakarta)

## Execution

- Selected 24 units across 30 source pages (12 2023 articles, 6 2026 amendment items, 6 explanations) with the frozen seed in `holdout_v3_selection.json`.
- Ran PyMuPDF and Tesseract `ind` at 200 dpi / PSM 6 on all 30 pages; OCR process failures: 0.
- Diagnostic output: `holdout_v3_metrics.json` and `holdout_v3_comparisons.jsonl`.
- Baseline and V3 candidate both classify 6 machine agreements, 5 ordinary conflicts, 12 critical conflicts, and 1 unresolved boundary. Review queue: 18/24 for each; reduction 0%, below the frozen 25% threshold.
- For the 23 scored units, diagnostic reports no false agreement and no missed known spans. One explanation unit (`UU-1-2026:penjelasan:pasal-VII:item-10:pasal-82:ayat-1`, PDF p.59) is not scorable because both methods fail to find a printed page marker. The `false_agreements=[]` result does not include that unit.
- Candidate and baseline classes are identical across all 24 units. The V3 boundary changes therefore have not shown a measurable confirmation benefit on this sample.

## Protocol limitation discovered after execution

The V3 gold JSONL was assembled from the selected unit `candidate_text` values, then normalized/corrected while the corresponding rendered source pages were viewed. It was **not independently transcribed character-by-character from the page images**. The pages were visually reviewed, and several obvious text-layer artifacts were corrected, but this process reuses the primary PyMuPDF-derived text as the transcription starting point. Consequently, these metrics are diagnostic only: they cannot establish an independent false-agreement rate and must not be used to promote corpus records to `machine_agreement`.

The gold hash and timestamps are preserved as an audit trail. Do not overwrite or relabel these artifacts as a valid independent visual gold set. Any subsequent confirmation needs a new, page-disjoint sample and a gold transcription created from the source images before opening its OCR/comparison output.

## Gate and next work

- Fresh confirmation: **NOT PASSED** (0% queue reduction; one unscorable boundary).
- Agreement audit of at least 30 independent exact-match units: **NOT COMPLETE**.
- Full-corpus promotion: **NOT AUTHORIZED BY EVIDENCE**; no curated text statuses were changed.
- Next: improve V3 using development-only evidence; fix the page-marker boundary issue; freeze the revised implementation; select a new holdout; transcribe gold independently from source images before OCR; run the confirmation and 30-agreement audit. Only after all gates pass should full-corpus comparisons and discrepancy resolution proceed.

## Preflight implementation note

The initial V3 runner had two pre-OCR plumbing defects (string paths passed to a `Path`-only hash helper, then a missing `Path` import). A third defect (missing `pdftoppm` settings key) stopped a subsequent attempt during rendering. Each attempt produced no comparison metrics; the final run succeeded after those fixes. `candidate_freeze_v3_failed_preflight*.json` and `candidate_freeze_v3_failed_render_preflight.json` retain superseded hashes. The final freeze records that the runner was corrected after gold construction and before the successful OCR run; candidate comparison logic itself was unchanged.
