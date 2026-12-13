"""Replay exposed sets as regression; preserve the original held-out outcome."""
from collections import Counter
import hashlib
import json

from automation_v2 import ROOT, OUT, load, save, trim_header_prefix_spans
from automation_v3_boundaries import regression_engine
from curation_common import read_jsonl, write_jsonl
from compare_automation_v2 import development_units, CFG
from run_tesseract_pilot import digest


def main():
    E=regression_engine()
    primary=read_jsonl('audit/automation_v2/primary_development_pages.jsonl')+read_jsonl('audit/automation_v2/primary_holdout_pages.jsonl')
    positions={(r['law_id'],r['pdf_page']):r for r in primary}
    pages={(r['law_id'],r['pdf_page']):r for law in ['UU-1-2023','UU-1-2026'] for r in read_jsonl(f'data/pages/{law}.jsonl')}
    records=read_jsonl('audit/tesseract_ind_pilot/pages.jsonl')+read_jsonl('audit/tesseract_ind_pilot/extension_pages.jsonl')+read_jsonl('audit/automation_v2/holdout_pages.jsonl')
    ocr={}
    for r in records:
        if r['config_id']!=CFG or r['process_status']!='success':continue
        key=r['identity']['law_id'],r['identity']['pdf_page'];dpi=r['identity']['dpi']
        ocr[key]={'width':positions[key]['width'],'height':positions[key]['height'],
                  'words':[{**w,**{k:w[k]*72/dpi for k in ['x','y','w','h']}} for w in r['words']]}
    units=development_units()+load('holdout_selection_v2.json')['units']
    dev_ids={u['unit_id'] for u in development_units()}
    G={r['unit_id']:r['text'] for r in read_jsonl('audit/tesseract_ind_pilot/adjudications.jsonl') if r['review_status']=='verified_source'}
    G.update({r['unit_id']:r['text'] for r in read_jsonl('audit/automation_v2/holdout_gold.jsonl')})
    results=[];decisions=[]
    for unit in units:
        uid=unit['unit_id'];split='development' if uid in dev_ids else 'exposed_confirmation_regression'
        row={'unit_id':uid,'unit_kind':unit['unit_kind'],'law_id':unit['law_id'],
             'source_sha256':unit['source_sha256'],'pdf_pages':unit['pdf_pages'],'split':split,
             'config_id':CFG,'engine_version':'v3-regression','evaluation_role':'exposed; not independent confirmation'}
        try:
            fixed=unit;repair=[]
            if unit['unit_kind']=='article':fixed,repair=trim_header_prefix_spans(unit,pages)
            a_regions,a_evidence=E.independent_ocr_regions(fixed,positions)
            b_regions,b_evidence=E.independent_ocr_regions(fixed,ocr)
            a='\n'.join(E.extract(positions[unit['law_id'],p['pdf_page']]['words'],[p])[0] for p in a_regions)
            b='\n'.join(E.extract(ocr[unit['law_id'],p['pdf_page']]['words'],[p])[0] for p in b_regions)
            if not a.strip() or not b.strip():raise ValueError('Empty body')
            row.update(raw_primary=a,raw_secondary=b,primary_regions=a_regions,secondary_regions=b_regions,
                       primary_evidence=repair+a_evidence,secondary_evidence=b_evidence,**E.diff(a,b))
            if uid in G:
                row.update(primary_errors=E.errors(a,G[uid]),ocr_errors=E.errors(b,G[uid]),
                           known_error_coverage=E.error_coverage(a,b,G[uid]))
        except (ValueError,KeyError) as error:
            row.update(comparison_class='missing_or_boundary',reason=str(error))
        results.append(row)
        decision={k:row[k] for k in ['unit_id','law_id','source_sha256','pdf_pages','split','comparison_class']}
        agreement=row['comparison_class'] in {'machine_agreement','format_only'}
        if agreement:
            decision.update(review_status='needs_review',conflict_resolution='machine_agreement',
                            visual_audit_passed=(uid in G and row.get('primary_errors',{}).get('character_edits')==0),
                            note='Evaluation audit does not promote agreement to verified_source or active RAG.')
        elif uid in G:
            gold=G[uid]
            decision.update(review_status='verified_source',conflict_resolution='visual_reference_available',
                            text=gold,reference_sha256=hashlib.sha256(gold.encode()).hexdigest(),
                            reference=('audit/tesseract_ind_pilot/adjudications.jsonl#' if uid in dev_ids else
                                       'audit/automation_v2/holdout_gold.jsonl#')+uid,
                            before=row.get('raw_primary'),after=gold,
                            primary_to_gold=E.diff(row['raw_primary'],gold)['differences'] if 'raw_primary' in row else None,
                            diagnosis='Confirmed text-layer error' if row.get('primary_errors',{}).get('character_edits',0) else 'Secondary OCR or boundary error',
                            reviewer='OpenAI assistant (visual PDF review evidence)',applied_to_curated=False)
        else:
            decision.update(review_status='quarantined',conflict_resolution='unresolved',
                            diagnosis='Text mismatch persists after structural repair; source cause not yet established',
                            next_action='Continue pattern diagnosis; no blind primary substitution or blanket manual referral',
                            manual_residual_assigned=False)
        decisions.append(decision)
    write_jsonl('audit/automation_v2/v3_regression_comparisons.jsonl',results)
    write_jsonl('audit/automation_v2/v3_evaluation_decisions.jsonl',decisions)
    summary={}
    for split in ['development','exposed_confirmation_regression']:
        sub=[r for r in results if r['split']==split]
        summary[split]={'units':len(sub),'classes':dict(Counter(r['comparison_class'] for r in sub)),
                        'gold_units':sum('primary_errors' in r for r in sub),
                        'false_agreements':[r['unit_id'] for r in sub if r['comparison_class'] in {'machine_agreement','format_only'} and r.get('primary_errors',{}).get('character_edits',0)],
                        'known_spans_missed':sum(len(r.get('known_error_coverage',{}).get('missed_error_spans',[])) for r in sub)}
    summary['resolution_counts']=dict(Counter(d['conflict_resolution'] for d in decisions))
    summary['evaluation_role']='Regression only; fresh V3 holdout and agreement audit still required'
    summary['full_corpus_gate']='NOT_PASSED'
    save('v3_regression_metrics.json',summary)
    save('v3_implementation.json',{'comparison_base_sha256':digest(OUT/'frozen/compare_candidate_v2.py'),
         'boundary_patch_sha256':digest(ROOT/'scripts/automation_v3_boundaries.py'),
         'changes':['Existing structural article grammar recognizes Pasa] 416 without altering body.',
                    'One-sided page marker accepted only with prior presidential banner, centered position and before body headings.'],
         'new_unseen_validation_complete':False},True)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
