# V3 conflict visual review ledger

This ledger records focused visual adjudication of the 13 units left unresolved in the exposed V3 regression run. The review compared disputed spans against the cited page(s) of the original PDF rendered at 180 dpi with Poppler `pdftoppm` 26.11.0. Each record includes the source PDF SHA-256 and SHA-256 of its local rendered page image.

## Interpretation

- `conflict_span_adjudicated` means the listed conflict span or page boundary was read against the source image.
- It does **not** certify the entire article/item transcription, promote the unit to `verified_source`, or promote a matching OCR unit to `machine_agreement`.
- The primary curation/status files were not modified by this review.
- Rendered PNGs were kept in a temporary local review folder and are not included here. Regenerate from the source PDF pages listed in the JSONL if the image evidence must be independently inspected; compare the output hash with `render_evidence`.
- One finding (UU 1/2026, item 10) explicitly shows that the secondary OCR also misread a disputed ayat label. A disagreement queue identifies spans requiring review; it does not identify which OCR is correct.

## Results

All 13 disputed spans/page-boundary points received a visual diagnosis. This closes the diagnostic task for these selected conflicts only. The V3 regression report still has 13 `unresolved` entries in its immutable evaluation ledger; the review is not yet integrated into the versioned curation or a frozen V3 candidate. Do not infer that the full-corpus gate passed.

## Source and evidence integrity

Source paths are repo-relative. The source SHA-256 values must match `audit/automation_v2/scope_manifest.json`. Render hashes describe the locally reviewed PNG files; those temporary files are not versioned in this change.
