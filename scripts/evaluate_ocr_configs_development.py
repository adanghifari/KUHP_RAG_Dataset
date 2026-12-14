"""Compare available Tesseract configs on previously exposed development pages only."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from automation_v2 import OUT
from compare_automation_v2 import development_units
import run_automation_holdout_v3 as runner
from automation_v3_boundaries import regression_engine
from curation_common import read_jsonl

CONFIGS = ['200dpi-psm3', '200dpi-psm6', '300dpi-psm3', '300dpi-psm6']

def main():
    primary = {(r['law_id'], r['pdf_page']): r for r in read_jsonl('audit/automation_v2/primary_development_pages.jsonl')}
    pages = {(r['law_id'], r['pdf_page']): r for law in ['UU-1-2023', 'UU-1-2026']
             for r in read_jsonl(f'data/pages/{law}.jsonl')}
    raw_ocr = read_jsonl('audit/tesseract_ind_pilot/pages.jsonl')
    engines = {'baseline': runner.load_baseline_engine(), 'candidate': regression_engine()}
    outputs = {}
    rows_out = []
    for config in CONFIGS:
        ocr = {}
        for row in raw_ocr:
            if row['config_id'] != config:
                continue
            ident = row['identity']; key = ident['law_id'], ident['pdf_page']
            if row['process_status'] != 'success' or key not in primary:
                continue
            dpi = ident['dpi']
            ocr[key] = {'width': primary[key]['width'], 'height': primary[key]['height'],
                        'words': [{**w, **{k: w[k]*72/dpi for k in ['x','y','w','h']}}
                                  for w in row['words']]}
        mode_results = defaultdict(list)
        for unit in development_units():
            pairs = [(unit['law_id'], p) for p in unit['pdf_pages']]
            if not all(k in primary and k in ocr and k in pages for k in pairs):
                continue
            for mode, engine in engines.items():
                try:
                    scored = runner.score(engine, mode, unit, primary, ocr, pages, {})
                except (ValueError, KeyError) as error:
                    scored = {'unit_id': unit['unit_id'], 'mode': mode,
                              'comparison_class': 'missing_or_boundary', 'reason': str(error)}
                mode_results[mode].append(scored)
                rows_out.append({'config_id': config, **scored})
        summary = {}
        for mode, items in mode_results.items():
            classes = dict(Counter(x['comparison_class'] for x in items))
            queue = sum(v for k,v in classes.items() if k not in {'machine_agreement','format_only'})
            summary[mode] = {'units':len(items),'classes':classes,'review_queue':queue}
        baseline_q = summary.get('baseline',{}).get('review_queue',0)
        cand_q = summary.get('candidate',{}).get('review_queue',0)
        summary['review_queue_reduction'] = (1-cand_q/baseline_q) if baseline_q else None
        outputs[config] = summary
    target_rows = OUT/'development_ocr_config_comparisons.jsonl'
    target_rows.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows_out),encoding='utf-8')
    target_summary = OUT/'development_ocr_config_metrics.json'
    target_summary.write_text(json.dumps({'role':'development_only_config_selection',
        'configs':outputs,'note':'Exposed development data only; no confirmation holdout or curated statuses changed.'},
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(outputs,ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()
