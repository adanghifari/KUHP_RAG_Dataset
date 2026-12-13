"""Run only the frozen 24-unit confirmation after complete visual gold exists."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
import json
import time

from automation_v2 import ROOT, OUT, load, save, extract_primary_pages, require_pymupdf
from curation_common import read_jsonl, write_jsonl, check_source
from compare_automation_v2 import independent_ocr_regions, CFG
from compare_tesseract_units import regions_from_spans, regions_for_amendment, extract, diff, errors, error_coverage
from execute_tesseract_pilot import task
from run_tesseract_pilot import digest


def main():
    s=load('holdout_selection_v2.json');frozen=load('holdout_gold_freeze.json');candidate=load('candidate_freeze_v2.json')
    for filename,key in [('holdout_selection_v2.json','selection_sha256'),('holdout_gold.jsonl','gold_sha256')]:
        if digest(OUT/filename)!=frozen[key]:
            raise ValueError('Frozen confirmation evidence changed: '+filename)
    if digest(ROOT/'scripts/compare_automation_v2.py')!=candidate['comparison_script_sha256']:
        raise ValueError('Candidate changed after freeze; no confirmation permitted')
    gold={r['unit_id']:r for r in read_jsonl('audit/automation_v2/holdout_gold.jsonl')}
    if len(gold)!=24 or set(gold)!={u['unit_id'] for u in s['units']}:
        raise ValueError('Incomplete gold')
    settings=json.loads((ROOT/'audit/tesseract_ind_pilot/environment.json').read_text())
    check_source()
    if digest(ROOT/'plan/tools/tessdata/ind.traineddata')!=settings['model_sha256']:
        raise ValueError('Model changed')
    pairs={(u['law_id'],p) for u in s['units'] for p in u['pdf_pages']}
    primary=extract_primary_pages(pairs)
    write_jsonl('audit/automation_v2/primary_holdout_pages.jsonl',primary)
    positions={(p['law_id'],p['pdf_page']):p for p in primary}
    pages={(p['law_id'],p['pdf_page']):p for law in ['UU-1-2023','UU-1-2026'] for p in read_jsonl(f'data/pages/{law}.jsonl')}
    records=[];started=time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(task,law,p,200,6,settings) for law,p in sorted(pairs)]
        for i,f in enumerate(as_completed(futures),1):
            records.append(f.result())
            write_jsonl('audit/automation_v2/holdout_pages.jsonl',sorted(records,key=lambda r:(r['identity']['law_id'],r['identity']['pdf_page'])))
            print(f'Confirmation OCR pages {i}/{len(pairs)}',flush=True)
    ocr={}
    for row in records:
        identity=row['identity'];key=identity['law_id'],identity['pdf_page']
        if row['process_status']!='success':
            continue
        ocr[key]={'width':positions[key]['width'],'height':positions[key]['height'],
                  'words':[{**w,**{k:w[k]*72/200 for k in ['x','y','w','h']}} for w in row['words']]}
    results=[]
    for u in s['units']:
        for mode in ['baseline','candidate']:
            r={'unit_id':u['unit_id'],'law_id':u['law_id'],'unit_kind':u['unit_kind'],
               'source_sha256':u['source_sha256'],'pdf_pages':u['pdf_pages'],'mode':mode,
               'config_id':CFG,'primary_engine':'PyMuPDF','review_status':'needs_review'}
            try:
                if mode=='candidate':
                    regions,evidence=independent_ocr_regions(u,positions)
                else:
                    regions,evidence=(regions_for_amendment(u,pages,positions) if u['unit_kind']=='amendment_item'
                                      else regions_from_spans(u,pages,positions))
                secondary_regions,secondary_evidence=independent_ocr_regions(u,ocr)
                a='\n'.join(extract(positions[u['law_id'],p['pdf_page']]['words'],[p])[0] for p in regions)
                b='\n'.join(extract(ocr[u['law_id'],p['pdf_page']]['words'],[p])[0] for p in secondary_regions)
                if not a.strip() or not b.strip():
                    raise ValueError('Empty body')
                r.update(raw_primary=a,raw_secondary=b,regions=regions,secondary_regions=secondary_regions,
                         primary_boundary_evidence=evidence,secondary_boundary_evidence=secondary_evidence,
                         **diff(a,b),primary_errors=errors(a,gold[u['unit_id']]['text']),
                         ocr_errors=errors(b,gold[u['unit_id']]['text']),
                         known_error_coverage=error_coverage(a,b,gold[u['unit_id']]['text']))
            except (ValueError,KeyError) as error:
                r.update(comparison_class='missing_or_boundary',reason=str(error))
            results.append(r)
    write_jsonl('audit/automation_v2/holdout_comparisons.jsonl',results)
    summary={}
    for mode in ['baseline','candidate']:
        sub=[r for r in results if r['mode']==mode]
        measured=[r for r in sub if 'ocr_errors' in r]
        classes=dict(Counter(r['comparison_class'] for r in sub))
        totals={k:sum(r['ocr_errors'][k] for r in measured) for k in ['character_edits','reference_characters','word_edits','reference_words']}
        false=[r['unit_id'] for r in measured if r['comparison_class'] in {'machine_agreement','format_only'} and r['primary_errors']['character_edits']]
        summary[mode]={'units':len(sub),'classes':classes,'measured_against_gold':len(measured),
                       'review_queue':sum(n for c,n in classes.items() if c not in {'machine_agreement','format_only'}),
                       'false_agreements':false,'missed_error_spans':[{'unit_id':r['unit_id'],**e} for r in measured for e in r['known_error_coverage']['missed_error_spans']],
                       **totals,'cer':totals['character_edits']/totals['reference_characters'] if totals['reference_characters'] else None,
                       'wer':totals['word_edits']/totals['reference_words'] if totals['reference_words'] else None}
    summary['review_queue_reduction']=1-summary['candidate']['review_queue']/summary['baseline']['review_queue'] if summary['baseline']['review_queue'] else None
    summary['comparison_frozen_before_gold']=True
    summary['fresh_currency_coverage']=False
    summary['audit_agreement_30_complete']=False
    summary['full_corpus_gate']='NOT_PASSED'
    summary['ocr_wall_seconds_this_invocation']=time.perf_counter()-started
    save('holdout_metrics.json',summary)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
