# CSV comparison diagnostic v1

Date: 2026-12-14<br>
Decision: **diagnostic only; no review status changed**.

## Input inventory

| File | Rows | SHA-256 | Note |
| --- | ---: | --- | --- |
| `UU_1_2023_per_pasal.csv` | 624 | `dc2bbd705eaf9ad979a850b02e052ec544c7c167e539d7fa8ec1446b418cece4` | 624 Pasal 1-624 |
| `UU_1_2026_per_pasal.csv` | 63 | `54210b380581b5460920f54ff8211a2abde5507392d56ce267d7ba40af54b047` | 55 Pasal VII Angka 1-55 plus 8 other provisions |
| `UU_2023_2026_per_pasal_gabungan.csv` | 687 | `67dbcd5ae857baca9fc0a5d2c70e9d5a0abcda0fdc868fd2141efbc4e38d78b9` | Exact ordered concatenation of the two files above: **true**; not an independent third verifier |

CSV provenance (extraction software/version and whether the source was the PDF image or its embedded OCR text) was not provided.

## Coverage and comparison results

The active queue had **1346 `needs_review`** units before this diagnostic. The two distinct CSVs map to **613** currently pending scoped units: 558 Pasal from UU 1/2023 and 55 Pasal VII amendment items from UU 1/2026. The remaining **733** pending units are not covered, mainly explanations.

| Comparison | Pending units | Exact after conservative normalization | Non-exact |
| --- | ---: | ---: | ---: |
| UU 1/2023: CSV `isi_pasal` vs active Pasal text | 558 | 288 | 270 |
| UU 1/2026: `ketentuan_perubahan` + `isi_pasal` vs candidate text | 55 | 6 | 49 |
| UU 1/2026: same plus `pasal_yang_diubah` as heading aid | 55 | 16 | 39 |

Normalization was limited to Unicode NFKC and collapsing whitespace. Case, digits, punctuation, legal negations, and OCR-confusable characters were preserved. The two UU 1/2026 equality counts differ because the CSV splits fields while the candidate text contains printed headings and page spillover; neither count is an acceptance result.

Of the 288 exact UU 1/2023 matches still in `needs_review`, **73** contain the literal `(21` in both the CSV and active candidate. The visually inspected PDF page shows that this signature can correspond to printed `(2)`. Therefore exact CSV agreement can preserve a bad OCR-layer reading.

### Source-page spot checks

The inspected pages contain full-page scanned images plus machine-readable text. These two examples directly show that the extracted text can differ from what is printed:

- UU-1-2023 PDF p.2: image `(2) Dalam`; extracted text `(21 Dalarn`. Image evidence: `evidence/UU-1-2023-p002-002.png` (SHA-256 `af56ca7dfe3418c1bb3b8838eae60569f6a536a7fcc0769a1dcfdeee930ad8ff`).
- UU-1-2026 PDF p.2: image `(1) Dalam`; extracted text `(l) Dalam`. Image evidence: `evidence/UU-1-2026-p002-002.png` (SHA-256 `80e9eae89efeda3ec0d88e31b387bfa2ed76561a871a82472c33096e6096c1cd`).

These are illustrative spot checks only; they do not establish the error rate across all pages.

## Status decision

The official queue remains **1,346 `needs_review`**; **0 units** were promoted by this diagnostic. The CSVs help locate matches and differences, but they do not establish the correct printed text without verified independent provenance. The combined CSV is a duplicate aggregate, and the separate CSVs repeat OCR-like signatures seen in the embedded PDF text layer. Do not count a CSV match as `machine_agreement` or `verified_source` under the current protocol.

The 8 UU 1/2026 rows outside Pasal VII Angka 1-55 are listed in `summary.json`; they were not mapped into the frozen active scope. Detailed per-unit comparisons and hashes are in `unit_comparisons.jsonl`. Input copies are preserved under `inputs/`.

## Next valid use

Use the per-unit comparison to prioritize differences. To reduce the official review queue, verify units against the rendered PDF image (or establish and validate a genuinely independent extraction path with a new preregistered holdout); register accepted source checks through the existing source-review workflow. This diagnostic did not alter the active corpus, ledger, or acceptance gate.
