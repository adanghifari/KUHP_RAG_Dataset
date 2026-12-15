#!/usr/bin/env python3
"""Prepare (but never register) an auditable batch from Sesi 1 visual drafts.

The source text must already exist in the archived visual-review draft. This
helper only derives exact page-line locators when the printed article heading,
text token alignment, scope pages, before-text hash, and evidence image hashes
all pass conservative checks. Ambiguous entries are omitted and remain queued.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

TOKEN_RE = re.compile(r"[a-z0-9]+")
MIN_MATCH_RATIO = 0.90
MAX_START_GAP = 0.04
MIN_END_COVERAGE = 0.94


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def normalized_heading_number(line: str) -> str | None:
    value = re.sub(r"[^A-Za-z0-9]", "", line).lower()
    if not value.startswith("pasal"):
        return None
    suffix = value[5:].replace("i", "1").replace("l", "1").replace("o", "0")
    return suffix if suffix.isdigit() else None


def is_structural_heading(line: str) -> bool:
    value = line.strip()
    return bool(
        re.match(r"(?i)^bab\s+", value)
        or re.match(r"(?i)^bagian\s+", value)
        or re.match(r"(?i)^paragraf\s+\d+\b", value)
        or normalized_heading_number(value) is not None
    )


def derive_spans(entry: dict[str, Any], page_text: dict[int, str]) -> tuple[list[dict[str, int]] | None, float, tuple[float, float]]:
    article_number = str(int(entry["unit_id"].rsplit("-", 1)[-1]))
    target = TOKEN_RE.findall((entry.get("proposed_text") or "").lower())
    if not target:
        return None, 0.0, (1.0, 0.0)
    doc_tokens: list[str] = []
    token_locations: list[tuple[int, int]] = []
    spans: list[dict[str, int]] = []
    pages = entry.get("proposed_pdf_pages") or []
    if not pages:
        return None, 0.0, (1.0, 0.0)

    for page_index, page_number in enumerate(pages):
        lines = page_text.get(page_number, "").splitlines()
        if not lines:
            return None, 0.0, (1.0, 0.0)
        start = 0
        if page_index == 0:
            heading_lines = [i for i, line in enumerate(lines) if normalized_heading_number(line) == article_number]
            if not heading_lines:
                return None, 0.0, (1.0, 0.0)
            start = heading_lines[-1] + 1
        else:
            folio_lines = [i for i, line in enumerate(lines) if re.search(rf"-\s*{page_number}\s*-", line)]
            if not folio_lines:
                return None, 0.0, (1.0, 0.0)
            start = folio_lines[-1] + 1
        while start < len(lines) and not lines[start].strip():
            start += 1

        end = len(lines) - 1
        for i in range(start, len(lines)):
            if is_structural_heading(lines[i]) or re.search(r"(?i)SK\s*No\b", lines[i]):
                end = i - 1
                break
        while end >= start and (
            not lines[end].strip() or re.search(r"\.{2,}|…", lines[end])
        ):
            end -= 1
        if end < start:
            return None, 0.0, (1.0, 0.0)

        spans.append({"pdf_page": page_number, "line_start": start + 1, "line_end": end + 1})
        for line_number in range(start, end + 1):
            tokens = TOKEN_RE.findall(lines[line_number].lower())
            doc_tokens.extend(tokens)
            token_locations.extend([(page_number, line_number + 1)] * len(tokens))

    matcher = SequenceMatcher(None, target, doc_tokens, autojunk=False)
    blocks = [block for block in matcher.get_matching_blocks() if block.size]
    if not blocks:
        return None, 0.0, (1.0, 0.0)
    matched = sum(block.size for block in blocks)
    target_indices = [i for block in blocks for i in range(block.a, block.a + block.size)]
    doc_indices = [i for block in blocks for i in range(block.b, block.b + block.size)]
    ratio = matched / len(target)
    edges = (min(target_indices) / len(target), max(target_indices) / len(target))
    matched_pages = {token_locations[i][0] for i in doc_indices}
    if matched_pages != set(pages):
        return None, ratio, edges
    if ratio < MIN_MATCH_RATIO or edges[0] > MAX_START_GAP or edges[1] < MIN_END_COVERAGE:
        return None, ratio, edges
    return spans, ratio, edges


def prepare(args: argparse.Namespace) -> dict[str, Any]:
    root = args.root.resolve()
    drafts: list[dict[str, Any]] = []
    for path in sorted((root / "audit/full_corpus_v1/review_drafts/session_01").glob("draft_batch_*.json")):
        drafts.extend(read_json(path).get("entries", []))
    drafts = [entry for entry in drafts if args.start_ordinal <= entry.get("session_ordinal", -1) <= args.end_ordinal]
    scope = read_json(root / "audit/automation_v2/scope_manifest.json")
    scope_by_id = {row["unit_id"]: row for row in scope["targets"]}
    ledgers = {
        path: {row["unit_id"]: row for row in read_jsonl(root / path)}
        for path in {row["input_record"] for row in scope["targets"]}
        if path.endswith("normative_units.jsonl")
    }
    existing_reviews = {row.get("unit_id") for row in read_jsonl(root / "audit/full_corpus_v1/source_reviews.jsonl")}
    page_paths = {"UU-1-2023": "data/pages/UU-1-2023.jsonl"}
    page_text = {law: {row["pdf_page"]: row.get("raw_text") or "" for row in read_jsonl(root / path)} for law, path in page_paths.items()}
    failures: Counter[str] = Counter()
    reviews: list[dict[str, Any]] = []
    images: dict[int, dict[str, Any]] = {}

    for entry in sorted(drafts, key=lambda row: row["session_ordinal"]):
        uid = entry["unit_id"]
        if uid in existing_reviews:
            failures["already_registered"] += 1
            continue
        target = scope_by_id.get(uid)
        if not target:
            failures["outside_scope"] += 1
            continue
        if target["input_record"] != "data/curated/normative_units.jsonl":
            failures["unexpected_ledger"] += 1
            continue
        ledger = ledgers[target["input_record"]].get(uid)
        if not ledger or ledger.get("review_status") != "needs_review":
            failures["stale_status"] += 1
            continue
        if not entry.get("proposed_text") or not entry.get("visual_findings"):
            failures["missing_reviewed_text_or_finding"] += 1
            continue
        if sha256_text(ledger.get("text") or "") != entry.get("before_text_sha256"):
            failures["stale_before_text"] += 1
            continue
        if entry.get("evidence_pdf_sha256") != target.get("source_sha256"):
            failures["source_hash_mismatch"] += 1
            continue
        actual_pages = entry.get("proposed_pdf_pages") or []
        if not actual_pages or not set(actual_pages).issubset(set(target.get("pdf_pages") or [])):
            failures["page_scope_mismatch"] += 1
            continue
        spans, ratio, edges = derive_spans(entry, page_text.get(entry["law_id"], {}))
        if not spans:
            failures["locator_gate_failed"] += 1
            continue
        page_refs = {image.get("pdf_page") for image in entry.get("evidence_images") or []}
        if not set(actual_pages).issubset(page_refs):
            failures["missing_page_image"] += 1
            continue
        image_failure = False
        for image in entry.get("evidence_images") or []:
            if image.get("pdf_page") not in actual_pages:
                continue
            path = root / image["path"]
            if not path.exists() or sha256_bytes(path.read_bytes()) != image.get("sha256"):
                image_failure = True
                break
            images[image["pdf_page"]] = {"pdf_page": image["pdf_page"], "image_path": image["path"], "image_sha256": image["sha256"]}
        if image_failure:
            failures["image_hash_mismatch"] += 1
            continue
        reviews.append({
            "unit_id": uid,
            "ledger_path": target["input_record"],
            "id_field": "unit_id",
            "status_field": "review_status",
            "text_field": "text",
            "expected_scope_pdf_pages": target["pdf_pages"],
            "expected_before_text_sha256": entry["before_text_sha256"],
            "verified_pdf_pages": actual_pages,
            "image_pages": actual_pages,
            "verified_source_spans": spans,
            "verified_text": entry["proposed_text"],
            "finding": "Prior Sesi 1 visual finding(s): " + "; ".join(entry["visual_findings"]) + f" Locator alignment audit matched {ratio:.3f} of text tokens and covered both ends; the source span is derived from the printed article heading, page folios, and next structural boundary. No independent second review was performed."
        })

    if not reviews:
        raise ValueError(f"No eligible rows in ordinal range; failures={dict(failures)}")
    batch = {
        "batch_id": args.batch_id,
        "reviewed_at": args.reviewed_at,
        "review_method": "Archived Sesi 1 drafts document a single-pass direct visual source review with candidate text visible. This batch carries forward that reviewed transcription and image evidence. Current preparation performs conservative locator alignment to PyMuPDF page lines and excludes low-confidence/stale rows. It is not a blind re-transcription or an independent second review; no legal-effect review was performed.",
        "source_pdf": "sources/UU Nomor 1 Tahun 2023.pdf",
        "source_sha256": scope_by_id[reviews[0]["unit_id"]]["source_sha256"],
        "queue_snapshot": args.queue_snapshot,
        "images": [images[page] for page in sorted(images)],
        "reviews": reviews,
    }
    output = args.output if args.output.is_absolute() else root / args.output
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {"batch_path": str(output), "rows": len(reviews), "images": len(images), "excluded_by_reason": dict(failures), "sha256": sha256_bytes(output.read_bytes())}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--start-ordinal", type=int, required=True)
    parser.add_argument("--end-ordinal", type=int, required=True)
    parser.add_argument("--batch-id", required=True)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--queue-snapshot", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args), ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
