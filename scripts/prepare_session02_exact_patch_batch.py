#!/usr/bin/env python3
"""Prepare deterministic Sesi 2 visual-correction patches; never registers them."""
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
MIN_SOURCE_SPAN_TOKEN_MATCH = 0.90


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def prepare(args: argparse.Namespace) -> dict[str, Any]:
    root = args.root.resolve()
    draft = read_json(root / "audit/full_corpus_v1/drafts/session_02_review_draft.json")
    queue_ids = {row["unit_id"] for row in read_jsonl(root / "audit/full_corpus_v1/review_queue.jsonl")}
    scope = read_json(root / "audit/automation_v2/scope_manifest.json")
    scope_by_id = {row["unit_id"]: row for row in scope["targets"]}
    ledgers = {
        path: {row.get("unit_id"): row for row in read_jsonl(root / path)}
        for path in {row["input_record"] for row in scope["targets"]}
    }
    pages_by_law = {"UU-1-2023": {row["pdf_page"]: row.get("raw_text") or "" for row in read_jsonl(root / "data/pages/UU-1-2023.jsonl")}}
    existing = {row.get("unit_id") for row in read_jsonl(root / "audit/full_corpus_v1/source_reviews.jsonl")}
    exclusions: Counter[str] = Counter()
    excluded_ids: dict[str, list[str]] = {}
    reviews: list[dict[str, Any]] = []
    images: dict[int, dict[str, Any]] = {}

    for row in draft.get("reviews", []):
        uid = row["unit_id"]
        if uid not in queue_ids:
            continue
        reason = None
        target = scope_by_id.get(uid)
        if uid in existing:
            reason = "already_registered"
        elif not target or target.get("input_record") != row.get("ledger_path"):
            reason = "scope_ledger_mismatch"
        elif row.get("review_result") != "proposed_correction":
            reason = "not_a_visual_correction_draft"
        elif not row.get("images") or not row.get("verified_source_spans"):
            reason = "missing_source_evidence"
        else:
            ledger = ledgers.get(row["ledger_path"], {}).get(uid)
            before = row.get("current_text_before") or ""
            if not ledger or ledger.get(row["status_field"]) != "needs_review":
                reason = "stale_status"
            elif sha256_text(ledger.get(row["text_field"]) or "") != row.get("expected_before_text_sha256") or sha256_text(before) != row.get("expected_before_text_sha256"):
                reason = "stale_before_text"
            elif target.get("source_sha256") != draft.get("metadata", {}).get("source_sha256") and draft.get("metadata", {}).get("source_sha256"):
                reason = "source_hash_mismatch"
            elif not row.get("verified_pdf_pages") or not set(row["verified_pdf_pages"]).issubset(set(target.get("pdf_pages") or [])):
                reason = "page_scope_mismatch"
            elif set(span.get("pdf_page") for span in row["verified_source_spans"]) != set(row["verified_pdf_pages"]):
                reason = "span_pages_mismatch"
            elif set(row.get("image_pages") or []) != set(row["verified_pdf_pages"]):
                reason = "image_pages_mismatch"
            else:
                patches = [item for item in row.get("corrections", []) if item.get("field") == "text"]
                other_fields = {item.get("field") for item in row.get("corrections", [])} - {"text", "pdf_pages"}
                final = before
                if not patches or other_fields:
                    reason = "nonliteral_or_structural_correction"
                else:
                    for patch in patches:
                        old, new = patch.get("before"), patch.get("after")
                        if not isinstance(old, str) or not isinstance(new, str) or not old or new == "remove" or old not in final or final.count(old) != 1:
                            reason = "patch_not_unique_literal"
                            break
                        final = final.replace(old, new, 1)
                if reason is None:
                    spans_text = " ".join(
                        " ".join(pages_by_law.get(row["law_id"], {}).get(span["pdf_page"], "").splitlines()[span["line_start"] - 1:span["line_end"]])
                        for span in row["verified_source_spans"]
                    )
                    expected_pages = row["verified_pdf_pages"]
                    for span in row["verified_source_spans"]:
                        lines = pages_by_law.get(row["law_id"], {}).get(span["pdf_page"], "").splitlines()
                        if not lines or span["line_start"] < 1 or span["line_end"] > len(lines):
                            reason = "span_out_of_bounds"
                            break
                    final_tokens = TOKEN_RE.findall(final.lower())
                    source_tokens = TOKEN_RE.findall(spans_text.lower())
                    if reason is None:
                        if not final_tokens or not source_tokens:
                            reason = "empty_text_or_span"
                        else:
                            match_ratio = sum(block.size for block in SequenceMatcher(None, final_tokens, source_tokens, autojunk=False).get_matching_blocks()) / len(final_tokens)
                            if match_ratio < MIN_SOURCE_SPAN_TOKEN_MATCH:
                                reason = "source_span_text_match_below_threshold"
                    image_refs: dict[int, dict[str, Any]] = {}
                    if reason is None:
                        for image in row.get("images", []):
                            if image.get("pdf_page") not in expected_pages:
                                continue
                            image_path = root / image["image_path"]
                            if not image_path.exists() or sha256_bytes(image_path.read_bytes()) != image.get("image_sha256"):
                                reason = "image_hash_mismatch"
                                break
                            image_refs[image["pdf_page"]] = {"pdf_page": image["pdf_page"], "image_path": image["image_path"], "image_sha256": image["image_sha256"]}
                        if reason is None and set(image_refs) != set(expected_pages):
                            reason = "missing_image_page"
                    if reason is None:
                        images.update(image_refs)
                        notes = "; ".join(f"{patch['before']} -> {patch['after']}" for patch in patches)
                        reviews.append({
                            "unit_id": uid,
                            "ledger_path": target["input_record"],
                            "id_field": row["id_field"],
                            "status_field": row["status_field"],
                            "text_field": row["text_field"],
                            "expected_scope_pdf_pages": target["pdf_pages"],
                            "expected_before_text_sha256": row["expected_before_text_sha256"],
                            "verified_pdf_pages": expected_pages,
                            "image_pages": expected_pages,
                            "verified_source_spans": row["verified_source_spans"],
                            "verified_text": final,
                            "finding": f"Prior Sesi 2 single-pass visual review recorded explicit text correction(s): {notes}. The exact, unique corrections were applied to the reviewed baseline text; the resulting text matches the cited PDF span at token ratio {match_ratio:.3f}. Image hashes, scope, and span pages were checked. No independent second review was performed."
                        })
        if reason:
            exclusions[reason] += 1
            excluded_ids.setdefault(reason, []).append(uid)

    if not reviews:
        raise ValueError(f"No eligible rows; exclusions={dict(exclusions)}")
    batch = {
        "batch_id": args.batch_id,
        "reviewed_at": args.reviewed_at,
        "review_method": "The archived Sesi 2 draft documents single-pass visual comparison with rendered 200 dpi PDF images and records explicit visual correction patches. This batch applies only literal, unique text patches to those visually reviewed baselines, then checks source spans and image hashes. Ambiguous, structural, placeholder, and non-literal operations are excluded. No blind re-transcription or independent second review was performed; no legal-effect review was performed.",
        "source_pdf": "sources/UU Nomor 1 Tahun 2023.pdf",
        "source_sha256": next(item["sha256"] for item in read_json(root / "source_manifest.json")["sources"] if item["id"] == "UU-1-2023"),
        "queue_snapshot": args.queue_snapshot,
        "images": [images[page] for page in sorted(images)],
        "reviews": reviews,
    }
    out = args.output if args.output.is_absolute() else root / args.output
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {"batch_path": str(out), "rows": len(reviews), "images": len(images), "excluded_by_reason": dict(exclusions), "excluded_ids": excluded_ids, "sha256": sha256_bytes(out.read_bytes())}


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
