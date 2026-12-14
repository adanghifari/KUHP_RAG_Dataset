#!/usr/bin/env python3
"""Register append-only corrections to already registered source locators.

This operation changes only curated locator spans. Source text and status stay
unchanged; the original batch and source-review record remain immutable.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def write_jsonl_atomic(path: Path, rows: list[dict[str, Any]]) -> None:
    payload = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(payload, encoding="utf-8", newline="\n")
    temporary.replace(path)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def apply(root: Path, input_path: Path) -> dict[str, Any]:
    root = root.resolve(); input_path = input_path.resolve()
    request = read_json(input_path)
    run_dir = root / "audit/full_corpus_v1"
    addenda_path = run_dir / "source_review_locator_addenda.jsonl"
    existing = read_jsonl(addenda_path) if addenda_path.exists() else []
    reviews_path = run_dir / "source_reviews.jsonl"
    reviews = read_jsonl(reviews_path)
    reviews_by_unit = {r["unit_id"]: r for r in reviews}
    if len(reviews_by_unit) != len(reviews): raise ValueError("Duplicate unit IDs in source_reviews.jsonl")
    ledger_path = root / "data/curated/explanations.jsonl"
    ledger = read_jsonl(ledger_path)
    ledger_by_unit = {r["unit_id"]: r for r in ledger}
    if len(ledger_by_unit) != len(ledger): raise ValueError("Duplicate explanation IDs")
    occupied_addenda = {a.get("unit_id") for a in existing}
    addendum_ids = {a.get("addendum_id") for a in existing}
    batch_files = {}
    for p in (run_dir / "source_review_batches").glob("*.json"):
        try: batch = read_json(p)
        except Exception: continue
        batch_files[batch.get("batch_id")] = (p, batch, sha256(p))
    additions=[]; staged=[]; seen=set()
    for item in request["addenda"]:
        uid=item["unit_id"]
        if uid in seen or uid in occupied_addenda: raise ValueError(f"Locator addendum already exists or duplicated: {uid}")
        seen.add(uid)
        review=reviews_by_unit.get(uid); row=ledger_by_unit.get(uid)
        if not review or not row: raise ValueError(f"Missing registered review or curated row: {uid}")
        if review.get("unit_kind")!="explanation": raise ValueError(f"Only explanation locator errata are supported: {uid}")
        if row.get("review_status")!="verified_source" or review.get("review_status")!="verified_source": raise ValueError(f"Unit is not verified_source: {uid}")
        if row.get("text")!=review.get("verified_text"): raise ValueError(f"Text mismatch: {uid}")
        previous=row.get("source_spans",[])
        if previous!=review.get("verified_source_spans") or previous!=item.get("previous_source_spans"):
            raise ValueError(f"Previous locator does not match registered state for {uid}")
        corrected=item.get("corrected_source_spans")
        if not corrected: raise ValueError(f"Corrected spans are empty: {uid}")
        allowed_pages=set(review.get("pdf_pages",[]))
        source_page_rows={}
        for line in (root/f"data/pages/{review['law_id']}.jsonl").read_text(encoding="utf-8").splitlines():
            page=json.loads(line)
            if page.get("law_id")==review.get("law_id") and page.get("pdf_page") in allowed_pages:
                source_page_rows[page["pdf_page"]]=page
        for span in corrected:
            page=span.get("pdf_page"); page_row=source_page_rows.get(page)
            if not page_row: raise ValueError(f"Locator page outside verified page set for {uid}: {page}")
            lines=page_row.get("raw_text","").splitlines()
            if not (1<=span.get("line_start",0)<=span.get("line_end",0)<=len(lines)):
                raise ValueError(f"Invalid corrected line span for {uid}: {span}")
        batch_info=batch_files.get(review.get("batch_id"))
        if not batch_info or batch_info[2]!=review.get("batch_sha256"):
            raise ValueError(f"Registered batch missing or hash mismatch for {uid}")
        image_refs=review.get("images",[])
        image_map={x.get("pdf_page"):x for x in image_refs}
        if any(span.get("pdf_page") not in image_map for span in corrected):
            raise ValueError(f"No reviewed source image for corrected locator of {uid}")
        addendum_id=f"{request['addendum_id']}:{uid}"
        if addendum_id in addendum_ids: raise ValueError(f"Duplicate addendum ID: {addendum_id}")
        additions.append({
            "addendum_id":addendum_id,"addendum_batch_id":request["addendum_id"],
            "addendum_type":"source_review_locator_erratum","unit_id":uid,
            "source_review_id":review.get("review_id"),"batch_id":review.get("batch_id"),
            "batch_sha256":review.get("batch_sha256"),"law_id":review.get("law_id"),
            "source_sha256":review.get("source_sha256"),"reviewed_at":request["reviewed_at"],
            "previous_source_spans":previous,"corrected_source_spans":corrected,
            "pdf_pages":review.get("pdf_pages"),
            "images":[image_map[p] for p in sorted({s["pdf_page"] for s in corrected})],
            "verified_text_sha256":review.get("verified_text_sha256"),
            "status_or_source_text_changed":False,
            "reason":item["reason"],
            "correction_note":"Locator line numbers in the registered batch were taken from an OCR line sequence instead of the PyMuPDF raw_text line sequence. The rendered source unit had already been checked; this append-only erratum corrects only its line locator. The original batch and review record are retained unchanged."
        })
        staged.append((row,corrected))
    if len(additions)!=len(request["addenda"]): raise ValueError("Not all locator addenda validated")
    for row,spans in staged: row["source_spans"]=spans
    write_jsonl_atomic(ledger_path,ledger)
    write_jsonl_atomic(addenda_path,existing+additions)
    return {"addendum_batch_id":request["addendum_id"],"units_corrected":len(additions),"addenda_path":str(addenda_path.relative_to(root)),"ledger_path":str(ledger_path.relative_to(root)),"source_text_changed":False,"status_changed":False}


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path.cwd())
    parser.add_argument("--addendum",type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(apply(args.root,args.addendum if args.addendum.is_absolute() else args.root/args.addendum),ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__": raise SystemExit(main())
