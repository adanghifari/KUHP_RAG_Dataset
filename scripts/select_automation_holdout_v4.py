"""Select V4 holdout under a documented availability-based composition amendment."""
from collections import Counter
import json
import random
import re
from pathlib import Path

from automation_v2 import ROOT, OUT, trim_header_prefix_spans
from curation_common import read_jsonl
from compare_automation_v2 import development_units
from run_tesseract_pilot import digest

SEED = 2026121402
TARGET = OUT / 'holdout_v4_selection.json'


def pages_of(row):
    if 'identity' in row:
        return [(row['identity']['law_id'], row['identity']['pdf_page'])]
    law = row.get('law_id')
    if not law and isinstance(row.get('unit_id'), str):
        law = 'UU-1-2023' if row['unit_id'].startswith('UU-1-2023:') else ('UU-1-2026' if row['unit_id'].startswith('UU-1-2026:') else None)
    return [(law,p) for p in row.get('pdf_pages',[])] if law else []


def rows(path):
    p=ROOT/path
    return read_jsonl(path) if p.exists() else []


def main():
    if TARGET.exists():
        raise SystemExit('Frozen V4 selection already exists; refusing to replace it.')
    used=set()
    for path in [
        'audit/tesseract_ind_pilot/pages.jsonl','audit/tesseract_ind_pilot/extension_pages.jsonl',
        'audit/automation_v2/holdout_pages.jsonl','audit/automation_v2/primary_development_pages.jsonl',
        'audit/automation_v2/primary_holdout_pages.jsonl']:
        for row in rows(path): used.update(pages_of(row))
    for unit in development_units(): used.update(pages_of(unit))
    for unit in json.loads((OUT/'holdout_selection_v2.json').read_text(encoding='utf-8')).get('units',[]): used.update(pages_of(unit))
    for path in ['audit/visual_findings.jsonl','audit/amendment_text_visual_findings_2026.jsonl',
                 'audit/tesseract_ind_pilot/visual_findings.jsonl','audit/tesseract_ind_pilot/adjudications.jsonl',
                 'audit/automation_v2/boundary_visual_reviews.jsonl','audit/automation_v2/v3_conflict_visual_reviews.jsonl',
                 'audit/automation_v2/holdout_gold.jsonl']:
        for row in rows(path): used.update(pages_of(row))
    v3=json.loads((OUT/'holdout_v3_selection.json').read_text(encoding='utf-8'))
    for unit in v3['units']: used.update((unit['law_id'],p) for p in unit['pdf_pages'])

    page_rows={(p['law_id'],p['pdf_page']):p for law in ['UU-1-2023','UU-1-2026'] for p in read_jsonl(f'data/pages/{law}.jsonl')}
    articles=[]
    for u in read_jsonl('data/curated/normative_units.jsonl'):
        if u.get('unit_type')!='pasal': continue
        fixed,_=trim_header_prefix_spans({**u,'unit_kind':'article'},page_rows)
        if all((fixed['law_id'],p) not in used for p in fixed['pdf_pages']): articles.append({**fixed,'candidate_text':fixed['text']})
    amendments=[]
    for u in read_jsonl('data/curated/amendments_2026.jsonl'):
        a={'unit_id':u['item_id'],'unit_kind':'amendment_item','law_id':'UU-1-2026',
           'pdf_pages':u['source_2026_pdf_pages_visual'],'source_sha256':u['source_2026_sha256'],
           'candidate_text':u['text_2026_candidate'],'operation':u['operation_verified'],'target_article':u['target_article']}
        if all((a['law_id'],p) not in used for p in a['pdf_pages']): amendments.append(a)
    explanations=[]
    for u in read_jsonl('data/curated/explanations.jsonl'):
        if u.get('scope')!='kuhp' or u.get('explanation_type')=='umum' or len(u.get('text',''))<60: continue
        e={**u,'unit_kind':'explanation','candidate_text':u['text']}
        if all((e['law_id'],p) not in used for p in e['pdf_pages']): explanations.append(e)

    rng=random.Random(SEED)
    for pool in [articles,amendments,explanations]: rng.shuffle(pool)
    selected=[]; selected_pages=set()
    def can_take(u): return all((u['law_id'],p) not in selected_pages for p in u['pdf_pages'])
    def take(pool,count,predicate,label):
        eligible=[u for u in pool if predicate(u)]
        eligible.sort(key=lambda u:(len(u['candidate_text'])>1400,len(u['candidate_text'])))
        chosen=[]
        for u in eligible:
            sample=u
            pages=u['pdf_pages']
            # Item 55 spans 12 pages and 34k chars. The V4 confirmation samples
            # its first complete PDF-page segment; it does not certify the full item.
            if u.get('unit_kind')=='amendment_item' and u['unit_id'].endswith('item-55'):
                pages=[u['pdf_pages'][0]]
                sample={**u,'pdf_pages':pages,'audit_scope':'first complete source-page segment only; full amendment item remains outside this holdout score'}
            if any((u['law_id'],p) in selected_pages for p in pages): continue
            chosen.append(sample); selected_pages.update((u['law_id'],p) for p in pages)
            if len(chosen)==count: break
        if len(chosen)!=count: raise RuntimeError(f'Insufficient page-disjoint candidates for {label}: {len(chosen)}/{count}')
        selected.extend(chosen)
    take(explanations,1,lambda u:u['law_id']=='UU-1-2026','one independent UU-1-2026 explanation page')
    take(amendments,3,lambda u:True,'all remaining amendment items')
    take(articles,6,lambda u:len(u['pdf_pages'])>1,'cross-page articles')
    take(articles,6,lambda u:len(u['pdf_pages'])==1,'single-page articles')
    take(explanations,8,lambda u:u['law_id']=='UU-1-2023','UU-1-2023 explanations')
    if len(selected)!=24 or len({u['unit_id'] for u in selected})!=24: raise RuntimeError('V4 must contain 24 unique units')
    payload={'seed':SEED,
      'selection_method':'Seeded, page-disjoint stratified sample; all prior OCR, development, visual-gold and V3 pages excluded.',
      'protocol_amendment':{'reason':'After all prior exposures were excluded, only 3 eligible amendment units remained; strict original composition of 6 was infeasible.',
       'original_composition':{'article':12,'amendment_item':6,'explanation':6},
       'amended_composition':{'article':12,'amendment_item':3,'explanation':9},
       'unchanged_acceptance_thresholds':{'false_agreements_allowed':0,'critical_misses_allowed':0,'residual_reduction_minimum':0.25},
       'note':'All 3 remaining amendment candidates are represented. Item 55 contributes only its first complete source-page segment (p.39); the full 12-page item is not scored by this holdout. The 3 otherwise-eligible UU-1-2026 explanation units share PDF p.61, so only one can be sampled under page-disjoint rules; the other 8 explanations are from UU-1-2023.'},
      'composition':dict(Counter(u['unit_kind'] for u in selected)),
      'cross_page_articles':sum(u['unit_kind']=='article' and len(u['pdf_pages'])>1 for u in selected),
      'selected_source_pages':len(selected_pages),'excluded_prior_exposure_pages':[list(x) for x in sorted(used)],
      'confirmation_role':'Fresh V4 confirmation; complete independent source-image gold must be frozen before OCR.',
      'selection_script_sha256':digest(Path(__file__)), 'units':selected}
    TARGET.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in payload.items() if k not in {'units','excluded_prior_exposure_pages'}},ensure_ascii=False,indent=2))
    print(json.dumps([{'unit_id':u['unit_id'],'law_id':u['law_id'],'pages':u['pdf_pages'],'chars':len(u['candidate_text'])} for u in selected],ensure_ascii=False,indent=2))

if __name__=='__main__': main()
