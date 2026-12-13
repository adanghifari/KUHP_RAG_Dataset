"""Build a conservative, source-linked candidate map for Pasal VII UU 1/2026.

Run from the KUHP_RAG_Dataset repository root. This does not verify OCR or
determine which wording is currently effective.
"""
import json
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
    25: "ayat (1) diubah", 37: "ayat (1) diubah",
    38: "ayat (1) diubah", 40: "ayat (1) diubah",
    45: "ayat (1) diubah",
    55: "ayat (1) huruf v dan ayat (14) dihapus; ayat (1) huruf b, r, w, y, z, aa; ayat (6), (18) diubah",
}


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
    assert [x["item_number"] for x in items] == list(range(1, 56)), "55 numbered items required"
    mapped = []
    for item in items:
        number = item["item_number"]
        target = str(TARGETS[number - 1])
        text_2026 = item["text"]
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
        mapped.append({
            "mapping_id": f"UU-1-2026:pasal-vii:item-{number}:map",
            "item_number": number,
            "item_id": item["unit_id"],
            "target_article": target,
            "target_reference": EXPLANATION_ONLY.get(number, f"Pasal {target}"),
            "target_detail_candidate": DETAILS.get(number, ADDED_AYAT.get(number)),
            "operation_candidate": operation(number),
            "source_2023_unit_id": source["unit_id"] if source else None,
            "source_2023_pdf_pages": source["pdf_pages"] if source else [],
            "source_2023_sha256": source["source_sha256"] if source else None,
            "source_2023_official_url": source["official_url"] if source else None,
            "text_2023_candidate": source["text"] if source else None,
            "text_2023_review_status": source["review_status"] if source else None,
            "source_2026_pdf_pages": item["pdf_pages"],
            "source_2026_sha256": item["source_sha256"],
            "source_2026_official_url": item["official_url"],
            "text_2026_candidate": text_2026,
            "text_2026_kind": "whole_amendment_item_not_clean_replacement_article",
            "explanation_2023_candidates": [
                {"unit_id": x["unit_id"], "pdf_pages": x["pdf_pages"], "text": x["text"],
                 "review_status": x["review_status"]} for x in explanation_2023],
            "explanation_2026_context_candidates": [
                {"unit_id": x["unit_id"], "pdf_pages": x["pdf_pages"], "text": x["text"],
                 "review_status": x["review_status"]} for x in explanation_2026],
            "mapping_status": "candidate_mapped",
            "review_status": "needs_review",
            "review_notes": (
                "Verify amendment item against PDF image, OCR, item boundaries and affected subunits. "
                "For explanation-only items, verify replacement wording in the explanation PDF; "
                "2026 explanation context is not yet proven to be that replacement."
                if number in EXPLANATION_ONLY else
                "Verify amendment item against PDF image, OCR, item boundaries and affected subunits. "
                "Do not load this candidate as effective law."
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
    print(f"Wrote {len(mapped)} candidate mappings to {output}")


if __name__ == "__main__":
    main()
