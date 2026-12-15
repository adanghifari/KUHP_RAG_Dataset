#!/usr/bin/env python3
"""Retract an incorrectly promoted source-review status while preserving history.

The original source-review record is immutable. This operation restores the
pre-review curated text/status/scope from its linked evidence and appends a
separate retraction event, normally because a pre-existing scope hold still
requires versioned recuration.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def write_jsonl_atomic(path: Path, rows: list[dict[str, Any]]) -> None:
    payload = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + chr(10) for row in rows)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(payload, encoding="utf-8")
    temporary.replace(path)

def apply(root: Path, request_path: Path) -> dict[str, Any]:
    root = root.resolve()
    request = read_json(request_path.resolve())
    now = request.get("retracted_at") or datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")
    source_review_path = root / "audit/full_corpus_v1/source_reviews.jsonl"
    retraction_path = root / "audit/full_corpus_v1/source_review_retractions.jsonl"
    if not source_review_path.exists():
        raise ValueError("source_reviews.jsonl is missing")
    existing_retractions = read_jsonl(retraction_path)
    existing_ids = {row.get("unit_id") for row in existing_retractions}
    if len(existing_ids) != len(existing_retractions):
        raise ValueError("Duplicate unit IDs in source_review_retractions.jsonl")

    reviews = read_jsonl(source_review_path)
    review_by_id = {row.get("unit_id"): row for row in reviews}
    if len(review_by_id) != len(reviews):
        raise ValueError("Duplicate unit IDs in source_reviews.jsonl")
    scope = read_json(root / "audit/automation_v2/scope_manifest.json")
    scope_by_id = {row["unit_id"]: row for row in scope["targets"]}
    holds = read_jsonl(root / "audit/full_corpus_v1/source_review_holds.jsonl")
    hold_by_id = {row.get("unit_id"): row for row in holds}
    corrections = read_jsonl(root / "audit/corrections.jsonl")
    batch_dir = root / "audit/full_corpus_v1/source_review_batches"

    ledger_cache: dict[str, list[dict[str, Any]]] = {}
    new_events: list[dict[str, Any]] = []
    restored: list[str] = []
    for item in request["items"]:
        unit_id = item["unit_id"]
        if unit_id in existing_ids or unit_id in restored:
            raise ValueError(f"Already retracted or duplicate request item: {unit_id}")
        review = review_by_id.get(unit_id)
        target = scope_by_id.get(unit_id)
        hold = hold_by_id.get(unit_id)
        if not review or not target or not hold:
            raise ValueError(f"Missing source review, frozen target, or active hold: {unit_id}")
        batch_matches = []
        for batch_path in batch_dir.glob("*.json"):
            batch = read_json(batch_path)
            if batch.get("batch_id") == review.get("batch_id") and sha256_bytes(batch_path.read_bytes()) == review.get("batch_sha256"):
                batch_matches.append((batch_path, batch))
        if len(batch_matches) != 1:
            raise ValueError(f"Expected one immutable registered batch for {unit_id}, found {len(batch_matches)}")
        batch_path, batch = batch_matches[0]
        batch_item_matches = [row for row in batch.get("reviews", []) if row.get("unit_id") == unit_id]
        if len(batch_item_matches) != 1:
            raise ValueError(f"Expected one batch review row for {unit_id}, found {len(batch_item_matches)}")
        batch_item = batch_item_matches[0]

        ledger_path = batch_item["ledger_path"]
        ledger_cache.setdefault(ledger_path, read_jsonl(root / ledger_path))
        id_field = batch_item["id_field"]
        matches = [row for row in ledger_cache[ledger_path] if row.get(id_field) == unit_id]
        if len(matches) != 1:
            raise ValueError(f"Expected one curated ledger row for {unit_id}, found {len(matches)}")
        ledger_row = matches[0]
        text_field = batch_item["text_field"]
        status_field = batch_item["status_field"]
        if review.get("review_status") != "verified_source" or review.get("previous_review_status") != "needs_review":
            raise ValueError(f"Unexpected source-review status for {unit_id}")
        if ledger_row.get(status_field) != "verified_source":
            raise ValueError(f"Current curated status is not verified_source for {unit_id}")
        if ledger_row.get(text_field) != review.get("verified_text"):
            raise ValueError(f"Current curated text differs from registered review for {unit_id}")
        if ledger_row.get("source_spans") != review.get("verified_source_spans"):
            raise ValueError(f"Current source spans differ from registered review for {unit_id}")
        if ledger_row.get("pdf_pages") != review.get("pdf_pages"):
            raise ValueError(f"Current PDF pages differ from registered review for {unit_id}")
        if hold.get("review_status") != "needs_review" or hold.get("disposition") != "hold_no_status_change" or hold.get("status_change_performed") is not False:
            raise ValueError(f"Referenced hold is not an active no-status-change hold for {unit_id}")
        if target.get("baseline_review_status") != "needs_review" or review.get("source_sha256") != target.get("source_sha256"):
            raise ValueError(f"Frozen baseline/source mismatch for {unit_id}")

        correction_matches = [
            row for row in corrections
            if row.get("unit_id") == unit_id
            and row.get("batch_sha256") == review.get("batch_sha256")
            and row.get("after") == review.get("verified_text")
        ]
        if len(correction_matches) != 1:
            raise ValueError(f"Expected one linked correction record for {unit_id}, found {len(correction_matches)}")
        correction = correction_matches[0]
        restored_text = review.get("previous_text", "")
        if not restored_text or sha256_text(restored_text) != review.get("before_text_sha256"):
            raise ValueError(f"Prior text/hash mismatch for {unit_id}")
        if correction.get("before") != restored_text:
            raise ValueError(f"Correction baseline text differs from source-review record for {unit_id}")
        restored_pages = correction.get("before_pdf_pages", [])
        restored_spans = review.get("before_source_spans", [])
        if not restored_pages or any(span.get("pdf_page") not in restored_pages for span in restored_spans):
            raise ValueError(f"Prior page/span evidence is invalid for {unit_id}")
        if hold.get("source_sha256") != target.get("source_sha256"):
            raise ValueError(f"Hold source hash differs from frozen scope for {unit_id}")

        event = {
            "retraction_id": f"source-review-retraction:{review['batch_id']}:{unit_id}",
            "unit_id": unit_id,
            "source_review_id": review["review_id"],
            "batch_id": review["batch_id"],
            "batch_sha256": review["batch_sha256"],
            "source_sha256": review["source_sha256"],
            "ledger_path": ledger_path,
            "id_field": id_field,
            "status_field": status_field,
            "text_field": text_field,
            "previous_review_status": "verified_source",
            "restored_review_status": "needs_review",
            "previous_verified_text_sha256": review["verified_text_sha256"],
            "restored_text_sha256": sha256_text(restored_text),
            "restored_text": restored_text,
            "previous_pdf_pages": review["pdf_pages"],
            "restored_pdf_pages": restored_pages,
            "previous_source_spans": review["verified_source_spans"],
            "restored_source_spans": restored_spans,
            "hold_disposition": hold["disposition"],
            "hold_reason": hold["reason"],
            "reason": item["reason"],
            "retracted_at": now,
            "reviewer": "OpenAI assistant (post-registration hold reconciliation)",
            "append_only": True,
            "restoration_performed": True,
        }
        ledger_row[text_field] = restored_text
        ledger_row[status_field] = "needs_review"
        ledger_row["pdf_pages"] = restored_pages
        ledger_row["source_spans"] = restored_spans
        new_events.append(event)
        restored.append(unit_id)

    # Write only after every requested item has passed its provenance checks.
    for relative, rows in ledger_cache.items():
        write_jsonl_atomic(root / relative, rows)
    write_jsonl_atomic(retraction_path, existing_retractions + new_events)
    return {
        "retracted_units": len(restored),
        "unit_ids": restored,
        "retraction_records": len(existing_retractions) + len(new_events),
        "status_restored_to_needs_review": True,
        "source_reviews_ledger_modified": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    result = apply(args.root, args.request if args.request.is_absolute() else args.root / args.request)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
