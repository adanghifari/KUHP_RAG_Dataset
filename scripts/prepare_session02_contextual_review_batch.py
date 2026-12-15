#!/usr/bin/env python3
"""Prepare a small, explicitly transcribed Sesi 2 batch; never registers it."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


UNIT_SPANS: dict[str, list[tuple[int, int, int]]] = {
    "UU-1-2023:pasal-412": [(141, 16, 31)],
    "UU-1-2023:pasal-428": [(146, 37, 43), (147, 3, 15)],
    "UU-1-2023:pasal-446": [(153, 10, 24)],
    "UU-1-2023:pasal-464": [(160, 23, 38)],
    "UU-1-2023:pasal-551": [(190, 35, 45), (191, 5, 8)],
    "UU-1-2023:penjelasan:pasal-6": [(242, 21, 31)],
    "UU-1-2023:penjelasan:pasal-37": [(248, 19, 22)],
    "UU-1-2023:penjelasan:pasal-40": [(249, 22, 29)],
}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def correct(unit_id: str, text: str) -> tuple[str, str]:
    """Apply only corrections supported by the manually inspected source images."""
    if unit_id == "UU-1-2023:pasal-412":
        for old, new in [("(21 Terhadap", "(2) Terhadap"), ("Orang Ttra", "Orang Tua"), ("ayat(21", "ayat (2)")]:
            if old not in text:
                raise ValueError(f"Expected exact OCR fragment missing for {unit_id}: {old!r}")
            text = text.replace(old, new, 1)
        note = "p141: (21 -> (2); Orang Ttra -> Orang Tua; ayat(21 -> ayat (2)."
    elif unit_id == "UU-1-2023:pasal-428":
        for old, new in [("(21 Jika", "(2) Jika"), ("ayal (21", "ayat (2)")]:
            if old not in text:
                raise ValueError(f"Expected exact OCR fragment missing for {unit_id}: {old!r}")
            text = text.replace(old, new, 1)
        text, count = re.subn(r"(?m)^\s*7I\s*\n\s*-L47-\s*\n", "\n", text)
        if count != 1:
            raise ValueError(f"Expected one injected page-header artifact for {unit_id}, removed {count}")
        note = "pp146-147: ayat (2) marker restored; ayal -> ayat; OCR page-header/folio artifacts removed."
    elif unit_id == "UU-1-2023:pasal-446":
        for old, new in [("7 (tqjuh)", "7 (tujuh)"), ("(21 Jika", "(2) Jika"), ("(41 Ketentuan", "(4) Ketentuan"), ("ayat (21,", "ayat (2),")]:
            if old not in text:
                raise ValueError(f"Expected exact OCR fragment missing for {unit_id}: {old!r}")
            text = text.replace(old, new, 1)
        note = "p153: tujuh and ayat markers (2)/(4) transcribed from page image."
    elif unit_id == "UU-1-2023:pasal-464":
        if text.count("persetqjuan") != 2:
            raise ValueError("Expected two OCR occurrences of persetqjuan")
        text = text.replace("persetqjuan", "persetujuan")
        text, count = re.subn(r"\(1\)\s+l2l Jika", "(2) Jika", text)
        if count != 1:
            raise ValueError(f"Expected one malformed ayat marker, repaired {count}")
        text = re.sub(r"\n\s{30,}\(2\) Jika", "\n                  (2) Jika", text)
        note = "p160: persetujuan restored twice; malformed merged (1)/l2l marker transcribed as (2). p161 excluded: visual page contains only next-page header, no continuation of Pasal 464."
    elif unit_id == "UU-1-2023:pasal-551":
        if text.count("sebenarnyajika") != 2:
            raise ValueError("Expected two OCR occurrences of sebenarnyajika")
        text = text.replace("sebenarnyajika", "sebenarnya jika")
        text, count = re.subn(r"(?m)^\s*b\s+menggunakan", "b. menggunakan", text)
        if count != 1:
            raise ValueError(f"Expected one malformed huruf b label, repaired {count}")
        note = "pp190-191: sebenarnya jika restored twice and huruf b label transcribed from continuation page."
    elif unit_id == "UU-1-2023:penjelasan:pasal-6":
        for old, new in [("mengandr:ng", "mengandung"), ("intemasional", "internasional"), ("misaleya", "misalnya")]:
            if old not in text:
                raise ValueError(f"Expected exact OCR fragment missing for {unit_id}: {old!r}")
            text = text.replace(old, new)
        note = "p242: mengandung, internasional (both occurrences), and misalnya transcribed from page image."
    elif unit_id == "UU-1-2023:penjelasan:pasal-37":
        if text.count("pertanggungiawaban") != 2:
            raise ValueError("Expected two OCR occurrences of pertanggungiawaban")
        text = text.replace("pertanggungiawaban", "pertanggungjawaban")
        for old, new in [("strbt liabilitgl", "strict liability)"), ("uicaious liabilitgl", "vicarious liability)")]:
            if old not in text:
                raise ValueError(f"Expected exact OCR fragment missing for {unit_id}: {old!r}")
            text = text.replace(old, new)
        note = "p248: pertanggungjawaban (both occurrences), strict liability, and vicarious liability transcribed; closing parentheses are present in the source image."
    elif unit_id == "UU-1-2023:penjelasan:pasal-40":
        text = (
            "Ketentuan ini mengatur tentang batas umur minimum untuk dapat "
            "dipertanggungjawabkan secara pidana bagi anak yang melakukan Tindak "
            "Pidana. Penentuan batas umur 12 (dua belas) tahun didasarkan pada "
            "pertimbangan psikologis yaitu kematangan emosional, intelektual, dan mental "
            "anak. Anak di bawah umur 12 (dua belas) tahun tidak dapat "
            "dipertanggungjawabkan secara pidana dan karena itu penanganan "
            "perkaranya dilaksanakan sesuai dengan ketentuan peraturan perundang-"
            "undangan yang mengatur mengenai sistem peradilan pidana anak."
        )
        note = "p249: complete Pasal 40 explanation re-transcribed from rendered source image, including the words damaged by replacement-character OCR."
    else:
        raise KeyError(unit_id)
    return text, note


def prepare(args: argparse.Namespace) -> dict[str, Any]:
    root = args.root.resolve()
    draft = read_json(root / "audit/full_corpus_v1/drafts/session_02_review_draft.json")
    draft_rows = {row["unit_id"]: row for row in draft["reviews"]}
    scope = read_json(root / "audit/automation_v2/scope_manifest.json")
    targets = {row["unit_id"]: row for row in scope["targets"]}
    ledger_cache = {path: {row.get("unit_id"): row for row in read_jsonl(root / path)} for path in {t["input_record"] for t in scope["targets"]}}
    pages = {row["pdf_page"]: row["raw_text"].splitlines() for row in read_jsonl(root / "data/pages/UU-1-2023.jsonl")}
    evidence_images: dict[int, dict[str, Any]] = {}
    reviews: list[dict[str, Any]] = []

    for unit_id, span_defs in UNIT_SPANS.items():
        draft_row = draft_rows[unit_id]
        target = targets[unit_id]
        ledger_path = target["input_record"]
        ledger_row = ledger_cache[ledger_path][unit_id]
        if ledger_row[draft_row["status_field"]] != "needs_review":
            raise ValueError(f"Stale status for {unit_id}")
        before = ledger_row[draft_row["text_field"]]
        if sha256_text(before) != draft_row["expected_before_text_sha256"]:
            raise ValueError(f"Stale text hash for {unit_id}")
        final_text, note = correct(unit_id, before)
        verified_pages = [page for page, _, _ in span_defs]
        if not set(verified_pages).issubset(set(target["pdf_pages"])):
            raise ValueError(f"Selected source page is outside frozen scope for {unit_id}")
        source_spans = []
        for page, start, end in span_defs:
            if page not in pages or start < 1 or end > len(pages[page]) or start > end:
                raise ValueError(f"Invalid source span for {unit_id}: {page}:{start}-{end}")
            source_spans.append({"pdf_page": page, "line_start": start, "line_end": end})

        available_images = {row["pdf_page"]: row for row in draft_row["images"]}
        for page in verified_pages:
            image = available_images.get(page)
            if not image:
                raise ValueError(f"Missing visual evidence image for {unit_id}, page {page}")
            image_path = root / image["image_path"]
            if not image_path.exists() or sha256_bytes(image_path.read_bytes()) != image["image_sha256"]:
                raise ValueError(f"Image hash mismatch for {unit_id}, page {page}")
            evidence_images[page] = {"pdf_page": page, "image_path": image["image_path"], "image_sha256": image["image_sha256"]}

        reviews.append({
            "unit_id": unit_id,
            "ledger_path": ledger_path,
            "id_field": draft_row["id_field"],
            "status_field": draft_row["status_field"],
            "text_field": draft_row["text_field"],
            "expected_scope_pdf_pages": target["pdf_pages"],
            "expected_before_text_sha256": draft_row["expected_before_text_sha256"],
            "verified_pdf_pages": verified_pages,
            "image_pages": verified_pages,
            "verified_source_spans": source_spans,
            "verified_text": final_text,
            "finding": f"Manual visual transcription/correction against the rendered source page image(s) and exact stated line spans. {note} The complete unit boundary was checked on the cited page image(s); PyMuPDF text was used only to locate lines. No second reviewer or legal-effect review was performed."
        })

    manifest = read_json(root / "source_manifest.json")
    source_hash = next(item["sha256"] for item in manifest["sources"] if item["id"] == "UU-1-2023")
    batch = {
        "batch_id": args.batch_id,
        "reviewed_at": args.reviewed_at,
        "review_method": "Manual visual review of eight explicitly listed complete units using the stored 200 dpi rendered source PDF page images; the corresponding PyMuPDF page text was used only to identify exact line spans. OCR-corrupted words, numbering, page headers, and unit boundaries were resolved against the image itself. The included spans are restricted to the actual text of each unit. This is source transcription verification only, not legal-effect review; no second reviewer participated.",
        "source_pdf": "sources/UU Nomor 1 Tahun 2023.pdf",
        "source_sha256": source_hash,
        "queue_snapshot": args.queue_snapshot,
        "images": [evidence_images[p] for p in sorted(evidence_images)],
        "reviews": reviews,
    }
    out = args.output if args.output.is_absolute() else root / args.output
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {"candidate": str(out), "units": len(reviews), "pages": sorted(evidence_images), "sha256": sha256_bytes(out.read_bytes())}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--batch-id", required=True)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--queue-snapshot", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
