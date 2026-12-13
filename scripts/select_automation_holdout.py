"""Freeze a source-page-disjoint confirmation set before OCR comparison."""
import random
import re

from automation_v2 import ROOT, OUT, SEED, save, trim_header_prefix_spans
from curation_common import read_jsonl
from compare_automation_v2 import development_units
from run_tesseract_pilot import digest


def main():
    if (OUT/'holdout_selection_v2.json').exists():
        print('Existing frozen holdout retained; no reselection.')
        return
    pages={(p['law_id'],p['pdf_page']):p for law in ['UU-1-2023','UU-1-2026']
           for p in read_jsonl(f'data/pages/{law}.jsonl')}
    occupied={(u['law_id'],p) for u in development_units() for p in u['pdf_pages']}
    # Before any OCR/comparison, visual gold preparation exposed that two
    # apparent cross-page units actually ended before the next section.
    # Their pages are now development evidence and excluded from confirmation.
    occupied.update(('UU-1-2023',p) for p in [90,91,42,43])
    for file in ['audit/visual_findings.jsonl','audit/amendment_text_visual_findings_2026.jsonl']:
        for r in read_jsonl(file):
            occupied.update((r['law_id'],p) for p in r.get('pdf_pages',[]))
    rows=[]
    for u in read_jsonl('data/curated/normative_units.jsonl'):
        if u['unit_type']=='pasal':
            fixed,_=trim_header_prefix_spans({**u,'unit_kind':'article'},pages)
            rows.append(fixed)
    rows.extend({'unit_id':r['item_id'],'law_id':'UU-1-2026','pdf_pages':r['source_2026_pdf_pages_visual'],
                 'unit_kind':'amendment_item','candidate_text':r['text_2026_candidate'],
                 'source_sha256':r['source_2026_sha256']} for r in read_jsonl('data/curated/amendments_2026.jsonl'))
    rows.extend({**r,'unit_kind':'explanation'} for r in read_jsonl('data/curated/explanations.jsonl') if r['scope']=='kuhp')
    pools={k:[u for u in rows if u['unit_kind']==k and not any((u['law_id'],p) in occupied for p in u['pdf_pages'])]
           for k in ['article','amendment_item','explanation']}
    rng=random.Random(SEED)
    for pool in pools.values():
        rng.shuffle(pool)
    selected=[];group_pages=set()
    def take(kind,count,predicate):
        eligible=[u for u in pools[kind] if predicate(u)]
        # Prespecified preference for bounded review cost; no OCR result used.
        eligible.sort(key=lambda u:(len(u.get('text',u.get('candidate_text','')))>1400,
                                    len(u.get('text',u.get('candidate_text','')))))
        chosen=[]
        for u in eligible:
            if any((u['law_id'],p) in group_pages for p in u['pdf_pages']):
                continue
            chosen.append(u);group_pages.update((u['law_id'],p) for p in u['pdf_pages'])
            if len(chosen)==count:
                break
        if len(chosen)!=count:
            raise ValueError('Insufficient disjoint sampling stratum: '+kind)
        selected.extend(chosen)
    # Six articles with visible candidate continuation, rather than header-only
    # trailing spans, guarantee actual cross-page coverage can be checked in gold.
    def cross(u):
        if len(u['pdf_pages'])<2:
            return False
        span=u['source_spans'][-1];lines=pages[u['law_id'],span['pdf_page']]['raw_text'].splitlines()
        marker=next((i for i,s in enumerate(lines) if re.fullmatch(r'\s*-\s*[0-9OIlLTr ]+\s*-\s*',s)),None)
        if marker is None:
            return False
        body=[]
        for line in lines[max(marker+1,span['line_start']-1):span['line_end']]:
            if re.match(r'^\s*(?:BAB|BUKU|Bagian|Paragraf|Pasal)\b',line):
                break
            body.append(line)
        return len(' '.join(body).split())>=12
    take('article',6,cross)
    take('article',6,lambda u:len(u['pdf_pages'])==1)
    take('amendment_item',6,lambda u:True)
    for law in ['UU-1-2023','UU-1-2026']:
        take('explanation',3,lambda u:u['law_id']==law and len(u['text'])>=60)
    save('holdout_selection_v2.json',{'seed':SEED,'units':selected,'count':24,
         'sampling_rule':'Page-disjoint strata; seeded tie order, prefer texts <=1400 characters then shortest. No OCR results inspected.',
         'excluded_development_and_prior_gold_pages':[list(k) for k in sorted(occupied)],
         'cross_page_candidate_units':sum(len(u['pdf_pages'])>1 for u in selected),
         'scope':'confirmation only; no audit-pool or full-corpus processing',
         'selection_script_sha256':digest(ROOT/'scripts/select_automation_holdout.py'),
         'supersedes':'holdout_selection.json; rejected at gold preparation, before OCR/comparison',
         'previous_exposed_units':['UU-1-2023:pasal-276','UU-1-2023:pasal-117'],
         'remaining_new_audit_pool_budget':70},True)
    save('candidate_freeze_v2.json',{'comparison_script_sha256':digest(ROOT/'scripts/compare_automation_v2.py'),
         'primary_script_sha256':digest(ROOT/'scripts/automation_v2.py'),
         'config_id':'200dpi-psm6','post_selection_tuning_allowed':False,
         'note':'Freeze before visual gold and unseen comparison. Development improvement is only 2.44%; efficiency gate still unproven.'},True)
    print([(u['unit_id'],u['pdf_pages'],len(u.get('text',u.get('candidate_text','')))) for u in selected])


if __name__=='__main__':
    main()
