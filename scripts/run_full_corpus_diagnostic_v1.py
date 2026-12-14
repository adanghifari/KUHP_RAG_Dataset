"""Exhaustive, non-promoting comparison of the registered KUHP RAG scope."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
import importlib.util
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(r"D:\Project\GenAI\KUHP_RAG_Dataset")
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "plan/tools/python"))

from automation_v2 import OUT, extract_primary_pages, trim_header_prefix_spans
from automation_v3_boundaries import regression_engine
from curation_common import check_source, read_jsonl, write_jsonl
import execute_tesseract_pilot as executor
from execute_tesseract_pilot import task
from run_tesseract_pilot import digest

RUN_ID = "2026-12-14_full-corpus-diagnostic-v1"
RUN_DIR = ROOT / "audit/full_corpus_v1"
CFG = "200dpi-psm6"
JAKARTA = timezone(timedelta(hours=7), name="Asia/Jakarta")


def jload(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build_units(scope):
    ledgers = {
        "data/curated/normative_units.jsonl": {
            r["unit_id"]: r for r in read_jsonl("data/curated/normative_units.jsonl")},
        "data/curated/amendments_2026.jsonl": {
            r["item_id"]: r for r in read_jsonl("data/curated/amendments_2026.jsonl")},
        "data/curated/explanations.jsonl": {
            r["unit_id"]: r for r in read_jsonl("data/curated/explanations.jsonl")},
    }
    units = []
    for target in scope["targets"]:
        source = ledgers[target["input_record"]].get(target["unit_id"])
        if source is None:
            raise ValueError("Scope target missing from ledger: " + target["unit_id"])
        units.append({**source, **target, "unit_id": target["unit_id"],
                      "unit_kind": target["unit_kind"], "law_id": target["law_id"],
                      "pdf_pages": target["pdf_pages"], "source_sha256": target["source_sha256"]})
    if len({u["unit_id"] for u in units}) != len(units):
        raise ValueError("Duplicate unit IDs in scope manifest")
    return units


def baseline_engine():
    path = OUT / "frozen/compare_candidate_v2.py"
    spec = importlib.util.spec_from_file_location("corpus_frozen_baseline_v2", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score(engine, mode, unit, primary, ocr, pages):
    fixed, repairs = unit, []
    if unit["unit_kind"] == "article":
        fixed, repairs = trim_header_prefix_spans(unit, pages)
    pr, pe = engine.independent_ocr_regions(fixed, primary)
    sr, se = engine.independent_ocr_regions(fixed, ocr)
    a = "\n".join(engine.extract(primary[unit["law_id"], r["pdf_page"]]["words"], [r])[0] for r in pr)
    b = "\n".join(engine.extract(ocr[unit["law_id"], r["pdf_page"]]["words"], [r])[0] for r in sr)
    if not a.strip() or not b.strip():
        raise ValueError("Empty extracted text body")
    result = {"run_id": RUN_ID, "unit_id": unit["unit_id"], "unit_kind": unit["unit_kind"],
              "law_id": unit["law_id"], "source_sha256": unit["source_sha256"],
              "pdf_pages": unit["pdf_pages"], "input_record": unit["input_record"],
              "baseline_review_status": unit["baseline_review_status"], "mode": mode,
              "config_id": CFG, "primary_engine": "PyMuPDF", "secondary_engine": "Tesseract ind",
              "raw_primary": a, "raw_secondary": b, "primary_regions": pr,
              "secondary_regions": sr, "primary_evidence": repairs + pe, "secondary_evidence": se}
    result.update(engine.diff(a, b))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    scope_path = OUT / "scope_manifest.json"
    scope = jload(scope_path)
    units = build_units(scope)
    pairs = sorted({(u["law_id"], p) for u in units for p in u["pdf_pages"]})
    sources = check_source()
    env_path = OUT / "environment_v3.json"
    env = jload(env_path)
    freeze = jload(OUT / "candidate_freeze_v4.json")
    if digest(env_path) != freeze["environment_sha256"]:
        raise RuntimeError("Frozen V4 environment hash changed")
    for name, expected in freeze["implementation_sha256"].items():
        if digest(ROOT / name) != expected:
            raise RuntimeError("Frozen comparison implementation changed: " + name)
    for law, source in sources.items():
        if env["sources"][law] != source["sha256"]:
            raise RuntimeError("Source PDF hash mismatch: " + law)
    if len(units) != 1758 or len(pairs) != 403:
        raise RuntimeError(f"Unexpected scope: {len(units)} units, {len(pairs)} pages")
    preflight = {"result": "PREFLIGHT_PASS", "scope_units": len(units),
                 "scope_by_kind": dict(Counter(u["unit_kind"] for u in units)),
                 "baseline_status_counts": dict(Counter(u["baseline_review_status"] for u in units)),
                 "unique_pages": len(pairs), "source_pdf_hashes_verified": len(sources),
                 "frozen_implementation_mismatches": [], "status_promotion": False}
    print(json.dumps(preflight, ensure_ascii=False, indent=2), flush=True)
    if args.preflight_only:
        return
    if RUN_DIR.exists() and any(RUN_DIR.iterdir()):
        raise SystemExit("Run directory contains files; refusing to overwrite")
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True,
                                    text=True, check=True).stdout.strip()
    manifest = {**preflight, "run_id": RUN_ID,
                "created_at_asia_jakarta": datetime.now(JAKARTA).isoformat(),
                "git_commit": git("rev-parse", "HEAD"), "git_branch": git("branch", "--show-current"),
                "scope_manifest_sha256": digest(scope_path),
                "source_manifest_sha256": digest(ROOT / "source_manifest.json"),
                "source_pdf_sha256": {k: v["sha256"] for k, v in sources.items()},
                "ocr_config": {"dpi": 200, "psm": 6, "oem": 1, "language": "ind"},
                "gold_available": False, "status": "in_progress_diagnostic_only",
                "status_promotion_performed": False,
                "user_authorization": "User explicitly authorized full dataset verification on 2026-12-14.",
                "acceptance_gate": "NOT_PASSED: V4 queue reduction was 0%, below the preregistered 25% threshold.",
                "retry_notes": ["First invocation stopped before extraction because tzdata was unavailable. No OCR ran; timestamp now uses fixed Asia/Jakarta UTC+07 offset."]}
    (RUN_DIR / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    primary_rows = extract_primary_pages(set(pairs))
    write_jsonl("audit/full_corpus_v1/primary_pages.jsonl", primary_rows)
    primary = {(r["law_id"], r["pdf_page"]): r for r in primary_rows}
    pages = {(r["law_id"], r["pdf_page"]): r for law in ["UU-1-2023", "UU-1-2026"]
             for r in read_jsonl(f"data/pages/{law}.jsonl")}
    settings = {**env, "pdftoppm": env["renderer"], "sources": sources}
    executor.CACHE = ROOT / "plan/corpus-run-cache"
    ocr_rows, comparisons = [], []
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(task, law, p, 200, 6, settings) for law, p in pairs]
        for i, future in enumerate(as_completed(futures), 1):
            ocr_rows.append(future.result())
            write_jsonl("audit/full_corpus_v1/ocr_pages.jsonl",
                        sorted(ocr_rows, key=lambda x: (x["identity"]["law_id"], x["identity"]["pdf_page"])))
            if i % 20 == 0 or i == len(futures):
                print(f"OCR {i}/{len(futures)} pages", flush=True)
    failures = [r for r in ocr_rows if r["process_status"] != "success"]
    ocr = {}
    for r in ocr_rows:
        if r["process_status"] != "success":
            continue
        ident = r["identity"]
        key = ident["law_id"], ident["pdf_page"]
        ocr[key] = {"width": primary[key]["width"], "height": primary[key]["height"],
                    "words": [{**w, **{k: w[k] * 72 / 200 for k in ["x", "y", "w", "h"]}}
                              for w in r["words"]]}
    engines = [("baseline", baseline_engine()), ("candidate", regression_engine())]
    for i, unit in enumerate(units, 1):
        for mode, engine in engines:
            if any((unit["law_id"], p) not in ocr for p in unit["pdf_pages"]):
                row = {"run_id": RUN_ID, "unit_id": unit["unit_id"], "unit_kind": unit["unit_kind"],
                       "law_id": unit["law_id"], "source_sha256": unit["source_sha256"],
                       "pdf_pages": unit["pdf_pages"], "baseline_review_status": unit["baseline_review_status"],
                       "mode": mode, "comparison_class": "missing_or_boundary",
                       "reason": "One or more required OCR pages failed."}
            else:
                try:
                    row = score(engine, mode, unit, primary, ocr, pages)
                except Exception as error:
                    row = {"run_id": RUN_ID, "unit_id": unit["unit_id"], "unit_kind": unit["unit_kind"],
                           "law_id": unit["law_id"], "source_sha256": unit["source_sha256"],
                           "pdf_pages": unit["pdf_pages"], "baseline_review_status": unit["baseline_review_status"],
                           "mode": mode, "comparison_class": "missing_or_boundary",
                           "reason": f"{type(error).__name__}: {error}"}
            comparisons.append(row)
        if i % 100 == 0 or i == len(units):
            write_jsonl("audit/full_corpus_v1/comparisons.jsonl", comparisons)
            print(f"Compared {i}/{len(units)} units", flush=True)
    summaries = {}
    for mode, _ in engines:
        rows = [r for r in comparisons if r["mode"] == mode]
        classes = Counter(r["comparison_class"] for r in rows)
        summaries[mode] = {"units": len(rows), "classes": dict(classes),
                           "review_queue": sum(n for c, n in classes.items()
                                               if c not in {"machine_agreement", "format_only"})}
    metrics = {"run_id": RUN_ID, "status": "diagnostic_complete_no_status_promotion",
               "units": len(units), "unique_pages": len(pairs), "ocr_page_failures": len(failures),
               "baseline": summaries["baseline"], "candidate": summaries["candidate"],
               "review_queue_reduction": 1 - summaries["candidate"]["review_queue"] / summaries["baseline"]["review_queue"]
                   if summaries["baseline"]["review_queue"] else None,
               "duration_seconds": time.perf_counter() - started,
               "visual_gold_or_adjudication": False, "curation_statuses_changed": False,
               "interpretation": "Comparison classes route follow-up work only; no corpus unit is promoted by this run."}
    write_jsonl("audit/full_corpus_v1/comparisons.jsonl", comparisons)
    (RUN_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest.update({"status": metrics["status"], "script_sha256": digest(Path(__file__).resolve()),
                     "completed_at_asia_jakarta": datetime.now(JAKARTA).isoformat(),
                     "ocr_page_failures": len(failures), "comparison_rows": len(comparisons)})
    (RUN_DIR / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
