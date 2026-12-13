"""Cross-check UU 1/2026 amendment pages against independent image OCR.

The result is diagnostic. A matching OCR result never verifies legal wording.
"""

import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(r"D:\Project\GenAI\KUHP_RAG_Dataset")
sys.path.insert(0, str(REPO / "scripts"))
from crosscheck_ocr import compare  # noqa: E402


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def main():
    primary = {p["pdf_page"]: p for p in read_jsonl(REPO / "data/pages/UU-1-2026.jsonl")}
    secondary_path = REPO / "audit/secondary_ocr_amendment_pages_2026.jsonl"
    secondary_rows = read_jsonl(secondary_path)
    secondary = {p["pdf_page"]: p for p in secondary_rows}
    expected = set(range(9, 51))
    if len(secondary_rows) != len(secondary) or set(secondary) != expected:
        raise ValueError(f"OCR page coverage error: missing={expected - set(secondary)}, extra={set(secondary) - expected}")

    page_rows = []
    for page in sorted(expected):
        base, ocr = primary[page], secondary[page]
        if (ocr["law_id"] != "UU-1-2026" or ocr["source_sha256"] != base["source_sha256"]
                or not ocr["raw_text"].strip() or not ocr["image_sha256"]):
            raise ValueError(f"Invalid source/OCR evidence at PDF page {page}")
        changes, ratio = compare(base, ocr)
        page_rows.append({
            "review_id": f"ocr:amendment-page:UU-1-2026:{page}",
            "review_type": "amendment_page_ocr_crosscheck",
            "unit_id": f"UU-1-2026:pasal-vii:page-{page}",
            "law_id": "UU-1-2026",
            "pdf_pages": [page],
            "source_sha256": base["source_sha256"],
            "image_sha256": ocr["image_sha256"],
            "review_status": "needs_review",
            "similarity": ratio,
            "difference_count": len(changes),
            "critical_candidate_count": sum(x["priority"] == "critical_candidate" for x in changes),
            "differences": changes,
            "method": "Primary PDF text layer versus Windows.Media.Ocr en-US from 120 dpi image; page-level diagnostic, not visual verification.",
        })

    by_page = {x["pdf_pages"][0]: x for x in page_rows}
    items = read_jsonl(REPO / "data/curated/amendments_2026.jsonl")
    if sorted(x["item_number"] for x in items) != list(range(1, 56)):
        raise ValueError("Amendment item coverage error")
    item_rows = []
    for item in items:
        pages = item["source_2026_pdf_pages_visual"]
        if not pages or not set(pages) <= expected:
            raise ValueError(f"Amendment item {item['item_number']} has invalid pages")
        item_rows.append({
            "review_id": f"ocr:amendment-item:{item['item_number']:02}",
            "review_type": "amendment_item_page_ocr_risk",
            "unit_id": item["item_id"],
            "item_number": item["item_number"],
            "operation_verified": item["operation_verified"],
            "pdf_pages": pages,
            "source_sha256": item["source_2026_sha256"],
            "review_status": item["review_status"],
            "text_2026_review_status": item["text_2026_review_status"],
            "page_crosscheck_ids": [by_page[p]["review_id"] for p in pages],
            "pages_with_differences": [p for p in pages if by_page[p]["difference_count"]],
            "page_critical_candidate_count": sum(by_page[p]["critical_candidate_count"] for p in pages),
            "interpretation": "Page-level OCR disagreements may include adjacent items, running heads and footers. They do not identify exact item corrections or verify the wording.",
        })

    write_jsonl(REPO / "audit/amendment_ocr_crosscheck_2026.jsonl", page_rows + item_rows)
    quarantine_path = REPO / "audit/quarantine.jsonl"
    existing_quarantine = [x for x in read_jsonl(quarantine_path) if x["review_type"] != "amendment_text_ocr_crosscheck"]
    amendment_quarantine = [{
        "review_id": f"quarantine:amendment-text:{x['item_number']:02}",
        "review_type": "amendment_text_ocr_crosscheck",
        "unit_id": x["unit_id"],
        "law_id": "UU-1-2026",
        "pdf_pages": x["pdf_pages"],
        "source_sha256": x["source_sha256"],
        "review_status": "quarantined",
        "reason": "Whole item text has not been visually checked word by word. Page-level independent OCR has disagreements; item-specific corrections cannot be inferred from the page diff.",
        "page_crosscheck_ids": x["page_crosscheck_ids"],
    } for x in item_rows if x["text_2026_review_status"] != "verified_source"]
    write_jsonl(quarantine_path, existing_quarantine + amendment_quarantine)
    summary = {
        "law_id": "UU-1-2026",
        "source_sha256": page_rows[0]["source_sha256"],
        "ocr_pages": len(page_rows),
        "ocr_page_range": [min(expected), max(expected)],
        "amendment_items": len(item_rows),
        "normative_items": sum(x["operation_verified"] != "penjelasan_diubah" for x in item_rows),
        "explanation_only_items": sum(x["operation_verified"] == "penjelasan_diubah" for x in item_rows),
        "pages_with_ocr_differences": sum(bool(x["difference_count"]) for x in page_rows),
        "total_page_differences": sum(x["difference_count"] for x in page_rows),
        "total_page_critical_candidates": sum(x["critical_candidate_count"] for x in page_rows),
        "item_review_statuses": dict(Counter(x["review_status"] for x in item_rows)),
        "text_2026_review_statuses": dict(Counter(x["text_2026_review_status"] for x in item_rows)),
        "unverified_item_quarantine_records": len(amendment_quarantine),
        "scope": "OCR diagnostic only; the one verified text has separate visual evidence, and OCR never promotes a text status",
    }
    (REPO / "audit/amendment_ocr_summary_2026.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
