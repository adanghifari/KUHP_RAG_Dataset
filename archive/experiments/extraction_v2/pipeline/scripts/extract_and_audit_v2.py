from __future__ import annotations

import argparse
import hashlib
import json
from difflib import SequenceMatcher
import platform
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

STRUCTURE_ANCHOR = re.compile(
    r"^\s*(?:BUKU\s+(?:KESATU|KEDUA)|BAB\s+[IVXLCDM]+|"
    r"BAGIAN\s+(?:KESATU|KEDUA|KETIGA|KEEMPAT|KELIMA|KEENAM|KETUJUH|KEDELAPAN)|"
    r"PARAGRAF\s+\d+)\s*$", re.I
)
ARTICLE_PREFIX = re.compile(r"^\s*PASA(?:L|I|1|7|T|\||\])\s*(.*?)\s*$", re.I)
ARTICLE_END_DOTS = re.compile(r"(?:(?:\s*\.\s*){2,}|…+)\s*$")
ARTICLE_NUMBER = re.compile(r"^[0-9OILTZ]+(?:\s*[0-9OILTZ]){0,3}\s*[A-Z]?$", re.I)
PAGE_MARK = re.compile(r"^\s*[-–_]\s*[A-Za-z0-9|]{1,4}\s*[-–_]\s*$", re.I)
FINAL_ENACTMENT_START = re.compile(r"^\s*Agar\s+setiap\s+\S+\s+mengetahui", re.I)
STRUCTURE_CONTINUATION = re.compile(r"^\s*(?:BAG|BUK|BAB|PARA)\w*.*(?:\s*\.\s*){2,}\s*$", re.I)
RUNNING = re.compile(r"^\s*(?:PRESIDEN|REPUBLIK\s+INDONESIA|REPUBUK\s+INDONESIA|SK\s*No\b)", re.I)
BOOK_TITLE = re.compile(r"^\s*BUKU\s+(?:KESATU|KEDUA)\s*$", re.I)

ID_MAP = str.maketrans({"O": "0", "I": "1", "L": "1", "T": "7", "Z": "2"})


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_hash(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(raw)


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    temp.replace(path)


def norm_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def compact_label(raw: str) -> str:
    return re.sub(r"\s+", "", raw).upper().translate(ID_MAP)


def center_x(bbox, width: float, tolerance: float = 0.06) -> bool:
    x0, _, x1, _ = bbox
    return abs(((x0 + x1) / 2) - width / 2) <= width * tolerance


def line_text(line: dict) -> str:
    return "".join(span.get("text", "") for span in line.get("spans", []))


def source_role(law_id: str, page: int) -> str:
    if law_id == "UU-1-2023":
        return "batang_tubuh" if page <= 229 else "penjelasan"
    if law_id == "UU-1-2026":
        return "batang_tubuh" if page <= 51 else ("penjelasan" if page <= 71 else "lampiran")
    return "unknown"


def extract_layout(pymupdf, law_id: str, source: dict, pdf_path: Path):
    pdf_hash = sha256_file(pdf_path)
    if pdf_hash != source["sha256"]:
        raise RuntimeError(f"Source hash mismatch: {law_id}: {pdf_hash}")
    with pymupdf.open(pdf_path) as doc:
        if len(doc) != source["pdf_pages"]:
            raise RuntimeError(f"Page count mismatch for {law_id}: {len(doc)}")
        for index, page in enumerate(doc):
            page_num = index + 1
            page_dict = page.get_text("dict", sort=False)
            lines = []
            for block_index, block in enumerate(page_dict.get("blocks", [])):
                for line_index, line in enumerate(block.get("lines", [])):
                    spans = line.get("spans", [])
                    text = line_text(line)
                    if not text.strip():
                        continue
                    bbox = [round(float(v), 3) for v in line.get("bbox", [0, 0, 0, 0])]
                    span_rows = []
                    for span_index, span in enumerate(spans):
                        span_rows.append({
                            "span_index": span_index,
                            "text": span.get("text", ""),
                            "bbox": [round(float(v), 3) for v in span.get("bbox", [0, 0, 0, 0])],
                            "font": span.get("font", ""),
                            "size": round(float(span.get("size", 0)), 3),
                            "flags": int(span.get("flags", 0)),
                        })
                    line_id = f"{law_id}:p{page_num:03d}:b{block_index}:l{line_index}"
                    lines.append({
                        "line_id": line_id,
                        "source_order": len(lines),
                        "visual_order": None,
                        "block_index": block_index,
                        "line_index": line_index,
                        "bbox": bbox,
                        "text": text,
                        "spans": span_rows,
                    })
            visual = sorted(lines, key=lambda r: (round(r["bbox"][1], 1), round(r["bbox"][0], 1), r["source_order"]))
            for visual_order, row in enumerate(visual):
                row["visual_order"] = visual_order
            source_text = page.get_text("text", sort=False)
            visual_text = page.get_text("text", sort=True)
            record = {
                "law_id": law_id,
                "pdf_page": page_num,
                "page_label": page.get_label(),
                "page_role": source_role(law_id, page_num),
                "source_sha256": pdf_hash,
                "width": round(float(page.rect.width), 3),
                "height": round(float(page.rect.height), 3),
                "rotation": int(page.rotation),
                "text_source_order": source_text,
                "text_visual_order": visual_text,
                "lines": lines,
                "line_count": len(lines),
                "source_order_text_sha256": sha256_bytes(source_text.encode("utf-8")),
                "visual_order_text_sha256": sha256_bytes(visual_text.encode("utf-8")),
            }
            record["record_sha256"] = canonical_hash(record)
            yield record


def is_decoration(text: str) -> str | None:
    stripped = text.strip()
    if not stripped:
        return "blank"
    if PAGE_MARK.fullmatch(stripped):
        return "printed_page_marker"
    if RUNNING.match(stripped):
        return "running_header_or_footer"
    return None


SECTION_ORDINALS = (
    "KESATU", "KEDUA", "KETIGA", "KEEMPAT", "KELIMA", "KEENAM",
    "KETUJUH", "KEDELAPAN", "KESEMBILAN", "KESEPULUH",
)


def structure_kind(text: str) -> str | None:
    """Classify structure labels, allowing only narrow OCR substitutions.

    Raw text is never rewritten. The fuzzy cases only route a line to heading
    context and are separately surfaced as review anomalies.
    """
    tokens = norm_space(text).upper().split()
    if len(tokens) == 1:
        # Text layers sometimes fuse the ordinal into the label ("Paragrad2").
        fused = re.fullmatch(r"([A-Z]+)([0-9OILTZ]+)", tokens[0])
        if fused:
            tokens = [fused.group(1), fused.group(2)]
    if len(tokens) != 2:
        return None
    head, tail = tokens
    if head == "BUKU" and tail in {"KESATU", "KEDUA"}:
        return "book"
    if head == "BAB" and re.fullmatch(r"[IVXLCDMU]+", tail):
        return "chapter"
    if head == "BAGIAN" and tail in SECTION_ORDINALS:
        return "section"
    if head == "PARAGRAF" and tail.isdigit():
        return "paragraph_group"

    # A common source-text failure is I -> R and U -> Q in centered labels
    # such as "Bagran Ketqjuh". Keep the recognized raw string untouched.
    similarity = lambda left, right: SequenceMatcher(None, left, right).ratio()
    if similarity(head, "BAGIAN") >= 0.80 and max(similarity(tail, item) for item in SECTION_ORDINALS) >= 0.70:
        return "section"
    paragraph_number = tail.translate(ID_MAP)
    if similarity(head, "PARAGRAF") >= 0.82 and paragraph_number.isdigit():
        return "paragraph_group"
    if similarity(head, "BUKU") >= 0.75 and tail in {"KESATU", "KEDUA"}:
        return "book"
    return None


def parse_article_label(text: str):
    match = ARTICLE_PREFIX.fullmatch(text.strip())
    if not match:
        return None
    raw = match.group(1).strip()
    dots = ARTICLE_END_DOTS.search(raw)
    is_continuation_cue = bool(dots)
    if dots:
        raw = raw[:dots.start()].strip()
    else:
        raw = re.sub(r"\s*\.\s*$", "", raw)
    if not ARTICLE_NUMBER.fullmatch(raw):
        return None
    compact = re.sub(r"\s+", "", raw).upper()
    suffix = "A" if compact.endswith("A") else ""
    digits = compact[:-1] if suffix else compact
    digits = digits.translate(ID_MAP)
    if not digits.isdigit():
        return None
    return digits + suffix, is_continuation_cue


def suspected_heading(text: str) -> str | None:
    stripped = norm_space(text)
    if re.match(r"^(?:BUKU|BAB|BAGIAN|PARAGRAF)\b", stripped, re.I):
        return "structure_heading"
    return None


def extract_legacy_leaks(root: Path, run_id: str):
    legacy_path = root / "data/candidates/kuhp_2023_articles.jsonl"
    if not legacy_path.is_file():
        return [], None
    legacy_hash = sha256_file(legacy_path)
    rows = []
    with legacy_path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            item = json.loads(line)
            source_text = item.get("raw_text") or item.get("text") or ""
            hits = []
            for line_no, text in enumerate(source_text.splitlines(), 1):
                kind = suspected_heading(text)
                if kind:
                    hits.append({"line_number": line_no, "text": text.strip(), "kind": kind})
            if hits:
                rows.append({
                    "run_id": run_id,
                    "unit_id": item.get("unit_id"),
                    "article": item.get("article"),
                    "pdf_pages": item.get("pdf_pages", []),
                    "legacy_input_sha256": legacy_hash,
                    "heading_line_hits": hits,
                    "triage_status": "candidate_unverified",
                })
    return rows, legacy_hash




def centered_text_shape(
    row: dict,
    page: dict,
    allow_punctuation: bool = False,
    max_width: float = 0.72,
    center_tolerance: float = 0.025,
) -> bool:
    text = norm_space(row["text"])
    if not text or len(text) > 160:
        return False
    if not allow_punctuation and re.search(r"[.!?;:,()]", text):
        return False
    words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*", text)
    if not words or len(words) > 10 or any(word.isdigit() for word in words):
        return False
    x0, _, x1, _ = row["bbox"]
    if x1 - x0 > page["width"] * max_width:
        return False
    return center_x(row["bbox"], page["width"], tolerance=center_tolerance)


def centered_heading_candidate(row: dict, page: dict) -> bool:
    text = norm_space(row["text"])
    if not centered_text_shape(row, page):
        return False
    words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*", text)
    connectors = {"dan", "atau", "di", "ke", "dari", "yang", "pada", "dalam", "dengan", "terhadap", "untuk", "atas", "sebagai"}
    if len(words) < 2 or (not words[0][0].isupper() and words[0].lower() not in connectors):
        return False
    for word in words:
        if word.lower() in connectors:
            continue
        if not word[0].isupper():
            return False
    return True


def article_candidates(page_records, run_id: str):
    article_rows = []
    anomalies = []
    all_root_labels = []
    pending_structure = []
    document_matter = []
    postamble_started = False
    current = None
    last_page = None

    def finalize():
        nonlocal current
        if current is None:
            return
        body_lines = current.pop("_body_lines")
        current["layout_excluded_lines"] = current.pop("_layout_excluded_lines")
        current["boundary_cues"] = current.pop("_boundary_cues")
        current["body_candidate_text"] = "\n".join(row["text"] for row in body_lines).strip()
        current["body_line_ids"] = [row["line_id"] for row in body_lines]
        current["pdf_pages"] = sorted({current["heading_pdf_page"], *(row["pdf_page"] for row in body_lines)})
        current["review_status"] = "needs_review"
        if not current["body_candidate_text"]:
            current["anomaly_tags"].append("empty_candidate_body")
        current["candidate_sha256"] = sha256_bytes(current["body_candidate_text"].encode("utf-8"))
        article_rows.append(current)
        current = None

    for page in page_records:
        if page["law_id"] != "UU-1-2023" or page["pdf_page"] > 229:
            continue
        last_page = page
        page_lines = sorted(page["lines"], key=lambda r: r["visual_order"])
        page_markers = [row for row in page_lines if PAGE_MARK.fullmatch(row["text"].strip())]
        printed_marker_top = min((row["bbox"][1] for row in page_markers), default=None)
        for row in page_lines:
            text = row["text"]
            stripped = text.strip()
            if postamble_started:
                if stripped:
                    document_matter.append({
                        "run_id": run_id, "law_id": page["law_id"],
                        "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                        "bbox": row["bbox"], "raw_text": text,
                        "matter_role": "document_postamble_after_final_enactment_clause",
                        "source_sha256": page["source_sha256"],
                    })
                continue

            decor = is_decoration(text)
            if decor:
                if current and decor != "blank":
                    current["_layout_excluded_lines"].append({
                        "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                        "text": text, "reason": decor, "bbox": row["bbox"],
                    })
                continue
            # Text above a printed page number is page furniture when that
            # marker exists. Keep a trace and flag unfamiliar text if it would
            # otherwise leak into a continuing article.
            is_uppercase_top_furniture = (
                row["bbox"][3] <= page["height"] * 0.22
                and center_x(row["bbox"], page["width"], tolerance=0.10)
                and stripped.upper() == stripped
                and len(stripped) <= 40
            )
            if current and is_uppercase_top_furniture:
                current["_layout_excluded_lines"].append({
                    "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                    "text": text, "reason": "upper_centered_top_page_furniture", "bbox": row["bbox"],
                })
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"top-furniture:{row['line_id']}",
                    "anomaly_type": "top_margin_furniture_excluded_from_continuing_article",
                    "unit_id": current["unit_id"], "law_id": page["law_id"],
                    "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                    "bbox": row["bbox"], "raw_text": text,
                    "disposition": "excluded_from_body_candidate_but_preserved_in_page_layout",
                })
                continue
            if printed_marker_top is not None and row["bbox"][3] < printed_marker_top and current:
                current["_layout_excluded_lines"].append({
                    "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                    "text": text, "reason": "above_printed_page_marker", "bbox": row["bbox"],
                })
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"top-margin:{row['line_id']}",
                    "anomaly_type": "top_margin_text_excluded_from_continuing_article",
                    "unit_id": current["unit_id"], "law_id": page["law_id"],
                    "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                    "bbox": row["bbox"], "raw_text": text,
                    "disposition": "excluded_from_body_candidate_but_preserved_in_page_layout",
                })
                continue

            if (current and current["article_number_candidate"] == 624
                    and stripped.casefold() == "agar"
                    and row["bbox"][1] >= page["height"] * 0.80):
                document_matter.append({
                    "run_id": run_id, "law_id": page["law_id"],
                    "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                    "bbox": row["bbox"], "raw_text": text,
                    "matter_role": "document_postamble_continuation_cue",
                    "source_sha256": page["source_sha256"],
                })
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"postamble-cue:{row['line_id']}",
                    "anomaly_type": "document_postamble_continuation_cue",
                    "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                    "line_id": row["line_id"], "bbox": row["bbox"],
                    "raw_text": text,
                    "disposition": "excluded_from_article_624_body; preserved_as_document_matter",
                })
                continue

            if (current and current["article_number_candidate"] == 624
                    and FINAL_ENACTMENT_START.match(stripped)):
                for pending in pending_structure:
                    document_matter.append({
                        "run_id": run_id, "law_id": page["law_id"],
                        "pdf_page": pending["pdf_page"], "line_id": pending["line_id"],
                        "bbox": pending["bbox"], "raw_text": pending["text"],
                        "matter_role": "document_postamble_continuation_cue",
                        "source_sha256": page["source_sha256"],
                    })
                pending_structure = []
                finalize()
                postamble_started = True
                document_matter.append({
                    "run_id": run_id, "law_id": page["law_id"],
                    "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                    "bbox": row["bbox"], "raw_text": text,
                    "matter_role": "document_postamble_start",
                    "source_sha256": page["source_sha256"],
                })
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"postamble-start:{row['line_id']}",
                    "anomaly_type": "document_postamble_boundary_after_article_624",
                    "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                    "line_id": row["line_id"], "bbox": row["bbox"],
                    "raw_text": text,
                    "disposition": "article_624_finalized_before_document_postamble",
                })
                continue

            if pending_structure and not re.search(r"[A-Za-z0-9]", stripped):
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"boundary-artifact:{row['line_id']}",
                    "anomaly_type": "nontext_artifact_at_structure_boundary",
                    "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                    "line_id": row["line_id"], "bbox": row["bbox"],
                    "raw_text": text,
                    "pending_structure": pending_structure,
                    "disposition": "not_added_to_article_or_heading_context; preserved_in_page_layout",
                })
                continue

            parsed_label = parse_article_label(text)
            if parsed_label is not None and parsed_label[1]:
                if current:
                    current["_boundary_cues"].append({
                        "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                        "bbox": row["bbox"], "text": text,
                        "candidate_next_label": parsed_label[0],
                    })
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"continuation:{row['line_id']}",
                    "anomaly_type": "article_continuation_cue",
                    "unit_id": current["unit_id"] if current else None,
                    "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                    "line_id": row["line_id"], "bbox": row["bbox"],
                    "raw_text": text, "candidate_label": parsed_label[0],
                    "disposition": "not_split_as_new_article_candidate",
                })
                continue

            if (STRUCTURE_CONTINUATION.fullmatch(stripped)
                    and row["bbox"][1] >= page["height"] * 0.80
                    and not center_x(row["bbox"], page["width"], tolerance=0.10)):
                cue = {
                    "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                    "bbox": row["bbox"], "text": text,
                    "cue_kind": "structure_continuation_cue",
                }
                if current:
                    current["_boundary_cues"].append(cue)
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"structure-cue:{row['line_id']}",
                    "anomaly_type": "structure_continuation_cue",
                    "unit_id": current["unit_id"] if current else None,
                    "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                    "line_id": row["line_id"], "bbox": row["bbox"],
                    "raw_text": text,
                    "disposition": "not_included_as_article_body",
                })
                continue

            if (re.search(r"(?:\.\s*){2,}\s*$|…+\s*$", stripped)
                    and row["bbox"][1] >= page["height"] * 0.80
                    and row["bbox"][0] >= page["width"] * 0.55):
                cue = {
                    "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                    "bbox": row["bbox"], "text": text,
                    "cue_kind": "text_continuation_cue",
                }
                if current:
                    current["_boundary_cues"].append(cue)
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"text-cue:{row['line_id']}",
                    "anomaly_type": "text_continuation_cue",
                    "unit_id": current["unit_id"] if current else None,
                    "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                    "line_id": row["line_id"], "bbox": row["bbox"],
                    "raw_text": text,
                    "disposition": "not_included_as_article_body",
                })
                continue

            kind = structure_kind(text)
            if kind:
                exact_structure_label = STRUCTURE_ANCHOR.fullmatch(stripped) is not None
                if not exact_structure_label:
                    anomalies.append({
                        "run_id": run_id, "anomaly_id": f"ocr-structure-label:{row['line_id']}",
                        "anomaly_type": "ocr_variant_in_structure_label",
                        "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                        "line_id": row["line_id"], "bbox": row["bbox"],
                        "raw_text": text, "recognized_kind": kind,
                        "disposition": "used_for_segmentation_only; raw_text_preserved; visual_review_required",
                    })
                pending_structure.append({
                    "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                    "bbox": row["bbox"], "text": text, "kind": kind,
                    "recognition": "exact_pattern" if exact_structure_label else "fuzzy_ocr_candidate",
                    "source_order": row["source_order"], "visual_order": row["visual_order"],
                })
                continue

            label = parsed_label[0] if parsed_label is not None else None
            if label is not None:
                if not center_x(row["bbox"], page["width"]):
                    anomalies.append({
                        "run_id": run_id, "anomaly_id": f"uncentered-root:{row['line_id']}",
                        "anomaly_type": "uncentered_article_heading_candidate",
                        "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                        "line_id": row["line_id"], "bbox": row["bbox"], "raw_text": text,
                        "candidate_label": label,
                        "disposition": "retained_in_body_until_visual_resolution",
                    })
                    if current:
                        current["_body_lines"].append({**row, "pdf_page": page["pdf_page"]})
                    pending_structure.clear()
                    continue

                finalize()
                unit_id = f"UU-1-2023:pasal-{label.lower()}"
                current = {
                    "run_id": run_id,
                    "unit_id": unit_id,
                    "law_id": page["law_id"],
                    "article_label": label,
                    "article_number_candidate": int(label) if label.isdigit() else None,
                    "heading_line_id": row["line_id"],
                    "heading_raw": text,
                    "heading_pdf_page": page["pdf_page"],
                    "heading_bbox": row["bbox"],
                    "pdf_pages": [],
                    "source_sha256": page["source_sha256"],
                    "source_url": "https://peraturan.bpk.go.id/Details/234935/uu-no-1-tahun-2023",
                    "structural_context": pending_structure,
                    "anomaly_tags": [],
                    "_body_lines": [],
                    "_layout_excluded_lines": [],
                    "_boundary_cues": [],
                }
                pending_structure = []
                all_root_labels.append({"label": label, "unit_id": unit_id, "pdf_page": page["pdf_page"], "line_id": row["line_id"]})
                continue

            if pending_structure:
                looks_like_title = centered_heading_candidate(row, page)
                relaxed_title_context = any(
                    item.get("kind") in {"book", "chapter", "section", "paragraph_group"}
                    for item in pending_structure
                ) or any(item.get("kind") == "heading_title_candidate" for item in pending_structure)
                if not looks_like_title and relaxed_title_context:
                    # Explicit structure markers provide enough context for wide,
                    # wrapped, punctuated headings; unanchored text never gets this relaxation.
                    looks_like_title = centered_text_shape(
                        row, page, allow_punctuation=True,
                        max_width=0.98, center_tolerance=0.12,
                    )
                if looks_like_title:
                    pending_structure.append({
                        "line_id": row["line_id"], "pdf_page": page["pdf_page"],
                        "bbox": row["bbox"], "text": text, "kind": "heading_title_candidate",
                        "source_order": row["source_order"], "visual_order": row["visual_order"],
                    })
                    continue
                # A non-centered line between a structure marker and next article makes
                # the boundary uncertain. Keep it in the preceding body candidate.
                if current:
                    current["anomaly_tags"].append("structure_heading_interrupted_before_next_article")
                    for pending in pending_structure:
                        current["_body_lines"].append({**pending, "pdf_page": pending["pdf_page"]})
                    current["_body_lines"].append({**row, "pdf_page": page["pdf_page"]})
                    anomalies.append({
                        "run_id": run_id, "anomaly_id": f"interrupted-structure:{row['line_id']}",
                        "anomaly_type": "structure_heading_interrupted_before_article",
                        "unit_id": current["unit_id"], "law_id": page["law_id"],
                        "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                        "bbox": row["bbox"], "raw_text": text,
                        "pending_structure": pending_structure,
                        "disposition": "kept_in_preceding_body_for_review",
                    })
                    pending_structure = []
                    continue
                anomalies.append({
                    "run_id": run_id, "anomaly_id": f"orphan-structure:{row['line_id']}",
                    "anomaly_type": "orphan_structure_heading",
                    "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                    "line_id": row["line_id"], "bbox": row["bbox"],
                    "raw_text": text, "pending_structure": pending_structure,
                    "disposition": "unassigned_review_required",
                })
                pending_structure = []

            if centered_heading_candidate(row, page):
                if current:
                    # A centered line inside a live article may be a citation or
                    # wrapped list text. Keep it in body unless an explicit
                    # structure marker anchors it as a heading.
                    current["_body_lines"].append({**row, "pdf_page": page["pdf_page"]})
                    current["anomaly_tags"].append("unanchored_centered_line_candidate")
                    anomalies.append({
                        "run_id": run_id, "anomaly_id": f"unanchored-centered:{row['line_id']}",
                        "anomaly_type": "unanchored_centered_line_in_article_body",
                        "unit_id": current["unit_id"], "law_id": page["law_id"],
                        "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                        "bbox": row["bbox"], "raw_text": text,
                        "disposition": "retained_in_body; not_reclassified_as_heading_without_structure_anchor",
                    })
                else:
                    document_matter.append({
                        "run_id": run_id, "law_id": page["law_id"],
                        "pdf_page": page["pdf_page"], "line_id": row["line_id"],
                        "bbox": row["bbox"], "raw_text": text,
                        "matter_role": "unassigned_front_matter_centered_text",
                        "source_sha256": page["source_sha256"],
                    })
                    anomalies.append({
                        "run_id": run_id, "anomaly_id": f"front-centered:{row['line_id']}",
                        "anomaly_type": "unassigned_centered_text_outside_article",
                        "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                        "line_id": row["line_id"], "bbox": row["bbox"],
                        "raw_text": text,
                        "disposition": "kept_outside_article; source_review_required",
                    })
                continue

            if current:
                current["_body_lines"].append({**row, "pdf_page": page["pdf_page"]})

    finalize()
    for pending in pending_structure:
        anomalies.append({
            "run_id": run_id, "anomaly_id": f"unassigned-structure:{pending['line_id']}",
            "anomaly_type": "unassigned_structure_heading",
            "law_id": "UU-1-2023", "pdf_page": pending["pdf_page"],
            "line_id": pending["line_id"], "bbox": pending["bbox"],
            "raw_text": pending["text"], "disposition": "review_required",
        })

    counts = Counter(x["label"] for x in all_root_labels)
    duplicates = {label: count for label, count in counts.items() if count > 1}
    numeric_labels = sorted(int(label) for label in counts if label.isdigit())
    missing = [str(n) for n in range(1, 625) if str(n) not in counts]
    if duplicates:
        anomalies.append({"run_id": run_id, "anomaly_id": "coverage:duplicate-labels",
                          "anomaly_type": "duplicate_article_labels", "labels": duplicates})
    if missing:
        anomalies.append({"run_id": run_id, "anomaly_id": "coverage:missing-numeric-labels",
                          "anomaly_type": "missing_article_labels_1_to_624",
                          "missing_labels": missing})
    for left, right in zip(numeric_labels, numeric_labels[1:]):
        if right != left + 1:
            anomalies.append({
                "run_id": run_id, "anomaly_id": f"sequence:{left}:{right}",
                "anomaly_type": "article_sequence_gap",
                "previous_numeric_label": left, "next_numeric_label": right,
            })
    return article_rows, anomalies, all_root_labels, duplicates, missing, document_matter


def legacy_leak_report(page_records, run_id: str):
    # Kept as a hook so each run's structural queue remains explicit.
    return []


def main():
    parser = argparse.ArgumentParser(description="Extract layout-preserving pages and flag structural risks.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--run-id", required=True)
    parser.add_argument(
        "--reuse-page-layout-run",
        help="Use the immutable page_layout.jsonl from an earlier extraction run",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    manifest_path = root / "source_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sources = {item["id"]: item for item in manifest["sources"]}

    local_package = root / "plan/tools/python"
    if local_package.exists():
        sys.path.insert(0, str(local_package))
    import pymupdf

    run_id = args.run_id
    audit_dir = root / "archive/experiments/extraction_v2/audit" / run_id
    data_dir = root / "archive/experiments/extraction_v2/data" / run_id
    if audit_dir.exists() or data_dir.exists():
        raise SystemExit(f"Run ID already exists; refusing overwrite: {run_id}")

    expected_total = sum(item["pdf_pages"] for item in sources.values())
    checked = []
    for law_id, source in sources.items():
        path = root / source["local_path"]
        actual = sha256_file(path)
        if actual != source["sha256"]:
            raise SystemExit(f"Source hash mismatch: {law_id}: {actual}")
        checked.append({"law_id": law_id, "pdf_path": source["local_path"],
                        "sha256": actual, "expected_pages": source["pdf_pages"]})

    audit_dir.mkdir(parents=True)
    data_dir.mkdir(parents=True)
    script_hash = sha256_file(Path(__file__).resolve())
    run_manifest = {
        "run_id": run_id,
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "in_progress",
        "python_version": platform.python_version(),
        "python_executable": sys.executable,
        "pymupdf_version": pymupdf.__version__,
        "script_sha256": script_hash,
        "source_manifest_sha256": sha256_file(manifest_path),
        "sources": checked,
        "expected_pages": expected_total,
        "input_legacy_articles_sha256": sha256_file(root / "data/candidates/kuhp_2023_articles.jsonl"),
        "status_promotion_performed": False,
        "ocr_performed": False,
        "llm_used": False,
        "no_legacy_files_modified": True,
        "page_layout_reused_from_run_id": args.reuse_page_layout_run,
    }
    write_json(audit_dir / "run_manifest.json", run_manifest)

    all_page_records = []
    page_count_by_law = {}
    if args.reuse_page_layout_run:
        input_run = args.reuse_page_layout_run
        input_data_dir = root / "archive/experiments/extraction_v2/data" / input_run
        input_audit_dir = root / "archive/experiments/extraction_v2/audit" / input_run
        page_path = input_data_dir / "page_layout.jsonl"
        input_summary_path = input_audit_dir / "summary.json"
        input_manifest_path = input_audit_dir / "run_manifest.json"
        if not page_path.is_file() or not input_summary_path.is_file() or not input_manifest_path.is_file():
            raise SystemExit(f"Reusable page-layout run is incomplete: {input_run}")
        input_summary = json.loads(input_summary_path.read_text(encoding="utf-8"))
        input_manifest = json.loads(input_manifest_path.read_text(encoding="utf-8"))
        page_layout_sha = sha256_file(page_path)
        if page_layout_sha != input_summary.get("page_layout_sha256"):
            raise SystemExit("Reusable page-layout SHA-256 differs from its summary")
        input_sources = {item["law_id"]: item["sha256"] for item in input_manifest.get("sources", [])}
        if any(input_sources.get(item["law_id"]) != item["sha256"] for item in checked):
            raise SystemExit("Reusable page layout was produced from different source PDFs")
        for line_number, line in enumerate(page_path.open(encoding="utf-8"), 1):
            if not line.strip():
                continue
            record = json.loads(line)
            record_hash = record.get("record_sha256")
            bare_record = dict(record)
            bare_record.pop("record_sha256", None)
            if not record_hash or canonical_hash(bare_record) != record_hash:
                raise SystemExit(f"Invalid page record hash at layout line {line_number}")
            all_page_records.append(record)
            page_count_by_law[record["law_id"]] = page_count_by_law.get(record["law_id"], 0) + 1
        if sum(page_count_by_law.values()) != expected_total:
            raise SystemExit(f"Reusable page-layout page count mismatch: {page_count_by_law}")
        print(f"Reused immutable page layout {input_run}: {len(all_page_records)}/{expected_total} pages", flush=True)
    else:
        page_path = data_dir / "page_layout.jsonl"
        with page_path.open("w", encoding="utf-8", newline="\n") as stream:
            for law_id, source in sources.items():
                pdf_path = root / source["local_path"]
                count = 0
                for page_record in extract_layout(pymupdf, law_id, source, pdf_path):
                    all_page_records.append(page_record)
                    stream.write(json.dumps(page_record, ensure_ascii=False, separators=(",", ":")) + "\n")
                    count += 1
                    if count % 25 == 0 or count == source["pdf_pages"]:
                        print(f"Extracted {law_id}: {count}/{source['pdf_pages']} pages", flush=True)
                page_count_by_law[law_id] = count
                stream.flush()
        page_layout_sha = sha256_file(page_path)

    if sum(page_count_by_law.values()) != expected_total:
        raise RuntimeError(f"Extracted page count mismatch: {page_count_by_law}")

    articles, anomalies, roots, duplicates, missing, document_matter = article_candidates(all_page_records, run_id)
    legacy_rows, legacy_hash = extract_legacy_leaks(root, run_id)
    write_jsonl(data_dir / "article_candidates.jsonl", articles)
    write_jsonl(data_dir / "legacy_heading_leaks.jsonl", legacy_rows)
    write_jsonl(data_dir / "document_matter.jsonl", document_matter)

    anomaly_rows = list(anomalies)
    centered_context_count = 0
    for unit in articles:
        for context in unit["structural_context"]:
            if context.get("kind") == "centered_transition_candidate":
                centered_context_count += 1
                anomaly_rows.append({
                    "run_id": run_id,
                    "anomaly_id": f"centered-heading:{context['line_id']}",
                    "anomaly_type": "centered_heading_context_candidate",
                    "unit_id": unit["unit_id"], "law_id": unit["law_id"],
                    "pdf_page": context["pdf_page"], "line_id": context["line_id"],
                    "bbox": context["bbox"], "raw_text": context["text"],
                    "disposition": "separated_from_preceding_article; source_confirmation_required",
                })
    legacy_counts = Counter()
    for row in legacy_rows:
        legacy_counts["units_with_heading_like_lines"] += 1
        for hit in row["heading_line_hits"]:
            legacy_counts["heading_like_lines"] += 1
            anomaly_rows.append({
                "run_id": run_id, "anomaly_id": f"legacy-heading:{row['unit_id']}:{hit['line_number']}",
                "anomaly_type": "legacy_structural_heading_in_article_candidate",
                "unit_id": row["unit_id"], "pdf_pages": row["pdf_pages"],
                "line_number_legacy_text": hit["line_number"], "raw_text": hit["text"],
                "legacy_input_sha256": legacy_hash, "triage_status": "candidate_unverified",
            })
    page_order_flags = []
    for page in all_page_records:
        if norm_space(page["text_source_order"]) != norm_space(page["text_visual_order"]):
            page_order_flags.append({
                "run_id": run_id, "anomaly_id": f"order:{page['law_id']}:p{page['pdf_page']:03d}",
                "anomaly_type": "pdf_object_order_differs_from_visual_order",
                "law_id": page["law_id"], "pdf_page": page["pdf_page"],
                "source_order_text_sha256": page["source_order_text_sha256"],
                "visual_order_text_sha256": page["visual_order_text_sha256"],
                "disposition": "requires_layout_review",
            })
    anomaly_rows.extend(page_order_flags)
    write_jsonl(audit_dir / "anomaly_queue.jsonl", anomaly_rows)
    write_jsonl(audit_dir / "source_reviews.jsonl", [])

    article_labels = [row["article_label"] for row in articles]
    summary = {
        "run_id": run_id,
        "status": "diagnostic_complete_no_status_promotion",
        "source_pages_expected": expected_total,
        "source_pages_extracted": sum(page_count_by_law.values()),
        "page_count_by_law": page_count_by_law,
        "page_order_anomalies": len(page_order_flags),
        "article_candidates": len(articles),
        "article_root_labels_first_last": [article_labels[0], article_labels[-1]] if article_labels else [],
        "article_root_label_duplicates": duplicates,
        "article_root_labels_missing_1_to_624": missing,
        "legacy_article_candidates_with_heading_like_lines": len(legacy_rows),
        "legacy_heading_like_line_count": sum(len(row["heading_line_hits"]) for row in legacy_rows),
        "document_matter_records": len(document_matter),
        "document_postamble_lines": sum(
            1 for item in document_matter
            if str(item.get("matter_role", "")).startswith("document_postamble")
        ),
        "centered_heading_context_candidates": centered_context_count,
        "new_pipeline_anomalies": len(anomaly_rows) - sum(len(row["heading_line_hits"]) for row in legacy_rows),
        "anomalies_total": len(anomaly_rows),
        "source_reviews_registered": 0,
        "verified_source_promotions": 0,
        "machine_agreement_promotions": 0,
        "rag_acceptance": "NOT_PASSED",
        "notes": [
            "Page layout is raw PyMuPDF text-layer evidence, not source-verified legal text.",
            "Legacy heading-like rows are automated candidates; only independently source-checked records may be called verified.",
            "All V2 article candidates remain needs_review; no old status was inherited.",
        ],
        "legacy_input_sha256": legacy_hash,
        "page_layout_sha256": page_layout_sha,
        "page_layout_artifact": str(page_path.relative_to(root)).replace("\\", "/"),
        "article_candidates_sha256": sha256_file(data_dir / "article_candidates.jsonl"),
        "legacy_heading_leaks_sha256": sha256_file(data_dir / "legacy_heading_leaks.jsonl"),
        "document_matter_sha256": sha256_file(data_dir / "document_matter.jsonl"),
        "anomaly_queue_sha256": sha256_file(audit_dir / "anomaly_queue.jsonl"),
    }
    write_json(audit_dir / "summary.json", summary)
    run_manifest.update({
        "status": "diagnostic_complete_no_status_promotion",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "page_count_by_law": page_count_by_law,
        "page_layout_sha256": summary["page_layout_sha256"],
        "page_layout_artifact": summary["page_layout_artifact"],
        "article_candidates_sha256": summary["article_candidates_sha256"],
        "anomaly_queue_sha256": summary["anomaly_queue_sha256"],
    })
    write_json(audit_dir / "run_manifest.json", run_manifest)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
