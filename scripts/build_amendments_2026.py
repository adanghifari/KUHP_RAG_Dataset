"""Build a source-linked amendment map for Pasal VII UU 1/2026.

Run from the KUHP_RAG_Dataset repository root. The committed visual audit
verifies amendment targets and operations, while most wording remains an OCR
candidate. This does not determine which wording is currently effective.
"""
import json
import re
from pathlib import Path


ROOT = Path.cwd()
TARGETS = [
    3, 8, 37, 48, 49, 66, 69, 76, 77, 82, 83, 84, 90, 91, 95, 99, 100,
    101, 103, 120, 121, 132, 136, 196, 243, 251, 263, 264, 281, 295,
    296, 297, 299, 300, 332, 375, 398, 407, 433, 455, 457, 458, 466,
    473, 521, 597, "599A", 605, 606, 609, 610, 613, 615, 616, 622,
]
assert len(TARGETS) == 55

EXPLANATION_ONLY = {4: "Pasal 48", 39: "Pasal 433 ayat (3)",
                    42: "Pasal 458 ayat (1)", 43: "Pasal 466 ayat (1)"}
ADDED_AYAT = {6: "ayat (6)", 21: "ayat (3)", 26: "ayat (3)", 52: "ayat (3)"}
DELETED_ARTICLE = {53, 54}
DETAILS = {
    1: "ayat (3) dan (5) diubah", 2: "ayat (3) dihapus",
    13: "ayat (1) huruf b diubah", 15: "ayat (3) diubah",
    16: "ayat (1) diubah",
    17: "ayat (2) dan (5) dihapus; ayat (1), (4), dan (6) diubah",
    25: "ayat (1) diubah", 37: "ayat (1) diubah",
    38: "ayat (1) diubah", 40: "ayat (1) diubah",
    45: "ayat (1) diubah", 46: "ayat (2) diubah",
    55: "ayat (1) huruf v dan ayat (14) dihapus; ayat (1) huruf b, r, w, y, z, aa; ayat (6), (18) diubah",
}


def affected_units(number, target):
    """Operations on explicit subunits, transcribed from the amendment lead-in."""
    def unit(kind, op, paragraph=None, letter=None):
        result = {"unit_type": kind, "operation": op}
        if paragraph is not None:
            result["paragraph"] = paragraph
        if letter is not None:
            result["letter"] = letter
        return result

    changes = {
        1: [unit("ayat", "diubah", 3), unit("ayat", "diubah", 5)],
        2: [unit("ayat", "dihapus", 3)],
        6: [unit("ayat", "ditambahkan", 6)],
        13: [unit("huruf", "diubah", 1, "b")],
        15: [unit("ayat", "diubah", 3)],
        16: [unit("ayat", "diubah", 1)],
        17: [unit("ayat", "dihapus", p) for p in (2, 5)] +
            [unit("ayat", "diubah", p) for p in (1, 4, 6)],
        21: [unit("ayat", "ditambahkan", 3)],
        25: [unit("ayat", "diubah", 1)],
        26: [unit("ayat", "ditambahkan", 3)],
        37: [unit("ayat", "diubah", 1)],
        38: [unit("ayat", "diubah", 1)],
        39: [unit("penjelasan_ayat", "diubah", 3)],
        40: [unit("ayat", "diubah", 1)],
        42: [unit("penjelasan_ayat", "diubah", 1)],
        43: [unit("penjelasan_ayat", "diubah", 1)],
        45: [unit("ayat", "diubah", 1)],
        46: [unit("ayat", "diubah", 2)],
        52: [unit("ayat", "ditambahkan", 3)],
        55: [unit("huruf", "dihapus", 1, "v"), unit("ayat", "dihapus", 14)] +
            [unit("huruf", "diubah", 1, letter) for letter in ("b", "r", "w", "y", "z", "aa")] +
            [unit("ayat", "diubah", p) for p in (6, 18)],
    }
    if number == 4:
        return [unit("penjelasan_pasal", "diubah")]
    if number in changes:
        return changes[number]
    return [unit("pasal", "dihapus" if number in DELETED_ARTICLE else
                 "disisipkan" if number == 47 else "diubah")]


def rows(path):
    with (ROOT / path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def operation(number):
    if number in EXPLANATION_ONLY:
        return "penjelasan_diubah"
    if number in DELETED_ARTICLE:
        return "pasal_dihapus"
    if number == 47:
        return "pasal_disisipkan"
    if number in ADDED_AYAT:
        return "ayat_ditambahkan"
    if number in (2, 17, 55):
        return "campuran_diubah_dihapus" if number != 2 else "ayat_dihapus"
    return "pasal_atau_subunit_diubah"


def main():
    items = rows("data/candidates/uu_2026_kuhp_amendment_items.jsonl")
    normative = {str(x["article"]): x for x in rows("data/curated/normative_units.jsonl")}
    explanation = rows("data/curated/explanations.jsonl")
    visual_reviews = {x["item_number"]: x for x in rows("audit/amendment_visual_reviews_2026.jsonl")}
    text_findings = rows("audit/amendment_text_visual_findings_2026.jsonl")
    assert len({x["item_number"] for x in text_findings}) == len(text_findings), "Duplicate amendment text finding"
    text_reviews = {x["item_number"]: x for x in text_findings}
    replacements = {x["item_number"]: x for x in rows("data/curated/explanation_changes_2026.jsonl")}
    assert [x["item_number"] for x in items] == list(range(1, 56)), "55 numbered items required"
    assert set(visual_reviews) == set(range(1, 56)), "Visual mapping audit must cover all 55 items"
    assert set(replacements) == set(EXPLANATION_ONLY), "Four explanation replacements required"
    mapped = []
    for item in items:
        number = item["item_number"]
        target = str(TARGETS[number - 1])
        visual = visual_reviews[number]
        assert visual["target_article_verified"] == target
        assert visual["operation_verified"] == operation(number)
        assert visual["source_sha256"] == item["source_sha256"]
        assert visual["mapping_review_status"] == "verified_source"
        assert visual["visual_pdf_pages"] and visual["visual_pdf_pages"][-1] <= 50
        assert set(visual["visual_pdf_pages"]).issubset(item["pdf_pages"])
        assert visual["instruction_detail_verified"] == DETAILS.get(number, ADDED_AYAT.get(number))
        text_review = text_reviews.get(number)
        if text_review:
            assert number not in EXPLANATION_ONLY, "Explanation-only item must use explanation_changes_2026"
            assert text_review["source_sha256"] == item["source_sha256"]
            assert text_review["pdf_pages"] == visual["visual_pdf_pages"]
            assert text_review["text"].strip() and text_review["reviewed_at"] and text_review["reviewer"]
        text_2026 = item["text"]
        # Printed continuation cues on page bottoms belong to the *next*
        # item, while some extracted items begin with that cue repeated before
        # their actual heading on the following page. Keep the original item
        # intact in data/candidates and trim only this curated field.
        heading = re.compile(rf"(?<!\d){number}\.\s*Ketentuan", re.IGNORECASE)
        matches = list(heading.finditer(text_2026[:800]))
        if len(matches) > 1:
            text_2026 = text_2026[matches[-1].start():]
        if number == 22:
            true_heading = re.search(r"22\.\s*Ketenluan\s+Pasal\s+132", text_2026)
            assert true_heading, "Expected visually checked OCR heading of item 22"
            text_2026 = text_2026[true_heading.start():]
        teaser_pattern = {5: r"6\.\s*Ketentuan\s*\.\s*\.\s*\.",
                          9: r"1O\.\s*Ketentuan\s*\.\s*\.\s*\.",
                          48: r"49\.\s*Ketentuan\s*\.\s*\.\s*\."}
        if number in teaser_pattern:
            teaser = re.search(teaser_pattern[number], text_2026)
            assert teaser, f"Expected verified footer teaser in item {number}"
            text_2026 = text_2026[:teaser.start()].rstrip()
        if number == 55:
            assert text_2026.count("BAB IV") == 1, "Expected closing chapter heading"
            text_2026 = text_2026.split("BAB IV", 1)[0].rstrip()
        source = normative.get(target)
        if number != 47:
            assert source is not None, f"Missing 2023 article {target}"
        else:
            assert source is None, "Inserted Pasal 599A unexpectedly exists in 2023"
        explanation_2023 = []
        explanation_2026 = []
        if number in EXPLANATION_ONLY:
            explanation_2023 = [x for x in explanation if x["law_id"] == "UU-1-2023" and
                                x.get("context", {}).get("article") == target]
            explanation_2026 = [x for x in explanation if x["law_id"] == "UU-1-2026" and
                                x.get("context", {}).get("roman") == "VII" and
                                x.get("context", {}).get("item") == number]
            assert explanation_2023 and explanation_2026, f"Missing explanation context: {number}"
            replacement = replacements[number]
            assert replacement["target_article"] == target
            assert replacement["source_2023_sha256"] == source["source_sha256"]
            assert replacement["source_2026_sha256"] == item["source_sha256"]
            assert replacement["text_review_status"] == "verified_source"
            assert replacement["source_2023_pdf_page"] in {p for x in explanation_2023 for p in x["pdf_pages"]}
            assert replacement["source_2026_pdf_page"] in {p for x in explanation_2026 for p in x["pdf_pages"]}
            assert replacement["target_paragraph"] == {4: None, 39: 3, 42: 1, 43: 1}[number]
        else:
            replacement = None
        mapped.append({
            "mapping_id": f"UU-1-2026:pasal-vii:item-{number}:map",
            "item_number": number,
            "item_id": item["unit_id"],
            "target_article": target,
            "target_reference": EXPLANATION_ONLY.get(number, f"Pasal {target}"),
            "target_detail_candidate": DETAILS.get(number, ADDED_AYAT.get(number)),
            "affected_units_verified": affected_units(number, target),
            "operation_candidate": operation(number),
            "operation_verified": visual["operation_verified"],
            "mapping_review_status": visual["mapping_review_status"],
            "mapping_visual_review_id": visual["review_id"],
            "source_2023_unit_id": source["unit_id"] if source else None,
            "source_2023_pdf_pages": source["pdf_pages"] if source else [],
            "source_2023_sha256": source["source_sha256"] if source else None,
            "source_2023_official_url": source["official_url"] if source else None,
            "text_2023_candidate": source["text"] if source else None,
            "text_2023_review_status": source["review_status"] if source else None,
            "source_2026_pdf_pages": item["pdf_pages"],
            "source_2026_pdf_pages_visual": visual["visual_pdf_pages"],
            "source_2026_sha256": item["source_sha256"],
            "source_2026_official_url": item["official_url"],
            "text_2026_candidate": text_2026,
            "text_2026_verified": text_review["text"] if text_review else None,
            "text_2026_review_status": "verified_source" if text_review else "needs_review",
            "text_2026_visual_reason": text_review["reason"] if text_review else None,
            "text_2026_kind": "whole_amendment_item_not_clean_replacement_article",
            "text_2023_affected_explanation_verified": replacement["text_2023_verified"] if replacement else None,
            "text_2026_affected_explanation_verified": replacement["text_2026_verified"] if replacement else None,
            "affected_explanation_review_status": replacement["text_review_status"] if replacement else None,
            "affected_explanation_id": replacement["replacement_id"] if replacement else None,
            "explanation_2023_candidates": [
                {"unit_id": x["unit_id"], "pdf_pages": x["pdf_pages"], "text": x["text"],
                 "review_status": x["review_status"]} for x in explanation_2023],
            "explanation_2026_context_candidates": [
                {"unit_id": x["unit_id"], "pdf_pages": x["pdf_pages"], "text": x["text"],
                 "review_status": x["review_status"]} for x in explanation_2026],
            "mapping_status": "verified_source",
            "review_status": "needs_review",
            "review_notes": (
                "Target, operation, item boundaries and affected explanation text verified against PDF images. "
                "The other explanation context is not a replacement for the named unit. "
                "Article source text remains separately under Task 1 review; do not load as effective law."
                if number in EXPLANATION_ONLY else
                "Target, operation and item boundaries verified against PDF images. "
                "Full OCR wording and 2023 article text remain under review; do not load as effective law."
            ),
        })
    assert {x["item_number"] for x in mapped} == set(range(1, 56))
    assert all(x["source_2026_pdf_pages"] and x["text_2026_candidate"] for x in mapped)
    assert all(x["source_2023_pdf_pages"] and x["text_2023_candidate"] for x in mapped
               if x["item_number"] != 47)
    output = ROOT / "data/curated/amendments_2026.jsonl"
    with output.open("w", encoding="utf-8", newline="\n") as stream:
        for row in mapped:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    correction_output = ROOT / "audit/amendment_text_corrections_2026.jsonl"
    with correction_output.open("w", encoding="utf-8", newline="\n") as stream:
        for row in mapped:
            finding = text_reviews.get(row["item_number"])
            if not finding or row["text_2026_candidate"] == row["text_2026_verified"]:
                continue
            correction = {
                "correction_id": f"correction:amendment-text:{row['item_number']:02}",
                "correction_type": "amendment_text",
                "unit_id": row["item_id"],
                "law_id": "UU-1-2026",
                "source_sha256": row["source_2026_sha256"],
                "official_url": row["source_2026_official_url"],
                "pdf_pages": finding["pdf_pages"],
                "before": row["text_2026_candidate"],
                "after": row["text_2026_verified"],
                "reason": finding["reason"],
                "reviewed_at": finding["reviewed_at"],
                "reviewer": finding["reviewer"],
            }
            stream.write(json.dumps(correction, ensure_ascii=False) + "\n")
    print(f"Wrote {len(mapped)} candidate mappings to {output}")


if __name__ == "__main__":
    main()
