#!/usr/bin/env python3
"""Reconcile frozen full-corpus diagnostics against scope and curation ledgers.

This validator checks artifact integrity and count consistency. It does not
certify legal accuracy, infer corpus-wide OCR accuracy, or promote review
statuses. A failed acceptance gate is represented separately from audit
consistency.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any


RUN_ID = "2026-12-14_full-corpus-diagnostic-v1"
EXPECTED_CLASSES = {"critical_text", "ordinary_text", "machine_agreement", "missing_or_boundary"}
EXPECTED_SCOPE_BY_KIND = {"article": 624, "amendment_item": 55, "explanation": 1079}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{number}: invalid JSON: {error}") from error
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{number}: JSONL row must be an object")
            rows.append(value)
    return rows


def add(checks: list[dict[str, Any]], name: str, passed: bool, observed: Any, expected: Any = None) -> None:
    checks.append({"name": name, "status": "PASS" if passed else "FAIL", "observed": observed, "expected": expected})


def validate(root: Path) -> dict[str, Any]:
    root = root.resolve()
    checks: list[dict[str, Any]] = []
    run_dir = root / "audit" / "full_corpus_v1"
    scope_path = root / "audit" / "automation_v2" / "scope_manifest.json"
    state_path = root / "audit" / "automation_v2" / "execution_state.json"
    source_manifest_path = root / "source_manifest.json"
    run_manifest_path = run_dir / "run_manifest.json"
    metrics_path = run_dir / "metrics.json"
    scope = read_json(scope_path)
    state = read_json(state_path)
    source_manifest = read_json(source_manifest_path)
    run_manifest = read_json(run_manifest_path)
    metrics = read_json(metrics_path)

    scope_targets = scope["targets"]
    add(checks, "scope target count", len(scope_targets) == 1758, len(scope_targets), 1758)
    scope_kinds = Counter(target.get("unit_kind") for target in scope_targets)
    add(checks, "scope counts by kind", dict(scope_kinds) == EXPECTED_SCOPE_BY_KIND, dict(scope_kinds), EXPECTED_SCOPE_BY_KIND)
    add(checks, "scope manifest hash", sha256(scope_path) == run_manifest.get("scope_manifest_sha256"), sha256(scope_path), run_manifest.get("scope_manifest_sha256"))
    add(checks, "source manifest hash", sha256(source_manifest_path) == run_manifest.get("source_manifest_sha256"), sha256(source_manifest_path), run_manifest.get("source_manifest_sha256"))
    add(checks, "run identity", run_manifest.get("run_id") == RUN_ID == metrics.get("run_id"), {"manifest": run_manifest.get("run_id"), "metrics": metrics.get("run_id")}, RUN_ID)

    manifest_sources = {item["id"]: item for item in source_manifest["sources"]}
    pdf_hashes = {}
    for source_id, source in manifest_sources.items():
        pdf_path = root / source["local_path"]
        actual = sha256(pdf_path)
        pdf_hashes[source_id] = actual
        expected = source["sha256"]
        add(checks, f"source PDF hash: {source_id}", actual == expected == run_manifest.get("source_pdf_sha256", {}).get(source_id), actual, expected)
    add(checks, "source PDF hash verified count", run_manifest.get("source_pdf_hashes_verified") == 2, run_manifest.get("source_pdf_hashes_verified"), 2)

    ledgers: dict[str, dict[str, dict[str, Any]]] = {}
    ledger_paths = {
        "data/curated/normative_units.jsonl": ("unit_id",),
        "data/curated/amendments_2026.jsonl": ("item_id", "unit_id"),
        "data/curated/explanations.jsonl": ("unit_id",),
    }
    for relative, keys in ledger_paths.items():
        rows = read_jsonl(root / relative)
        index: dict[str, dict[str, Any]] = {}
        duplicate_ids: list[str] = []
        for row in rows:
            record_id = next((row.get(key) for key in keys if row.get(key)), None)
            if record_id is None:
                continue
            if record_id in index:
                duplicate_ids.append(record_id)
            index[record_id] = row
        add(checks, f"unique ledger IDs: {relative}", not duplicate_ids, duplicate_ids[:10], [])
        ledgers[relative] = index

    source_review_path = run_dir / "source_reviews.jsonl"
    source_reviews = read_jsonl(source_review_path) if source_review_path.exists() else []
    source_review_by_id = {review.get("unit_id"): review for review in source_reviews}
    duplicate_source_review_ids = len(source_review_by_id) != len(source_reviews)
    retraction_path = run_dir / "source_review_retractions.jsonl"
    source_retractions = read_jsonl(retraction_path) if retraction_path.exists() else []
    retraction_by_id = {event.get("unit_id"): event for event in source_retractions}
    duplicate_retraction_ids = len(retraction_by_id) != len(source_retractions)
    retracted_ids = set(retraction_by_id)
    active_source_reviews = [review for review in source_reviews if review.get("unit_id") not in retracted_ids]
    active_source_review_by_id = {review.get("unit_id"): review for review in active_source_reviews}
    source_review_issues: list[str] = []
    for review in source_reviews:
        unit_id = review.get("unit_id")
        target = next((item for item in scope_targets if item.get("unit_id") == unit_id), None)
        relative = target.get("input_record") if target else None
        ledger_row = ledgers.get(relative, {}).get(unit_id) if relative else None
        image_refs = review.get("images") or [{"image_path": review.get("image_path"),
                                               "image_sha256": review.get("image_sha256"),
                                               "pdf_page": (review.get("pdf_pages") or [None])[0]}]
        image_evidence_valid = bool(image_refs) and all(
            item.get("image_path") and (root / item["image_path"]).exists()
            and item.get("image_sha256") == sha256(root / item["image_path"])
            for item in image_refs)
        image_pages = {item.get("pdf_page") for item in image_refs}
        ledger_text = ledger_row.get("text", "")
        if relative and relative.endswith("amendments_2026.jsonl"):
            ledger_text = ledger_row.get("text_2026_candidate") or ledger_row.get("text_2026_verified") or ""
        if unit_id in retracted_ids:
            event = retraction_by_id[unit_id]
            text_field = event.get("text_field", "text")
            restored_text = event.get("restored_text", "")
            restored_hash = hashlib.sha256(restored_text.encode("utf-8")).hexdigest()
            ledger_text_matches_restoration = ledger_row is not None and ledger_row.get(text_field) == restored_text
            ledger_status_matches_restoration = ledger_row is not None and ledger_row.get(event.get("status_field", "review_status")) == "needs_review"
            evidence_text_valid = (
                review.get("verified_text_sha256") == hashlib.sha256(review.get("verified_text", "").encode("utf-8")).hexdigest()
                and review.get("before_text_sha256") == hashlib.sha256(review.get("previous_text", "").encode("utf-8")).hexdigest()
                and event.get("previous_verified_text_sha256") == review.get("verified_text_sha256")
                and event.get("restored_text_sha256") == restored_hash == review.get("before_text_sha256")
                and restored_text == review.get("previous_text")
            )
            evidence_valid = bool(
                target and ledger_row
                and review.get("review_status") == "verified_source"
                and review.get("previous_review_status") == target.get("baseline_review_status") == "needs_review"
                and review.get("source_sha256") == target.get("source_sha256") == pdf_hashes.get(target.get("law_id"))
                and review.get("scope_pdf_pages", review.get("pdf_pages")) == target.get("pdf_pages")
                and set(review.get("pdf_pages", [])).issubset(set(target.get("pdf_pages", [])))
                and event.get("source_review_id") == review.get("review_id")
                and event.get("batch_id") == review.get("batch_id")
                and event.get("batch_sha256") == review.get("batch_sha256")
                and event.get("source_sha256") == review.get("source_sha256")
                and event.get("restored_review_status") == "needs_review"
                and event.get("restoration_performed") is True
                and event.get("append_only") is True
                and event.get("restored_pdf_pages") == ledger_row.get("pdf_pages")
                and event.get("restored_source_spans") == ledger_row.get("source_spans")
                and ledger_text_matches_restoration and ledger_status_matches_restoration
                and evidence_text_valid and image_evidence_valid
                and set(review.get("pdf_pages", [])).issubset(image_pages)
            )
            if not evidence_valid:
                source_review_issues.append(str(unit_id))
        else:
            valid = bool(
                target and ledger_row
                and review.get("review_status") == "verified_source"
                and review.get("previous_review_status") == target.get("baseline_review_status") == "needs_review"
                and ledger_row.get("review_status") == "verified_source"
                and review.get("source_sha256") == target.get("source_sha256") == pdf_hashes.get(target.get("law_id"))
                and review.get("scope_pdf_pages", review.get("pdf_pages")) == target.get("pdf_pages")
                and set(review.get("pdf_pages", [])).issubset(set(target.get("pdf_pages", [])))
                and review.get("before_text_sha256") == hashlib.sha256(review.get("previous_text", "").encode("utf-8")).hexdigest()
                and review.get("verified_text") == ledger_text
                and review.get("verified_text_sha256") == hashlib.sha256(ledger_text.encode("utf-8")).hexdigest()
                and image_evidence_valid
                and set(review.get("pdf_pages", [])).issubset(image_pages)
            )
            if not valid:
                source_review_issues.append(str(unit_id))
    add(checks, "source-review evidence IDs unique", not duplicate_source_review_ids, len(source_reviews) - len(source_review_by_id), 0)
    add(checks, "source-review evidence matches PDF, image, and ledger text or valid retraction", not source_review_issues, source_review_issues, [])
    hold_path = run_dir / "source_review_holds.jsonl"
    source_holds = read_jsonl(hold_path) if hold_path.exists() else []
    hold_ids = [hold.get("unit_id") for hold in source_holds]
    hold_issues: list[str] = []
    scope_by_id = {target.get("unit_id"): target for target in scope_targets}
    for hold in source_holds:
        unit_id = hold.get("unit_id")
        target = scope_by_id.get(unit_id)
        relative = target.get("input_record") if target else None
        ledger_row = ledgers.get(relative, {}).get(unit_id) if relative else None
        hold_images = hold.get("images") or [{
            "image_path": hold.get("image_path"),
            "image_sha256": hold.get("image_sha256"),
            "pdf_page": (hold.get("evidence_pdf_pages") or [None])[0],
        }]
        image_ok = bool(hold_images) and all(
            item.get("image_path")
            and (root / item["image_path"]).is_file()
            and sha256(root / item["image_path"]) == item.get("image_sha256")
            for item in hold_images
        ) and {item.get("pdf_page") for item in hold_images} == set(hold.get("evidence_pdf_pages", []))
        context_images = hold.get("context_images", [])
        context_pages = hold.get("context_evidence_pdf_pages", [])
        context_image_ok = (
            not context_images and not context_pages
        ) or (
            bool(context_images)
            and all(
                item.get("image_path")
                and (root / item["image_path"]).is_file()
                and sha256(root / item["image_path"]) == item.get("image_sha256")
                for item in context_images
            )
            and {item.get("pdf_page") for item in context_images} == set(context_pages)
        )
        valid = bool(
            target and ledger_row
            and hold.get("review_status") == "needs_review"
            and ledger_row.get("review_status") == "needs_review"
            and hold.get("status_change_performed") is False
            and unit_id not in active_source_review_by_id
            and hold.get("law_id") == target.get("law_id")
            and hold.get("source_sha256") == target.get("source_sha256") == pdf_hashes.get(target.get("law_id"))
            and set(hold.get("evidence_pdf_pages", [])).issubset(set(target.get("pdf_pages", [])))
            and image_ok
            and context_image_ok
            and bool(hold.get("reason"))
            and hold.get("disposition") == "hold_no_status_change"
        )
        if not valid:
            hold_issues.append(str(unit_id))
    duplicate_hold_ids = len(hold_ids) != len(set(hold_ids))
    add(
        checks,
        "open source-review holds remain needs_review with valid evidence",
        not hold_issues and not duplicate_hold_ids,
        {"hold_ids": hold_ids, "issues": hold_issues, "duplicate_ids": duplicate_hold_ids},
        {"unique_hold_ids": len(hold_ids), "all_statuses_unchanged": True},
    )
    retraction_issues: list[str] = []
    seen_retraction_event_ids: set[str] = set()
    for event in source_retractions:
        unit_id = event.get("unit_id")
        review = source_review_by_id.get(unit_id)
        target = scope_by_id.get(unit_id)
        hold = next((item for item in source_holds if item.get("unit_id") == unit_id), None)
        ledger_row = ledgers.get(target.get("input_record"), {}).get(unit_id) if target else None
        event_id = event.get("retraction_id")
        if not event_id or event_id in seen_retraction_event_ids:
            retraction_issues.append(f"duplicate/missing retraction ID: {event_id}")
        seen_retraction_event_ids.add(event_id)
        try:
            datetime.fromisoformat(event.get("retracted_at", ""))
            timestamp_valid = True
        except (TypeError, ValueError):
            timestamp_valid = False
        text_field = event.get("text_field", "text")
        status_field = event.get("status_field", "review_status")
        restored_text = event.get("restored_text", "")
        restored_hash = hashlib.sha256(restored_text.encode("utf-8")).hexdigest()
        valid_event = bool(
            unit_id and review and target and hold and ledger_row
            and event.get("source_review_id") == review.get("review_id")
            and event.get("batch_id") == review.get("batch_id")
            and event.get("batch_sha256") == review.get("batch_sha256")
            and event.get("source_sha256") == review.get("source_sha256") == target.get("source_sha256")
            and review.get("review_status") == event.get("previous_review_status") == "verified_source"
            and event.get("restored_review_status") == "needs_review"
            and target.get("baseline_review_status") == "needs_review"
            and event.get("append_only") is True
            and event.get("restoration_performed") is True
            and event.get("previous_verified_text_sha256") == review.get("verified_text_sha256")
            and restored_text == review.get("previous_text")
            and event.get("restored_text_sha256") == restored_hash == review.get("before_text_sha256")
            and ledger_row.get(text_field) == restored_text
            and ledger_row.get(status_field) == "needs_review"
            and ledger_row.get("pdf_pages") == event.get("restored_pdf_pages")
            and ledger_row.get("source_spans") == event.get("restored_source_spans")
            and event.get("restored_pdf_pages") == event.get("previous_pdf_pages")
            and hold.get("disposition") == event.get("hold_disposition") == "hold_no_status_change"
            and hold.get("reason") == event.get("hold_reason")
            and timestamp_valid
            and bool(event.get("reason"))
        )
        if not valid_event:
            retraction_issues.append(str(unit_id))
    add(checks, "source-review retractions reconcile with immutable review, hold, and restored ledger", not duplicate_retraction_ids and not retraction_issues,
        {"records": len(source_retractions), "unique_units": len(retraction_by_id), "issues": retraction_issues},
        {"records": len(source_retractions), "all_events_reconcile": True})
    batch_dir = run_dir / "source_review_batches"
    batch_artifacts = sorted(batch_dir.glob("*.json")) if batch_dir.exists() else []
    batch_by_identity: dict[tuple[str, str], dict[str, Any]] = {}
    batch_by_id: dict[str, tuple[Path, dict[str, Any], str]] = {}
    batch_issues: list[str] = []
    reconciliation_path = run_dir / "source_review_batch_artifact_reconciliations.jsonl"
    batch_reconciliations = read_jsonl(reconciliation_path) if reconciliation_path.exists() else []
    reconciliation_by_id = {row.get("batch_id"): row for row in batch_reconciliations}
    reconciliation_issues: list[str] = []
    valid_reconciliation_ids: set[str] = set()
    seen_reconciliation_ids: set[str] = set()
    for rec in batch_reconciliations:
        batch_id = rec.get("batch_id")
        rec_id = rec.get("reconciliation_id")
        if not batch_id or batch_id in seen_reconciliation_ids:
            reconciliation_issues.append(f"duplicate/missing reconciled batch ID: {batch_id}")
        seen_reconciliation_ids.add(batch_id)
        if not rec_id or any(row.get("reconciliation_id") == rec_id for row in batch_reconciliations if row is not rec):
            reconciliation_issues.append(f"duplicate/missing reconciliation ID: {rec_id}")
        batch_entry = None
        if batch_id in batch_by_id:
            batch_entry = batch_by_id[batch_id]
        else:
            for candidate_path in batch_artifacts:
                candidate = read_json(candidate_path)
                if candidate.get("batch_id") == batch_id:
                    candidate_hash = sha256(candidate_path)
                    batch_entry = (candidate_path, candidate, candidate_hash)
                    batch_by_id[batch_id] = batch_entry
                    break
        if batch_entry is None:
            reconciliation_issues.append(f"reconciled batch artifact missing: {batch_id}")
            continue
        batch_path, batch, batch_hash = batch_entry
        linked = [review for review in source_reviews if review.get("batch_id") == batch_id]
        linked_by_id = {review.get("unit_id"): review for review in linked}
        items = batch.get("reviews", [])
        items_by_id = {item.get("unit_id"): item for item in items}
        expected_hashes = {review.get("batch_sha256") for review in linked}
        original_hash = rec.get("original_registered_batch_sha256")
        rec_path = Path(rec.get("current_artifact_path", ""))
        try:
            resolved_rec_path = (root / rec_path).resolve()
            path_is_inside_root = resolved_rec_path.is_relative_to(root)
        except (OSError, ValueError):
            path_is_inside_root = False
            resolved_rec_path = root
        page_images = {image.get("pdf_page"): image for image in batch.get("images", [])}
        all_images_hash = True
        for image in batch.get("images", []):
            image_path = image.get("image_path")
            if not image_path or not (root / image_path).is_file() or sha256(root / image_path) != image.get("image_sha256"):
                all_images_hash = False
        item_fields_match = True
        for unit_id, item in items_by_id.items():
            review = linked_by_id.get(unit_id)
            if not review:
                item_fields_match = False
                continue
            review_images = {image.get("pdf_page"): image for image in review.get("images", [])}
            target = scope_by_id.get(unit_id)
            item_text_hash_ok = review.get("verified_text_sha256") == hashlib.sha256(review.get("verified_text", "").encode("utf-8")).hexdigest()
            before_text_hash_ok = review.get("before_text_sha256") == hashlib.sha256(review.get("previous_text", "").encode("utf-8")).hexdigest()
            expected_image_hashes = {page: page_images.get(page, {}).get("image_sha256") for page in item.get("image_pages", [])}
            review_image_hashes = {page: review_images.get(page, {}).get("image_sha256") for page in item.get("image_pages", [])}
            field_ok = bool(
                review.get("batch_id") == batch_id
                and review.get("batch_sha256") == original_hash
                and review.get("source_sha256") == batch.get("source_sha256") == rec.get("source_pdf_sha256")
                and review.get("verified_text") == item.get("verified_text")
                and review.get("pdf_pages") == item.get("verified_pdf_pages")
                and review.get("scope_pdf_pages", review.get("pdf_pages")) == item.get("expected_scope_pdf_pages")
                and review.get("before_text_sha256") == item.get("expected_before_text_sha256")
                and review.get("verified_source_spans") == item.get("verified_source_spans")
                and review.get("finding") == item.get("finding")
                and review_image_hashes == expected_image_hashes
                and target is not None
                and item.get("ledger_path") == target.get("input_record")
                and item_text_hash_ok and before_text_hash_ok
            )
            item_fields_match = item_fields_match and field_ok
        required_semantic_fields = {
            "unit_id", "verified_text", "verified_pdf_pages", "expected_scope_pdf_pages",
            "expected_before_text_sha256", "verified_source_spans", "image_pages", "finding",
            "verified_text_sha256", "before_text_sha256", "image_hashes",
        }
        rec_valid = bool(
            rec.get("reconciliation_type") == "legacy_batch_artifact_hash_reconciliation"
            and rec.get("original_batch_bytes_recovered") is False
            and original_hash and expected_hashes == {original_hash}
            and rec.get("current_artifact_path") == batch_path.relative_to(root).as_posix()
            and rec.get("current_artifact_sha256") == batch_hash
            and path_is_inside_root and resolved_rec_path == batch_path.resolve()
            and set(rec.get("unit_ids", [])) == set(linked_by_id) == set(items_by_id)
            and rec.get("unit_count") == len(items) == len(linked)
            and set(rec.get("semantic_fields_checked", [])) >= required_semantic_fields
            and rec.get("all_semantic_fields_reconciled") is True
            and rec.get("all_referenced_images_rehashed") is True
            and all_images_hash and item_fields_match
            and rec.get("source_review_records_modified") is False
            and rec.get("curated_text_or_status_changed") is False
            and rec.get("append_only") is True
            and bool(rec.get("reason")) and bool(rec.get("reviewer")) and bool(rec.get("reconciled_at"))
        )
        if rec_valid:
            valid_reconciliation_ids.add(batch_id)
        else:
            reconciliation_issues.append(f"reconciliation does not fully reconcile: {batch_id}")
    add(checks, "legacy batch artifact hash reconciliations are explicit and semantically complete",
        not reconciliation_issues and len(reconciliation_by_id) == len(batch_reconciliations),
        {"records": len(batch_reconciliations), "valid_records": len(valid_reconciliation_ids), "issues": reconciliation_issues},
        {"records": len(batch_reconciliations), "all_records_valid": True})

    for batch_path in batch_artifacts:
        batch = read_json(batch_path)
        batch_hash = sha256(batch_path)
        batch_by_id[batch.get("batch_id")] = (batch_path, batch, batch_hash)
        identity = (batch.get("batch_id"), batch_hash)
        if identity in batch_by_identity:
            batch_issues.append(f"duplicate batch identity: {batch_path.name}")
        batch_by_identity[identity] = batch
        expected = {item.get("unit_id"): item for item in batch.get("reviews", [])}
        linked = [review for review in source_reviews if review.get("batch_id") == batch.get("batch_id")]
        linked_by_id = {review.get("unit_id"): review for review in linked}
        if len(expected) != len(batch.get("reviews", [])) or set(expected) != set(linked_by_id):
            batch_issues.append(f"batch review IDs do not reconcile: {batch_path.name}")
        rec = reconciliation_by_id.get(batch.get("batch_id"))
        rec_for_batch_is_valid = batch.get("batch_id") in valid_reconciliation_ids
        for unit_id, item in expected.items():
            review = linked_by_id.get(unit_id)
            if not review:
                continue
            expected_images = {image["pdf_page"]: image for image in batch.get("images", [])}
            review_images = {image.get("pdf_page"): image for image in review.get("images", [])}
            hash_link_valid = review.get("batch_sha256") == batch_hash or bool(
                rec_for_batch_is_valid
                and rec
                and rec.get("original_registered_batch_sha256") == review.get("batch_sha256")
                and rec.get("current_artifact_sha256") == batch_hash
                and unit_id in rec.get("unit_ids", [])
            )
            if not (
                hash_link_valid
                and review.get("verified_text") == item.get("verified_text")
                and review.get("pdf_pages") == item.get("verified_pdf_pages")
                and review.get("scope_pdf_pages", review.get("pdf_pages")) == item.get("expected_scope_pdf_pages")
                and {page: review_images.get(page, {}).get("image_sha256") for page in item.get("image_pages", [])}
                == {page: expected_images.get(page, {}).get("image_sha256") for page in item.get("image_pages", [])}
            ):
                batch_issues.append(f"batch content/provenance mismatch: {unit_id}")
    known_batch_keys = set(batch_by_identity)
    for review in source_reviews:
        if not review.get("batch_id"):
            continue
        identity = (review.get("batch_id"), review.get("batch_sha256"))
        rec = reconciliation_by_id.get(review.get("batch_id"))
        rec_covers_review = bool(
            review.get("batch_id") in valid_reconciliation_ids
            and rec
            and rec.get("original_registered_batch_sha256") == review.get("batch_sha256")
            and review.get("unit_id") in rec.get("unit_ids", [])
        )
        if identity not in known_batch_keys and not rec_covers_review:
            batch_issues.append(f"source-review batch artifact missing or hash mismatch: {review.get('unit_id')}")
    add(checks, "source-review batch files match linked provenance", not batch_issues, batch_issues, [])

    source_page_rows_by_key = {}
    for law_id in manifest_sources:
        for page_row in read_jsonl(root / f"data/pages/{law_id}.jsonl"):
            source_page_rows_by_key[(law_id, page_row.get("pdf_page"))] = page_row
    locator_addenda_path = run_dir / "source_review_locator_addenda.jsonl"
    locator_addenda = read_jsonl(locator_addenda_path) if locator_addenda_path.exists() else []
    locator_addendum_issues: list[str] = []
    locator_addendum_ids: set[str] = set()
    locator_addendum_units: set[str] = set()
    for addendum in locator_addenda:
        addendum_id = addendum.get("addendum_id")
        unit_id = addendum.get("unit_id")
        if not addendum_id or addendum_id in locator_addendum_ids:
            locator_addendum_issues.append(f"duplicate/missing locator addendum ID: {addendum_id}")
        locator_addendum_ids.add(addendum_id)
        if not unit_id or unit_id in locator_addendum_units:
            locator_addendum_issues.append(f"duplicate/missing unit in locator addenda: {unit_id}")
        locator_addendum_units.add(unit_id)
        review = source_review_by_id.get(unit_id)
        target = scope_by_id.get(unit_id)
        relative = target.get("input_record") if target else None
        ledger_row = ledgers.get(relative, {}).get(unit_id) if relative else None
        corrected = addendum.get("corrected_source_spans", [])
        page_rows = {page: row for (law, page), row in source_page_rows_by_key.items() if target and law == target.get("law_id")}
        valid_spans = bool(corrected) and all(
            span.get("pdf_page") in page_rows
            and span.get("pdf_page") in (review or {}).get("pdf_pages", [])
            and 1 <= span.get("line_start", 0) <= span.get("line_end", 0) <= len(page_rows[span["pdf_page"]].get("raw_text", "").splitlines())
            for span in corrected
        )
        review_images = {image.get("pdf_page"): image for image in (review or {}).get("images", [])}
        image_hashes_match = bool(corrected) and all(
            span.get("pdf_page") in review_images
            and review_images[span["pdf_page"]].get("image_sha256") == next((image.get("image_sha256") for image in addendum.get("images", []) if image.get("pdf_page") == span.get("pdf_page")), None)
            for span in corrected
        )
        if not (
            review and target and ledger_row
            and addendum.get("addendum_type") == "source_review_locator_erratum"
            and addendum.get("source_review_id") == review.get("review_id")
            and addendum.get("batch_id") == review.get("batch_id")
            and addendum.get("batch_sha256") == review.get("batch_sha256")
            and addendum.get("law_id") == target.get("law_id")
            and addendum.get("source_sha256") == review.get("source_sha256") == target.get("source_sha256")
            and addendum.get("previous_source_spans") == review.get("verified_source_spans")
            and corrected == ledger_row.get("source_spans")
            and addendum.get("pdf_pages") == review.get("pdf_pages")
            and addendum.get("verified_text_sha256") == review.get("verified_text_sha256")
            and addendum.get("status_or_source_text_changed") is False
            and bool(addendum.get("reason")) and bool(addendum.get("correction_note"))
            and valid_spans and image_hashes_match
        ):
            locator_addendum_issues.append(str(unit_id))
    add(checks, "source-review locator addenda preserve original evidence and reconcile to ledger", not locator_addendum_issues,
        {"addenda": len(locator_addenda), "units": len(locator_addendum_units), "issues": locator_addendum_issues},
        {"unique_addenda": len(locator_addenda), "all_effective_locators_match_ledger": True})

    method_addenda_path = run_dir / "source_review_method_addenda.jsonl"
    method_addenda = read_jsonl(method_addenda_path) if method_addenda_path.exists() else []
    method_addendum_issues: list[str] = []
    seen_addenda: set[str] = set()
    covered_method_units: set[str] = set()
    for addendum in method_addenda:
        addendum_id = addendum.get("addendum_id")
        if not addendum_id or addendum_id in seen_addenda:
            method_addendum_issues.append(f"duplicate/missing method addendum ID: {addendum_id}")
        seen_addenda.add(addendum_id)
        listed_ids = addendum.get("affected_unit_ids", [])
        if len(listed_ids) != len(set(listed_ids)):
            method_addendum_issues.append(f"duplicate unit IDs in method addendum: {addendum_id}")
        batch_hashes = addendum.get("affected_batch_sha256_by_id", {})
        for unit_id in listed_ids:
            review = source_review_by_id.get(unit_id)
            if not review:
                method_addendum_issues.append(f"method addendum references missing source review: {unit_id}")
                continue
            if (
                review.get("review_method_addendum_id") != addendum_id
                or review.get("review_method") != addendum.get("corrected_value")
                or batch_hashes.get(review.get("batch_id")) != review.get("batch_sha256")
            ):
                method_addendum_issues.append(f"method addendum does not reconcile: {unit_id}")
            covered_method_units.add(unit_id)
        if addendum.get("status_or_source_text_changed") is not False:
            method_addendum_issues.append(f"method-only addendum claims text/status change: {addendum_id}")
        if not addendum.get("reason") or not addendum.get("previous_value") or not addendum.get("corrected_value"):
            method_addendum_issues.append(f"method addendum is missing change evidence: {addendum_id}")
    add(
        checks,
        "source-review method addenda reconcile with linked records",
        not method_addendum_issues,
        {"addenda": len(method_addenda), "covered_units": len(covered_method_units), "issues": method_addendum_issues},
        {"unique_addenda": len(method_addenda), "all_referenced_records_match": True},
    )

    status_counts: Counter[str] = Counter()
    current_status_by_id: dict[str, str | None] = {}
    missing_ledger_rows: list[str] = []
    status_mismatches: list[dict[str, str]] = []
    for target in scope_targets:
        relative = target.get("input_record")
        record_id = target.get("unit_id")
        row = ledgers.get(relative, {}).get(record_id)
        if row is None:
            missing_ledger_rows.append(f"{relative}:{record_id}")
            continue
        # Normative/explanation rows use review_status. Amendment targets are
        # matched by item_id; the target status records the frozen baseline.
        current_status = row.get("review_status")
        if current_status is None and relative.endswith("amendments_2026.jsonl"):
            current_status = row.get("text_2026_review_status") or row.get("text_2023_review_status") or row.get("mapping_review_status")
        frozen_status = target.get("baseline_review_status")
        current_status_by_id[record_id] = current_status
        status_counts[current_status] += 1
        if current_status != frozen_status:
            evidence = source_review_by_id.get(record_id)
            if not (evidence and evidence.get("review_status") == current_status == "verified_source" and record_id not in source_review_issues):
                status_mismatches.append({"unit_id": record_id, "frozen": str(frozen_status), "current": str(current_status)})
    add(checks, "scope IDs resolve to curated ledgers", not missing_ledger_rows, missing_ledger_rows[:10], [])
    add(checks, "status changes from frozen scope have source-review evidence", not status_mismatches, status_mismatches[:10], [])
    expected_verified_source = 39 + len(active_source_reviews)
    expected_status_counts = {"verified_source": expected_verified_source, "machine_agreement": 0, "needs_review": 1758 - expected_verified_source}
    normalized_status_counts = {key: status_counts.get(key, 0) for key in expected_status_counts}
    add(checks, "current terminal/review status counts", expected_verified_source <= 1758 and normalized_status_counts == expected_status_counts, normalized_status_counts, expected_status_counts)
    add(checks, "no recorded status promotion", run_manifest.get("status_promotion_performed") is False and metrics.get("curation_statuses_changed") is False, {"run_manifest": run_manifest.get("status_promotion_performed"), "metrics": metrics.get("curation_statuses_changed")}, False)

    comparison_rows = read_jsonl(run_dir / "comparisons.jsonl")
    by_mode: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    unit_rows: dict[tuple[str, str], int] = Counter()
    unexpected_rows: list[str] = []
    for row in comparison_rows:
        mode = row.get("mode")
        category = row.get("comparison_class")
        if mode not in ("baseline", "candidate") or category not in EXPECTED_CLASSES:
            unexpected_rows.append(f"{mode}:{category}")
        by_mode[mode][category] += 1
        unit_rows[(mode, row.get("unit_id"))] += 1
    add(checks, "comparison row count", len(comparison_rows) == 3516 == run_manifest.get("comparison_rows"), {"rows": len(comparison_rows), "manifest": run_manifest.get("comparison_rows")}, 3516)
    add(checks, "one baseline and candidate row per scope target", len(unit_rows) == 3516 and all(count == 1 for count in unit_rows.values()) and all((mode, target["unit_id"]) in unit_rows for mode in ("baseline", "candidate") for target in scope_targets), {"unique_mode_units": len(unit_rows), "duplicate_keys": sum(count != 1 for count in unit_rows.values())}, {"unique_mode_units": 3516, "duplicate_keys": 0})
    add(checks, "comparison classes recognized", not unexpected_rows, unexpected_rows[:10], [])
    observed_modes = {mode: dict(by_mode[mode]) for mode in ("baseline", "candidate")}
    for mode in ("baseline", "candidate"):
        counts = {category: by_mode[mode].get(category, 0) for category in EXPECTED_CLASSES}
        reported = metrics[mode]["classes"]
        add(checks, f"{mode} class counts reconcile", counts == reported and sum(counts.values()) == 1758, counts, reported)
        queue = sum(counts[category] for category in EXPECTED_CLASSES if category != "machine_agreement")
        add(checks, f"{mode} review queue reconciles", queue == metrics[mode]["review_queue"], queue, metrics[mode]["review_queue"])
    add(checks, "diagnostic unit/page/failure counts", metrics.get("units") == 1758 and metrics.get("unique_pages") == 403 and metrics.get("ocr_page_failures") == 0, {key: metrics.get(key) for key in ("units", "unique_pages", "ocr_page_failures")}, {"units": 1758, "unique_pages": 403, "ocr_page_failures": 0})
    add(checks, "gate remains explicitly failed", state.get("full_corpus_gate") == "NOT_PASSED" and state.get("full_corpus_status_promotion_performed") is False, {"gate": state.get("full_corpus_gate"), "promotion": state.get("full_corpus_status_promotion_performed")}, {"gate": "NOT_PASSED", "promotion": False})

    page_rows = read_jsonl(run_dir / "ocr_pages.jsonl")
    page_keys = [(row.get("identity", {}).get("law_id"), row.get("identity", {}).get("pdf_page")) for row in page_rows]
    failures = [row for row in page_rows if row.get("process_status") != "success"]
    add(checks, "OCR page identities unique", len(page_keys) == len(set(page_keys)), len(page_keys) - len(set(page_keys)), 0)
    add(checks, "OCR page count and successful status", len(page_rows) == 403 and not failures, {"pages": len(page_rows), "failures": len(failures)}, {"pages": 403, "failures": 0})
    bad_page_sources = [key for key in page_keys if key[0] not in manifest_sources or not isinstance(key[1], int) or key[1] < 1 or key[1] > manifest_sources[key[0]]["pdf_pages"]]
    add(checks, "OCR page references within source PDF bounds", not bad_page_sources, bad_page_sources[:10], [])

    agreement_dir = run_dir / "agreement_audit"
    selection_path = agreement_dir / "selection.json"
    gold_path = agreement_dir / "visual_gold.jsonl"
    gold_manifest_path = agreement_dir / "visual_gold_manifest.json"
    visual_metrics_path = agreement_dir / "visual_audit_metrics.json"
    visual_rows_path = agreement_dir / "visual_audit_comparison.jsonl"
    selection = read_json(selection_path)
    gold_manifest = read_json(gold_manifest_path)
    visual_metrics = read_json(visual_metrics_path)
    gold_rows = read_jsonl(gold_path)
    visual_rows = read_jsonl(visual_rows_path)
    selection_hash = sha256(selection_path)
    gold_hash = sha256(gold_path)
    add(checks, "frozen sample and visual gold hashes", selection_hash == gold_manifest.get("selection_sha256") and gold_hash == gold_manifest.get("visual_gold_sha256") == visual_metrics.get("visual_gold_sha256"), {"selection": selection_hash, "gold": gold_hash}, {"selection": gold_manifest.get("selection_sha256"), "gold": visual_metrics.get("visual_gold_sha256")})
    gold_pages = {page for row in gold_rows for page in row.get("pdf_pages", [])}
    add(checks, "visual sample cardinality", len(selection.get("units", [])) == len(gold_rows) == 30 and len({row.get("unit_id") for row in gold_rows}) == 30 and len(gold_pages) == 30, {"selected": len(selection.get("units", [])), "gold_rows": len(gold_rows), "unique_ids": len({row.get("unit_id") for row in gold_rows}), "unique_pages": len(gold_pages)}, {"selected": 30, "gold_rows": 30, "unique_ids": 30, "unique_pages": 30})
    add(checks, "visual audit comparison row count", len(visual_rows) == 60, len(visual_rows), 60)
    visual_mode_summary = {}
    for mode in ("baseline", "candidate"):
        rows = [row for row in visual_rows if row.get("mode") == mode]
        exact_both = sum(bool(row.get("both_engines_exact_match_to_visual")) for row in rows)
        false_agreements = sum(bool(row.get("false_agreement_observed")) for row in rows)
        visual_mode_summary[mode] = {"units": len(rows), "both_engines_exact_matches": exact_both, "false_agreements_observed": false_agreements}
        recorded = visual_metrics["modes"][mode]
        add(checks, f"{mode} visual agreement metrics reconcile", len(rows) == recorded.get("units") == 30 and exact_both == recorded.get("both_engines_exact_matches") == 30 and false_agreements == recorded.get("false_agreements_observed") == 0, visual_mode_summary[mode], {"units": recorded.get("units"), "both_engines_exact_matches": recorded.get("both_engines_exact_matches"), "false_agreements_observed": recorded.get("false_agreements_observed")})
    add(checks, "visual sample remains provisional and non-promotional", gold_manifest.get("review_status") == "provisional_single_pass" and gold_manifest.get("promotion_authorized") is False and visual_metrics.get("promotion_authorized") is False, {"review_status": gold_manifest.get("review_status"), "gold_promotion": gold_manifest.get("promotion_authorized"), "metric_promotion": visual_metrics.get("promotion_authorized")}, {"review_status": "provisional_single_pass", "promotion": False})

    class_by_unit: dict[str, dict[str, str]] = defaultdict(dict)
    boundary_reasons: Counter[str] = Counter()
    needs_review_by_class: Counter[str] = Counter()
    needs_review_by_kind: Counter[tuple[str, str]] = Counter()
    for row in comparison_rows:
        class_by_unit[row["unit_id"]][row["mode"]] = row["comparison_class"]
        if row["mode"] == "candidate" and row["comparison_class"] == "missing_or_boundary":
            boundary_reasons[row.get("reason", "reason_not_recorded")] += 1
        if row["mode"] == "candidate" and current_status_by_id.get(row["unit_id"]) == "needs_review":
            needs_review_by_class[row["comparison_class"]] += 1
            needs_review_by_kind[(row["unit_kind"], row["comparison_class"])] += 1
    transitions = Counter((modes.get("baseline"), modes.get("candidate")) for modes in class_by_unit.values())
    queue_path = run_dir / "review_queue.jsonl"
    queue_manifest_path = run_dir / "review_queue_manifest.json"
    queue_rows = read_jsonl(queue_path)
    queue_manifest = read_json(queue_manifest_path)
    queue_ids = [row.get("unit_id") for row in queue_rows]
    queue_hash = sha256(queue_path)
    expected_review_ids = {unit_id for unit_id, status in current_status_by_id.items() if status == "needs_review"}
    queue_id_set = {row.get("unit_id") for row in queue_rows}
    add(checks, "every open source-review hold remains in current queue", set(hold_ids).issubset(queue_id_set), sorted(set(hold_ids) - queue_id_set), [])
    queue_class_counts = Counter(row.get("candidate_class") for row in queue_rows)
    retraction_hash = sha256(retraction_path) if retraction_path.exists() else None
    queue_manifest_valid = (
        queue_hash == queue_manifest.get("review_queue_sha256")
        and queue_manifest.get("source_reviews_sha256") == sha256(source_review_path)
        and queue_manifest.get("source_review_records") == len(source_reviews)
        and queue_manifest.get("source_review_retractions_sha256") == retraction_hash
        and queue_manifest.get("source_review_retraction_records") == len(source_retractions)
        and queue_manifest.get("active_source_review_records") == len(active_source_reviews)
        and queue_manifest.get("status_promotion_performed") is False
    )
    add(checks, "review queue and source-review/retraction manifest hashes", queue_manifest_valid,
        {"queue_sha256": queue_hash, "source_reviews_sha256": sha256(source_review_path), "source_review_records": len(source_reviews), "retraction_sha256": retraction_hash, "retraction_records": len(source_retractions), "active_source_reviews": len(active_source_reviews), "promotion": queue_manifest.get("status_promotion_performed")},
        {"queue_sha256": queue_manifest.get("review_queue_sha256"), "source_reviews_sha256": queue_manifest.get("source_reviews_sha256"), "source_review_records": len(source_reviews), "retraction_sha256": retraction_hash, "retraction_records": len(source_retractions), "active_source_reviews": len(active_source_reviews), "promotion": False})
    snapshot_manifest_paths = sorted(run_dir.glob("review_queue_*_v1_manifest.json"))
    baseline_needs_review_ids = {
        target["unit_id"] for target in scope_targets
        if target.get("baseline_review_status") == "needs_review"
    }
    baseline_verified_count = len(scope_targets) - len(baseline_needs_review_ids)
    source_review_ids = [record.get("unit_id") for record in source_reviews]
    add(
        checks,
        "queue snapshot manifests discovered",
        bool(snapshot_manifest_paths) and len(source_review_ids) == len(set(source_review_ids)) and not duplicate_retraction_ids,
        {"snapshots": len(snapshot_manifest_paths), "source_review_ids_unique": len(source_review_ids) == len(set(source_review_ids)), "retraction_ids_unique": not duplicate_retraction_ids},
        {"snapshots_at_least": 1, "source_review_ids_unique": True, "retraction_ids_unique": True},
    )
    review_index_by_id = {record.get("unit_id"): index for index, record in enumerate(source_reviews)}
    for snapshot_manifest_path in snapshot_manifest_paths:
        snapshot_name = snapshot_manifest_path.name.removesuffix("_manifest.json") + ".jsonl"
        snapshot_path = run_dir / snapshot_name
        snapshot_manifest = read_json(snapshot_manifest_path)
        snapshot_rows = read_jsonl(snapshot_path)
        snapshot_ids = [row.get("unit_id") for row in snapshot_rows]
        snapshot_source_count = snapshot_manifest.get("source_review_records")
        if snapshot_source_count is None:
            snapshot_source_count = len(baseline_needs_review_ids) - len(snapshot_rows)
        snapshot_source_count = int(snapshot_source_count)
        snapshot_prefix_ids = set(source_review_ids[:snapshot_source_count])
        generated_at = snapshot_manifest.get("generated_at_asia_jakarta")
        try:
            snapshot_time = datetime.fromisoformat(generated_at) if generated_at else None
        except (TypeError, ValueError):
            snapshot_time = None
        effective_retracted_ids = set()
        for unit_id, event in retraction_by_id.items():
            index = review_index_by_id.get(unit_id)
            if index is None or index >= snapshot_source_count or unit_id not in snapshot_prefix_ids:
                continue
            try:
                event_time = datetime.fromisoformat(event.get("retracted_at", ""))
            except (TypeError, ValueError):
                continue
            # Legacy snapshots without a creation time predate the retraction ledger.
            if snapshot_time is not None and event_time <= snapshot_time:
                effective_retracted_ids.add(unit_id)
        snapshot_active_ids = snapshot_prefix_ids - effective_retracted_ids
        expected_snapshot_ids = baseline_needs_review_ids - snapshot_active_ids
        active_snapshot_source_count = len(snapshot_active_ids)
        snapshot_classes = Counter(row.get("candidate_class") for row in snapshot_rows)
        snapshot_statuses = snapshot_manifest.get("status_counts", {})
        expected_snapshot_statuses = {
            "verified_source": baseline_verified_count + active_snapshot_source_count,
            "needs_review": len(baseline_needs_review_ids) - active_snapshot_source_count,
        }
        recorded_classes = snapshot_manifest.get("candidate_class_counts_for_needs_review")
        classes_reconcile = recorded_classes is None or recorded_classes == dict(snapshot_classes)
        retraction_meta_reconcile = (
            snapshot_manifest.get("source_review_retraction_records") is None
            or snapshot_manifest.get("source_review_retraction_records") == len(effective_retracted_ids)
        ) and (
            snapshot_manifest.get("active_source_review_records") is None
            or snapshot_manifest.get("active_source_review_records") == active_snapshot_source_count
        )
        snapshot_ok = (
            snapshot_path.exists()
            and 0 <= snapshot_source_count <= len(source_review_ids)
            and sha256(snapshot_path) == snapshot_manifest.get("review_queue_sha256")
            and len(snapshot_rows) == snapshot_manifest.get("review_queue_rows")
            and len(snapshot_ids) == len(set(snapshot_ids))
            and set(snapshot_ids) == expected_snapshot_ids
            and all(row.get("review_status") == "needs_review" for row in snapshot_rows)
            and snapshot_statuses == expected_snapshot_statuses
            and snapshot_manifest.get("status_promotion_performed") is False
            and classes_reconcile
            and retraction_meta_reconcile
        )
        add(
            checks,
            f"historical queue snapshot reconciles: {snapshot_name}",
            snapshot_ok,
            {
                "rows": len(snapshot_rows),
                "unique_ids": len(set(snapshot_ids)),
                "source_review_records": snapshot_source_count,
                "active_source_review_records": active_snapshot_source_count,
                "effective_retractions": len(effective_retracted_ids),
                "queue_sha256": sha256(snapshot_path) if snapshot_path.exists() else None,
                "status_counts": snapshot_statuses,
                "classes_reconcile": classes_reconcile,
                "retraction_meta_reconcile": retraction_meta_reconcile,
            },
            {
                "rows": len(expected_snapshot_ids),
                "unique_ids": len(expected_snapshot_ids),
                "source_review_records": snapshot_source_count,
                "active_source_review_records": active_snapshot_source_count,
                "queue_sha256": snapshot_manifest.get("review_queue_sha256"),
                "status_counts": expected_snapshot_statuses,
                "status_promotion_performed": False,
                "candidate_classes_reconcile": True,
                "retraction_metadata_reconciles": True,
            },
        )
    recovery_path = run_dir / "snapshot_recovery_log.json"
    if recovery_path.exists():
        recovery = read_json(recovery_path)
        historical_path = run_dir / recovery["historical_snapshot_path"]
        historical_manifest_path = run_dir / recovery["historical_snapshot_manifest_path"]
        current_snapshot_path = run_dir / recovery["current_snapshot_path"]
        current_snapshot_manifest_path = run_dir / recovery["current_snapshot_manifest_path"]
        historical_manifest = read_json(historical_manifest_path) if historical_manifest_path.exists() else {}
        current_snapshot_manifest = read_json(current_snapshot_manifest_path) if current_snapshot_manifest_path.exists() else {}
        recovery_valid = (
            historical_path.exists()
            and historical_manifest_path.exists()
            and current_snapshot_path.exists()
            and current_snapshot_manifest_path.exists()
            and sha256(historical_path) == recovery.get("historical_snapshot_sha256")
            and sha256(historical_manifest_path) == recovery.get("historical_snapshot_manifest_sha256")
            and sha256(current_snapshot_path) == recovery.get("current_snapshot_sha256")
            and sha256(current_snapshot_manifest_path) == recovery.get("current_snapshot_manifest_sha256")
            and recovery.get("historical_snapshot_sha256") == recovery.get("reconstructed_expected_queue_sha256")
            and historical_manifest.get("review_queue_sha256") == recovery.get("historical_snapshot_sha256")
            and current_snapshot_manifest.get("review_queue_sha256") == recovery.get("current_snapshot_sha256")
            and current_snapshot_manifest.get("review_queue_rows") == recovery.get("current_snapshot_rows")
            and current_snapshot_manifest.get("source_review_records") == recovery.get("current_source_review_records")
        )
        add(
            checks,
            "queue snapshot overwrite recovery artifacts reconcile",
            recovery_valid,
            {
                "historical_queue_sha256": sha256(historical_path) if historical_path.exists() else None,
                "recovery_checkpoint_queue_sha256": sha256(current_snapshot_path) if current_snapshot_path.exists() else None,
                "recovery_checkpoint_manifest_queue_sha256": current_snapshot_manifest.get("review_queue_sha256"),
            },
            {
                "historical_queue_sha256": recovery.get("reconstructed_expected_queue_sha256"),
                "recovery_checkpoint_queue_sha256": recovery.get("current_snapshot_sha256"),
                "recovery_checkpoint_manifest_queue_sha256": recovery.get("current_snapshot_sha256"),
            },
        )
    expected_queue_size = len(expected_review_ids)
    add(checks, "review queue covers each needs_review ID exactly once", len(queue_rows) == len(set(queue_ids)) == expected_queue_size and set(queue_ids) == expected_review_ids, {"rows": len(queue_rows), "unique_ids": len(set(queue_ids)), "matched_scope_ids": len(set(queue_ids) & expected_review_ids)}, {"rows": expected_queue_size, "unique_ids": expected_queue_size, "matched_scope_ids": expected_queue_size})
    add(checks, "review queue class counts reconcile", dict(queue_class_counts) == dict(needs_review_by_class) and queue_manifest.get("candidate_class_counts_for_needs_review") == dict(needs_review_by_class), dict(queue_class_counts), dict(needs_review_by_class))

    failed = [item for item in checks if item["status"] == "FAIL"]
    jakarta = timezone(timedelta(hours=7))
    return {
        "validator": "validate_full_corpus_audit.py",
        "validator_sha256": sha256(Path(__file__).resolve()),
        "run_id": RUN_ID,
        "generated_at_asia_jakarta": datetime.now(jakarta).isoformat(timespec="seconds"),
        "audit_consistency": "PASS" if not failed else "FAIL",
        "rag_acceptance": "NOT_PASSED",
        "interpretation": "Artifact and ledger consistency only; this does not establish legal correctness or corpus-wide OCR accuracy. The preregistered acceptance gate remains failed and no record is promoted.",
        "summary": {
            "scope_targets": len(scope_targets),
            "scope_by_kind": dict(scope_kinds),
            "status_counts": normalized_status_counts,
            "source_review_records": len(source_reviews),
            "source_review_method_addenda": len(method_addenda),
            "open_source_review_holds": len(source_holds),
            "comparison_rows": len(comparison_rows),
            "comparison_classes": observed_modes,
            "baseline_to_candidate_transitions": {f"{before} -> {after}": count for (before, after), count in sorted(transitions.items())},
            "needs_review_by_candidate_class": dict(needs_review_by_class),
            "needs_review_by_kind_and_candidate_class": {f"{kind}/{category}": count for (kind, category), count in sorted(needs_review_by_kind.items())},
            "candidate_boundary_reasons": dict(boundary_reasons),
            "ocr_pages": len(page_rows),
            "ocr_failures": len(failures),
            "visual_sample_units": len(gold_rows),
            "visual_audit": visual_mode_summary,
            "gate": "NOT_PASSED",
        },
        "failed_checks": failed,
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="dataset repository root (default: current directory)")
    parser.add_argument("--output", type=Path, help="optional output JSON path; defaults to audit/full_corpus_v1/validation.json")
    args = parser.parse_args()
    try:
        result = validate(args.root)
    except Exception as error:  # include a clear fail artifact for reproducibility
        result = {
            "validator": "validate_full_corpus_audit.py",
            "audit_consistency": "ERROR",
            "rag_acceptance": "NOT_PASSED",
            "error": f"{type(error).__name__}: {error}",
            "checks": [],
        }
    output = args.output or (args.root / "audit" / "full_corpus_v1" / "validation.json")
    output = output if output.is_absolute() else args.root / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result.get(key) for key in ("audit_consistency", "rag_acceptance", "summary", "error") if key in result}, ensure_ascii=False, indent=2))
    return 0 if result.get("audit_consistency") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
