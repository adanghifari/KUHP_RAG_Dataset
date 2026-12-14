# Source-review holds

Hold records prevent an unresolved source/locator or coverage conflict from being mistaken for a successful review. There are twelve held target IDs across ten locator/coverage issues. The machine-readable ledger is `source_review_holds.jsonl`; the full-corpus validator checks that each held unit stays `needs_review`, has valid source-image hashes, remains in the current queue, and has no source-review promotion.

## Open hold: Pasal 110 explanation locator

- Unit ID: `UU-1-2023:penjelasan:pasal-110:ayat-5`
- PDF page: 267
- Extracted heading: `Ayat (s)`; frozen unit locator: Ayat (5)
- Rendered source heading: Ayat (3), followed by `Cukup jelas.`
- Decision: keep the frozen target `needs_review`; do not claim the visible text belongs to Ayat (5).
- Evidence image: `source_review_images/UU-1-2023-p267-200dpi.png`, SHA-256 recorded in the hold ledger.

## Open hold: Pasal 411 explanation boundary and missing Ayat (4) target

- Frozen unit ID: `UU-1-2023:penjelasan:pasal-411:ayat-3`
- Frozen PDF scope: pp.310–311
- Rendered source: p.310 shows Ayat (3) followed by “Cukup jelas.” and a continuation cue for Ayat (4); p.311 starts with Ayat (4), followed by a second “Cukup jelas.”
- Curated unit problem: the current Ayat (3) text combines both source entries. The frozen scope has no separate Ayat (4) explanation unit.
- Decision: keep the combined target `needs_review`; do not omit the second explanation or claim both labels are one unit.
- Evidence images: `source_review_images/UU-1-2023-p310-200dpi.png` and `source_review_images/UU-1-2023-p311-200dpi.png`; hashes are recorded in the hold ledger.

### Resolution required

Correct the explanation-heading parser and regenerate affected mappings in a versioned recuration step. Preserve every frozen scope ID through explicit, reviewable alias/supersession records, reconcile one-to-one target coverage, and then source-review the corrected locators. Do not silently relabel, split, or remove targets from the 1,758-unit scope.

## Open hold: duplicate Pasal 103 Ayat (5) targets in UU 1/2026

- Frozen unit IDs: `UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5` and `UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5:fragment-2`.
- PDF page: 62.
- Rendered source: distinct Ayat (3) and Ayat (5) labels, each followed by `Cukup jelas.`; the first frozen Ayat (5) span follows Ayat (3), while the fragment ID follows actual Ayat (5).
- Decision: keep both frozen IDs `needs_review`; the frozen scope lacks a separate Ayat (3) target and duplicates the Ayat (5) context. Do not duplicate the Ayat (5) content into RAG.
- Evidence: `source_review_images/UU-1-2026-p062-200dpi.png`; image hash is recorded in both hold entries.

## Open hold: Pasal 466 Ayat (5) p.68 points to the wrong source label

- Frozen unit ID: `UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5`.
- PDF page: 68.
- Extracted locator: Ayat (5); rendered p.68 shows Ayat (1), Ayat (2), Ayat (3), with `Cukup jelas.` under Ayat (3), followed by the continuation cue `Ayat (4) ...`.
- Decision: keep the p.68 target `needs_review`; do not assign its body text to Ayat (5). The distinct p.69 Ayat (4) and Ayat (5) records are handled in the p.69–71 source-review batch.
- Evidence: `source_review_images/zoom-p068-400dpi-068.png`, SHA-256 `9ce938c36c916e384720b350fc00242abe32b86c5a5f95c0e157bfe7351e4886`.

### Current hold inventory

Twelve frozen target IDs remain `needs_review`: one Pasal 110 target, one Pasal 411 target, two Pasal 103 targets, one Pasal 466 target, one Pasal 73 target, two Pasal 85 targets, one Pasal 92 target, and one Pasal 257 target. These represent ten locator/coverage issues. No hold has had its status changed.

## Open hold: Pasal 73 Ayat (5) target points to Ayat (3)

- Frozen unit ID: `UU-1-2023:penjelasan:pasal-73:ayat-5`.
- PDF page: 257.
- The frozen p.257 line 22 heading and line 23 text are under Pasal 73 Ayat (3) in the rendered page. A separate later Pasal 73 Ayat (5) entry is present and has a `fragment-2` frozen ID reviewed in the p.256–263 batch.
- Decision: keep the non-fragment ID `needs_review`; it does not identify the actual Pasal 73 Ayat (5) span. Reconcile it to the missing Ayat (3) target and the later Ayat (5) record through versioned recuration.
- Evidence: `source_review_images/UU-1-2023-p257-200dpi.png`; hash is recorded in the hold ledger.

## Open holds: Pasal 85 Ayat (5) mislabel and Ayat (6) page-marker span

- Frozen unit IDs: `UU-1-2023:penjelasan:pasal-85:ayat-5` and `UU-1-2023:penjelasan:pasal-85:ayat-6`.
- PDF pages: 261 and 262, respectively.
- The p.261 Ayat (5) target contains the substantive text printed under Ayat (3). The actual Ayat (5) `Cukup jelas.` is separately represented by the fragment-2 ID reviewed in the p.256–263 batch. The p.262 Ayat (6) target span points to OCR page-header/footer text; the rendered p.262 begins with Ayat (7) and `Cukup jelas.`.
- Decision: keep both frozen IDs `needs_review`; do not index the mislabelled Ayat (3) text as Ayat (5) or the page marker as an Ayat (6) explanation. Recurate with explicit alias/supersession and page-span corrections.
- Evidence: `source_review_images/UU-1-2023-p261-200dpi.png` and `source_review_images/UU-1-2023-p262-200dpi.png`; hashes are recorded in the hold ledger.

## Open hold: Pasal 92 Ayat (5) target points to Ayat (3)

- Frozen unit ID: `UU-1-2023:penjelasan:pasal-92:ayat-5`.
- PDF page: 263.
- The frozen p.263 text span is printed beneath Ayat (3) in the source image; the page shows Ayat (1), Ayat (2), Ayat (3), then a continuation cue for Pasal 93.
- Decision: keep `needs_review` until recuration maps the text to the actual Ayat (3) target and reconciles the frozen Ayat (5) ID.
- Evidence: `source_review_images/UU-1-2023-p263-200dpi.png`; hash is recorded in the hold ledger.

## Open hold: Pasal 257 Ayat (5) points to Ayat (2) on p.289

- Frozen unit ID: `UU-1-2023:penjelasan:pasal-257:ayat-5`.
- Frozen PDF scope: p.289.
- The cited p.289 heading/body lines visually show Ayat (2) followed by `Cukup jelas.`, then Ayat (3), Ayat (4), and Pasal 258. The frozen context says Pasal 257 Ayat (5).
- Decision: keep the target `needs_review`; do not assign the p.289 Ayat (2) text to Ayat (5). Resolve the adjacent-page context and frozen-target relation through versioned recuration.
- Evidence: `source_review_images/UU-1-2023-p289-200dpi.png`; hash is recorded in the hold ledger.


## Open hold: Pasal 474 Ayat (5) points to Ayat (3) on p.323

- Frozen unit ID: `UU-1-2023:penjelasan:pasal-474:ayat-5`.
- Frozen PDF scope: p.323; p.322 is retained as adjacent context evidence.
- Rendered p.322 identifies Pasal 473 and ends with a continuation cue for Ayat (5). Page 323 continues Pasal 473 through Ayat (11), then begins Pasal 474. Under Pasal 474, p.323 shows Ayat (1), Ayat (2), Ayat (3), then the Pasal 475 cue.
- The frozen Pasal 474 Ayat (5) locator points to OCR heading `Ayat (s)` and `Cukup jelas.`; the rendered heading at that location is Ayat (3). The target stays `needs_review`.
- Decision: do not relabel or promote the frozen target. Version the recuration, preserve its old ID with explicit alias/supersession evidence, and reconcile the actual Pasal 474 Ayat (3) target and normative counterpart.
- Evidence: `source_review_images/UU-1-2023-p323-200dpi.png`; adjacent context `source_review_images/UU-1-2023-p322-200dpi.png`. Both SHA-256 values are stored in `source_review_holds.jsonl`; context image hashes are also checked by the full-corpus validator.
