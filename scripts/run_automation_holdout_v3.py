"""Run the frozen V3 fresh confirmation only after source visual gold is frozen."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import importlib.util
import json
from pathlib import Path
import time

from automation_v2 import ROOT, OUT, extract_primary_pages, trim_header_prefix_spans
from automation_v3_boundaries import regression_engine
from curation_common import check_source, read_jsonl, write_jsonl
from execute_tesseract_pilot import task
from run_tesseract_pilot import digest

CFG = '200dpi-psm6'


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def load_baseline_engine():
    path = OUT / 'frozen/compare_candidate_v2.py'
    spec = importlib.util.spec_from_file_location('automation_frozen_v2_baseline', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score(engine, mode, unit, primary, ocr, pages, gold):
    fixed = unit
    repairs = []
    if unit['unit_kind'] == 'article':
        fixed, repairs = trim_header_prefix_spans(unit, pages)
    a_regions, a_evidence = engine.independent_ocr_regions(fixed, primary)
    b_regions, b_evidence = engine.independent_ocr_regions(fixed, ocr)
    a = '\n'.join(engine.extract(primary[unit['law_id'], p['pdf_page']]['words'], [p])[0] for p in a_regions)
    b = '\n'.join(engine.extract(ocr[unit['law_id'], p['pdf_page']]['words'], [p])[0] for p in b_regions)
    if not a.strip() or not b.strip():
        raise ValueError('Empty text body')
    result = {'unit_id': unit['unit_id'], 'unit_kind': unit['unit_kind'], 'law_id': unit['law_id'],
              'source_sha256': unit['source_sha256'], 'pdf_pages': unit['pdf_pages'], 'mode': mode,
              'config_id': CFG, 'primary_engine': 'PyMuPDF', 'secondary_engine': 'Tesseract ind',
              'engine_version': 'V3 frozen boundary evaluator'}
    result.update(raw_primary=a, raw_secondary=b, primary_regions=a_regions,
                  secondary_regions=b_regions, primary_evidence=repairs+a_evidence,
                  secondary_evidence=b_evidence, **engine.diff(a, b))
    if unit['unit_id'] in gold:
        reference = gold[unit['unit_id']]['text']
        result.update(gold_sha256=hashlib.sha256(reference.encode('utf-8')).hexdigest(),
                      primary_errors=engine.errors(a, reference), ocr_errors=engine.errors(b, reference),
                      known_error_coverage=engine.error_coverage(a, b, reference))
    return result


def summarize(rows, mode):
    subset = [r for r in rows if r['mode'] == mode]
    measured = [r for r in subset if 'primary_errors' in r]
    classes = dict(Counter(r['comparison_class'] for r in subset))
    totals = {key: sum(r['ocr_errors'][key] for r in measured)
              for key in ['character_edits', 'reference_characters', 'word_edits', 'reference_words']}
    false_agreements = [r['unit_id'] for r in measured
                        if r['comparison_class'] in {'machine_agreement', 'format_only'}
                        and r['primary_errors']['character_edits'] > 0]
    missed = [{'unit_id': r['unit_id'], **span} for r in measured
              for span in r['known_error_coverage']['missed_error_spans']]
    queue = sum(count for klass, count in classes.items() if klass not in {'machine_agreement', 'format_only'})
    return {'units': len(subset), 'classes': classes, 'measured_against_visual_gold': len(measured),
            'review_queue': queue, 'false_agreements': false_agreements,
            'missed_error_spans': missed, **totals,
            'cer': totals['character_edits']/totals['reference_characters'] if totals['reference_characters'] else None,
            'wer': totals['word_edits']/totals['reference_words'] if totals['reference_words'] else None}


def main():
    selection_path = OUT / 'holdout_v3_selection.json'
    gold_path = OUT / 'holdout_v3_gold.jsonl'
    gold_freeze_path = OUT / 'holdout_v3_gold_freeze.json'
    candidate_path = OUT / 'candidate_freeze_v3.json'
    freeze = load_json(candidate_path)
    selection = load_json(selection_path)
    gold_freeze = load_json(gold_freeze_path)
    if digest(selection_path) != freeze['selection_sha256']:
        raise RuntimeError('V3 selection changed after candidate freeze')
    if digest(OUT/'environment_v3.json') != freeze['environment_sha256']:
        raise RuntimeError('V3 tool environment changed after candidate freeze')
    if digest(gold_path) != gold_freeze['gold_sha256'] or digest(selection_path) != gold_freeze['selection_sha256']:
        raise RuntimeError('Visual gold/selection changed after gold freeze')
    for name, expected in freeze['implementation_sha256'].items():
        if digest(ROOT/name) != expected:
            raise RuntimeError('Frozen comparison implementation changed: ' + name)
    env = load_json(OUT/'environment_v3.json')
    if env['model_sha256'] != digest(ROOT/'plan/tools/tessdata/ind.traineddata'):
        raise RuntimeError('Indonesian model hash does not match the frozen environment')
    if env['binary_sha256'] != digest(Path(env['tesseract'])) or env['renderer_sha256'] != digest(Path(env['renderer'])):
        raise RuntimeError('OCR binary or renderer hash does not match frozen environment')
    sources = check_source()
    for law, source in sources.items():
        if env['sources'][law] != source['sha256']:
            raise RuntimeError('Source PDF hash mismatch: ' + law)

    units = selection['units']
    gold_rows = [json.loads(line) for line in gold_path.read_text(encoding='utf-8').splitlines() if line.strip()]
    gold = {r['unit_id']: r for r in gold_rows}
    if len(units) != 24 or len(gold) != 24 or set(gold) != {u['unit_id'] for u in units}:
        raise RuntimeError('Incomplete fresh holdout or visual gold')
    pairs = sorted({(u['law_id'], p) for u in units for p in u['pdf_pages']})
    primary_rows = extract_primary_pages(set(pairs))
    write_jsonl('audit/automation_v2/primary_holdout_v3_pages.jsonl', primary_rows)
    primary = {(r['law_id'], r['pdf_page']): r for r in primary_rows}
    page_text = {(r['law_id'], r['pdf_page']): r
                 for law in ['UU-1-2023', 'UU-1-2026']
                 for r in read_jsonl(f'data/pages/{law}.jsonl')}
    settings = {**env, 'pdftoppm': env['renderer'], 'sources': sources}
    ocr_rows = []
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(task, law, page, env['dpi'], env['psm'], settings) for law, page in pairs]
        for index, future in enumerate(as_completed(futures), 1):
            ocr_rows.append(future.result())
            write_jsonl('audit/automation_v2/holdout_v3_pages.jsonl',
                        sorted(ocr_rows, key=lambda r:(r['identity']['law_id'], r['identity']['pdf_page'])))
            print(f'Fresh confirmation OCR {index}/{len(pairs)} pages', flush=True)
    ocr = {}
    for row in ocr_rows:
        identity = row['identity']
        if row['process_status'] != 'success':
            continue
        key = identity['law_id'], identity['pdf_page']
        ocr[key] = {'width': primary[key]['width'], 'height': primary[key]['height'],
                    'words': [{**w, **{k:w[k]*72/env['dpi'] for k in ['x','y','w','h']}}
                              for w in row['words']]}
    if len(ocr) != len(pairs):
        raise RuntimeError('One or more OCR pages failed; holdout evaluation stopped')

    baseline_engine = load_baseline_engine()
    candidate_engine = regression_engine()
    rows = []
    for unit in units:
        for mode, engine in [('baseline', baseline_engine), ('candidate', candidate_engine)]:
            try:
                rows.append(score(engine, mode, unit, primary, ocr, page_text, gold))
            except (ValueError, KeyError) as error:
                rows.append({'unit_id':unit['unit_id'], 'unit_kind':unit['unit_kind'],
                             'law_id':unit['law_id'], 'source_sha256':unit['source_sha256'],
                             'pdf_pages':unit['pdf_pages'], 'mode':mode,
                             'comparison_class':'missing_or_boundary', 'reason':str(error)})
    write_jsonl('audit/automation_v2/holdout_v3_comparisons.jsonl', rows)
    baseline = summarize(rows, 'baseline')
    candidate = summarize(rows, 'candidate')
    reduction = (1-candidate['review_queue']/baseline['review_queue']) if baseline['review_queue'] else None
    failures = sum(1 for r in ocr_rows if r['process_status'] != 'success')
    pass_confirm = (candidate['measured_against_visual_gold'] == 24 and not candidate['false_agreements']
                    and not candidate['missed_error_spans'] and candidate['classes'].get('missing_or_boundary', 0) == 0
                    and reduction is not None and reduction >= 0.25)
    summary = {'split':'fresh_v3_confirmation', 'units':24, 'unique_pages':len(pairs),
               'ocr_failures':failures, 'baseline':baseline, 'candidate':candidate,
               'review_queue_reduction':reduction, 'minimum_review_queue_reduction':0.25,
               'fresh_v3_confirmation_passed':pass_confirm,
               'agreement_audit_30_complete':False, 'full_corpus_gate':'NOT_PASSED',
               'ocr_wall_seconds':time.perf_counter()-start,
               'decision_note':'No curated text/status is changed by this evaluation.'}
    (OUT/'holdout_v3_metrics.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
