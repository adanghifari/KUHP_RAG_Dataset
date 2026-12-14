from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

COLUMNS = ["uu_sumber", "pasal", "pasal_yang_diubah", "uu_yang_diubah", "ketentuan_perubahan", "isi_pasal", "halaman_pdf"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"Unexpected columns in {path}: {reader.fieldnames}")
        return list(reader)


def normalize_safe(text: str | None) -> str:
    # Conservative comparison only: Unicode compatibility normalization and whitespace collapse.
    # Preserve spelling, case, punctuation, digits, negation, and legal labels.
    return " ".join(unicodedata.normalize("NFKC", text or "").split())


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Read-only diagnostic comparison of supplied per-article CSVs to the active KUHP candidate corpus.")
    ap.add_argument("--root", type=Path, default=Path("."))
    args = ap.parse_args()
    root = args.root.resolve()
    audit_dir = root / "audit/full_corpus_v1/csv_comparison_diagnostic_v1"
    inputs = audit_dir / "inputs"
    out_dir = audit_dir
    f23 = inputs / "UU_1_2023_per_pasal.csv"
    f26 = inputs / "UU_1_2026_per_pasal.csv"
    fmerged = inputs / "UU_2023_2026_per_pasal_gabungan.csv"
    rows23, rows26, merged = read_csv(f23), read_csv(f26), read_csv(fmerged)
    queue = {r["unit_id"]: r for r in read_jsonl(root / "audit/full_corpus_v1/review_queue.jsonl")}
    articles = {r["unit_id"]: r for r in read_jsonl(root / "data/curated/normative_units.jsonl") if r.get("unit_type") == "pasal" and r.get("law_id") == "UU-1-2023"}
    items = {r["item_number"]: r for r in read_jsonl(root / "data/candidates/uu_2026_kuhp_amendment_items.jsonl")}
    manifest = json.loads((root / "audit/full_corpus_v1/review_queue_manifest.json").read_text(encoding="utf-8"))
    current_counts = manifest["status_counts"]

    merged_is_exact_concat = merged == rows23 + rows26
    if len(rows23) != 624 or len(rows26) != 63 or len(merged) != len(rows23) + len(rows26):
        raise ValueError("CSV row-count preflight failed")

    results: list[dict] = []
    counts23 = Counter()
    exact23_by_class = Counter()
    marker_exact_pending = 0
    seen23 = set()
    for i, row in enumerate(rows23, start=2):
        m = re.fullmatch(r"Pasal\s+(\d+)", row["pasal"].strip(), flags=re.I)
        if not m:
            raise ValueError(f"Unexpected 2023 article label at CSV row {i}: {row['pasal']}")
        article_no = int(m.group(1))
        uid = f"UU-1-2023:pasal-{article_no}"
        if uid in seen23:
            raise ValueError(f"Duplicate 2023 unit key: {uid}")
        seen23.add(uid)
        target = articles.get(uid)
        if target is None:
            raise ValueError(f"No active article target for {uid}")
        candidate = target.get("text", "")
        left, right = normalize_safe(row["isi_pasal"]), normalize_safe(candidate)
        exact = left == right
        q = queue.get(uid)
        status = target.get("review_status", "unknown")
        cls = q.get("candidate_class", "already_terminal_or_unqueued") if q else "already_terminal_or_unqueued"
        counts23[status] += 1
        if exact and status == "needs_review":
            exact23_by_class[cls] += 1
            if "(21" in row["isi_pasal"]:
                marker_exact_pending += 1
        results.append({
            "source_file": f23.name, "csv_row": i, "source_label": row["uu_sumber"],
            "csv_unit_label": row["pasal"], "unit_id": uid, "scope_match": True,
            "current_review_status": status, "candidate_class": cls,
            "csv_printed_pages": row["halaman_pdf"], "candidate_pdf_pages": target.get("pdf_pages", []),
            "exact_after_nfkc_whitespace_only": exact,
            "normalized_csv_chars": len(left), "normalized_candidate_chars": len(right),
            "csv_text_sha256": hashlib.sha256(left.encode("utf-8")).hexdigest(),
            "candidate_text_sha256": hashlib.sha256(right.encode("utf-8")).hexdigest(),
            "shared_ocr_signature_parenthesis_21": "(21" in row["isi_pasal"],
            "decision": "diagnostic_only_no_status_change",
        })

    counts26 = Counter()
    exact26_direct_by_class = Counter()
    exact26_with_heading_by_class = Counter()
    mapped26 = 0
    out_of_scope_labels = []
    seen26 = set()
    for i, row in enumerate(rows26, start=2):
        m = re.fullmatch(r"Pasal\s+VII\s+angka\s+(\d+)", row["pasal"].strip(), flags=re.I)
        if not m:
            out_of_scope_labels.append(row["pasal"])
            results.append({
                "source_file": f26.name, "csv_row": i, "source_label": row["uu_sumber"],
                "csv_unit_label": row["pasal"], "unit_id": None, "scope_match": False,
                "current_review_status": "not_mapped_to_frozen_55_item_scope",
                "candidate_class": None, "csv_printed_pages": row["halaman_pdf"],
                "exact_after_nfkc_whitespace_only": None,
                "decision": "not_counted_in_active_scope; inspect separately if scope changes",
            })
            continue
        item_no = int(m.group(1))
        uid = f"UU-1-2026:pasal-vii:item-{item_no}"
        if uid in seen26:
            raise ValueError(f"Duplicate 2026 item key: {uid}")
        seen26.add(uid)
        target = items.get(item_no)
        if target is None:
            raise ValueError(f"No active amendment target for {uid}")
        mapped26 += 1
        q = queue.get(uid)
        cls = q.get("candidate_class", "already_terminal_or_unqueued") if q else "already_terminal_or_unqueued"
        status = target.get("review_status", "unknown")
        counts26[status] += 1
        candidate = target.get("text", "")
        direct_csv = normalize_safe(" ".join(x for x in [row["ketentuan_perubahan"], row["isi_pasal"]] if x.strip()))
        heading_aligned_csv = normalize_safe(" ".join(x for x in [row["ketentuan_perubahan"], row["pasal_yang_diubah"], row["isi_pasal"]] if x.strip()))
        candidate_norm = normalize_safe(candidate)
        direct_exact = direct_csv == candidate_norm
        heading_exact = heading_aligned_csv == candidate_norm
        if direct_exact and status == "needs_review":
            exact26_direct_by_class[cls] += 1
        if heading_exact and status == "needs_review":
            exact26_with_heading_by_class[cls] += 1
        results.append({
            "source_file": f26.name, "csv_row": i, "source_label": row["uu_sumber"],
            "csv_unit_label": row["pasal"], "unit_id": uid, "scope_match": True,
            "current_review_status": status, "candidate_class": cls,
            "csv_printed_pages": row["halaman_pdf"], "candidate_pdf_pages": target.get("pdf_pages", []),
            "exact_direct_fields_after_nfkc_whitespace_only": direct_exact,
            "exact_with_target_heading_after_nfkc_whitespace_only": heading_exact,
            "normalized_candidate_chars": len(candidate_norm),
            "candidate_text_sha256": hashlib.sha256(candidate_norm.encode("utf-8")).hexdigest(),
            "decision": "diagnostic_only_no_status_change",
        })

    if len(seen23) != 624 or mapped26 != 55 or len(out_of_scope_labels) != 8:
        raise ValueError(f"Scope preflight mismatch: 2023={len(seen23)}, 2026 mapped={mapped26}, 2026 nonmapped={len(out_of_scope_labels)}")
    pending23_exact = sum(exact23_by_class.values())
    pending26_direct_exact = sum(exact26_direct_by_class.values())
    pending26_heading_exact = sum(exact26_with_heading_by_class.values())
    pending_scoped = sum(1 for r in results if r.get("scope_match") and r.get("current_review_status") == "needs_review")
    if pending_scoped != 613:
        raise ValueError(f"Expected 613 pending CSV-covered targets, found {pending_scoped}")

    input_meta = []
    for p in [f23, f26, fmerged]:
        input_meta.append({"file": p.name, "bytes": p.stat().st_size, "sha256": sha256(p), "extraction_provenance": "not supplied in CSV"})
    summary = {
        "diagnostic_id": "2026-12-14_csv_comparison_diagnostic_v1",
        "created_date": date.today().isoformat(),
        "decision": "DIAGNOSTIC_ONLY_NO_STATUS_CHANGES",
        "input_files": input_meta,
        "csv_rows": {"uu_1_2023": len(rows23), "uu_1_2026": len(rows26), "combined": len(merged)},
        "combined_is_exact_ordered_concatenation_of_individual_csvs": merged_is_exact_concat,
        "active_scope": {"total_targets": 1758, "current_status_counts": current_counts, "queue_before": 1346,
                         "csv_covered_pending_targets": pending_scoped, "uncovered_pending_targets": 1346 - pending_scoped},
        "uu_1_2023": {"rows_mapped": len(seen23), "status_counts": dict(counts23),
                       "needs_review_rows": counts23.get("needs_review", 0),
                       "needs_review_exact_after_nfkc_whitespace_only": pending23_exact,
                       "needs_review_nonexact": counts23.get("needs_review", 0) - pending23_exact,
                       "exact_pending_by_candidate_class": dict(exact23_by_class),
                       "exact_pending_rows_containing_literal_parenthesis_21": marker_exact_pending},
        "uu_1_2026": {"rows_total": len(rows26), "mapped_to_frozen_pas_vii_items_1_55": mapped26,
                       "unmapped_labels_not_counted_in_frozen_scope": out_of_scope_labels,
                       "status_counts_for_mapped_items": dict(counts26),
                       "needs_review_rows": counts26.get("needs_review", 0),
                       "exact_direct_change_clause_plus_body": pending26_direct_exact,
                       "exact_after_inserting_target_article_heading_field": pending26_heading_exact,
                       "exact_direct_by_candidate_class": dict(exact26_direct_by_class),
                       "exact_with_heading_by_candidate_class": dict(exact26_with_heading_by_class),
                       "comparison_caveat": "CSV splits amendment metadata/body; candidate text retains printed headings/page spillover. Exact counts are diagnostic and depend on field alignment."},
        "comparison_method": {"normalization": "Unicode NFKC and whitespace collapse only; case, digits, punctuation, negation, and OCR-confusable characters preserved.",
                              "not_performed": ["no OCR correction", "no majority voting", "no source-PDF promotion", "no review-status change"],
                              "provenance": "CSV files provide no extraction library/version/method metadata; previous page inspection showed matching OCR-layer error signatures in CSV and PDF text extraction."},
        "queue_reduction": {"official_before": 1346, "official_after": 1346, "official_status_changes": 0,
                            "why": "The comparison inputs have unverified provenance and are not demonstrated to be an independent witness of the printed page. The existing acceptance gate and source-verification rules remain in force."},
        "comparison_rows": len(results),
    }
    spot_check_path = out_dir / "source_layer_spot_checks.json"
    source_spot_checks = json.loads(spot_check_path.read_text(encoding="utf-8")) if spot_check_path.exists() else {"spot_checks": []}
    summary["source_layer_spot_checks"] = source_spot_checks
    write_jsonl(out_dir / "unit_comparisons.jsonl", results)
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    spot_rows = source_spot_checks.get("spot_checks", [])
    spot_report = "\n".join(
        f"- {x['law_id']} PDF p.{x['printed_page_label']}: image `{x['visual_reading']}`; extracted text `{x['pdftotext_reading']}`. Image evidence: `{x['page_image_file']}` (SHA-256 `{x['page_image_sha256']}`)."
        for x in spot_rows
    ) or "- No retained page-image spot checks."
    report = f'''# CSV comparison diagnostic v1

Date: {summary['created_date']}<br>
Decision: **diagnostic only; no review status changed**.

## Input inventory

| File | Rows | SHA-256 | Note |
| --- | ---: | --- | --- |
| `{f23.name}` | {len(rows23)} | `{input_meta[0]['sha256']}` | 624 Pasal 1-624 |
| `{f26.name}` | {len(rows26)} | `{input_meta[1]['sha256']}` | 55 Pasal VII Angka 1-55 plus 8 other provisions |
| `{fmerged.name}` | {len(merged)} | `{input_meta[2]['sha256']}` | Exact ordered concatenation of the two files above: **{str(merged_is_exact_concat).lower()}**; not an independent third verifier |

CSV provenance (extraction software/version and whether the source was the PDF image or its embedded OCR text) was not provided.

## Coverage and comparison results

The active queue had **{current_counts['needs_review']} `needs_review`** units before this diagnostic. The two distinct CSVs map to **{pending_scoped}** currently pending scoped units: 558 Pasal from UU 1/2023 and 55 Pasal VII amendment items from UU 1/2026. The remaining **{1346-pending_scoped}** pending units are not covered, mainly explanations.

| Comparison | Pending units | Exact after conservative normalization | Non-exact |
| --- | ---: | ---: | ---: |
| UU 1/2023: CSV `isi_pasal` vs active Pasal text | 558 | {pending23_exact} | {counts23.get('needs_review',0)-pending23_exact} |
| UU 1/2026: `ketentuan_perubahan` + `isi_pasal` vs candidate text | 55 | {pending26_direct_exact} | {55-pending26_direct_exact} |
| UU 1/2026: same plus `pasal_yang_diubah` as heading aid | 55 | {pending26_heading_exact} | {55-pending26_heading_exact} |

Normalization was limited to Unicode NFKC and collapsing whitespace. Case, digits, punctuation, legal negations, and OCR-confusable characters were preserved. The two UU 1/2026 equality counts differ because the CSV splits fields while the candidate text contains printed headings and page spillover; neither count is an acceptance result.

Of the {pending23_exact} exact UU 1/2023 matches still in `needs_review`, **{marker_exact_pending}** contain the literal `(21` in both the CSV and active candidate. The visually inspected PDF page shows that this signature can correspond to printed `(2)`. Therefore exact CSV agreement can preserve a bad OCR-layer reading.

### Source-page spot checks

The inspected pages contain full-page scanned images plus machine-readable text. These two examples directly show that the extracted text can differ from what is printed:

{spot_report}

These are illustrative spot checks only; they do not establish the error rate across all pages.

## Status decision

The official queue remains **1,346 `needs_review`**; **0 units** were promoted by this diagnostic. The CSVs help locate matches and differences, but they do not establish the correct printed text without verified independent provenance. The combined CSV is a duplicate aggregate, and the separate CSVs repeat OCR-like signatures seen in the embedded PDF text layer. Do not count a CSV match as `machine_agreement` or `verified_source` under the current protocol.

The 8 UU 1/2026 rows outside Pasal VII Angka 1-55 are listed in `summary.json`; they were not mapped into the frozen active scope. Detailed per-unit comparisons and hashes are in `unit_comparisons.jsonl`. Input copies are preserved under `inputs/`.

## Next valid use

Use the per-unit comparison to prioritize differences. To reduce the official review queue, verify units against the rendered PDF image (or establish and validate a genuinely independent extraction path with a new preregistered holdout); register accepted source checks through the existing source-review workflow. This diagnostic did not alter the active corpus, ledger, or acceptance gate.
'''
    (out_dir / "REPORT.md").write_text(report, encoding="utf-8")
    print(json.dumps({
        "decision": summary["decision"],
        "current_queue_before_after": [1346, summary["queue_reduction"]["official_after"]],
        "2023_pending_exact": [pending23_exact, counts23.get("needs_review", 0)],
        "2026_pending_exact_direct": [pending26_direct_exact, 55],
        "2026_pending_exact_with_heading": [pending26_heading_exact, 55],
        "combined_is_duplicate_aggregate": merged_is_exact_concat,
        "report": str(out_dir / "REPORT.md"),
        "comparison_rows": len(results),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
