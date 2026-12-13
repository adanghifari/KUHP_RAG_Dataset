"""Isolated V2 preparation, pattern diagnosis and direct PyMuPDF extraction.

No full-corpus OCR command is exposed. Old pilot and curated files are read-only.
"""
import argparse
from collections import Counter
from copy import deepcopy
import importlib
import json
from pathlib import Path
import re
import sys

from curation_common import ROOT, read_jsonl, write_jsonl, check_source, structural_number
from run_tesseract_pilot import digest, INPUTS

OUT=ROOT/'audit/automation_v2'
SEED=20261214


def save(name,value,frozen=False):
    path=OUT/name
    path.parent.mkdir(parents=True,exist_ok=True)
    if frozen and path.exists():
        if json.loads(path.read_text(encoding='utf8'))!=value:
            raise ValueError('Frozen V2 input changed: '+name)
        return
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf8'))


def load(name):
    return json.loads((OUT/name).read_text(encoding='utf8'))


def root_number(text):
    match=re.fullmatch(r"\s*(?:Pasal|Pasai|Pasa7)\s*([0-9OIlT ]+)\s*",text)
    return structural_number(match[1]) if match else None


def trim_header_prefix_spans(unit,pages):
    """Remove only trailing spans entirely above the printed page number.

    Requires the next real root heading to be the next article and no body
    between the page number and heading. Never removes actual continuation.
    """
    result=deepcopy(unit);kept=[];evidence=[]
    number=int(unit['unit_id'].rsplit('-',1)[1])
    for i,span in enumerate(unit['source_spans']):
        lines=pages[unit['law_id'],span['pdf_page']]['raw_text'].splitlines()
        markers=[j for j,s in enumerate(lines,1) if re.fullmatch(r'\s*-\s*\d+\s*-\s*',s)]
        headings=[j for j,s in enumerate(lines,1) if root_number(s)==number+1]
        can_trim=False
        for marker in markers:
            for heading in headings:
                if (i>0 and marker<heading and span['line_end']<heading and
                        not any(s.strip() for s in lines[marker:span['line_end']]) and
                        not any(s.strip() for s in lines[marker:heading-1])):
                    can_trim=True
        if can_trim:
            evidence.append({'rule_id':'trailing_header_prefix_v1','source_span':span,
                             'excluded_raw_lines':lines[span['line_start']-1:span['line_end']],
                             'reason':'Entire selected span precedes page number and next article heading; no continuation body.'})
        else:
            kept.append(span)
    if not kept:
        raise ValueError('Cannot remove the complete source unit')
    result['source_spans']=kept
    result['pdf_pages']=sorted({s['pdf_page'] for s in kept})
    return result,evidence


def pattern_tags(change):
    before,after=change['before'],change['after']
    tags=[]
    if re.search(r'\d|\b(?:Rp|kategori|Pasal|ayat|huruf)\b',before+' '+after,re.I):
        tags.append('numeric_or_reference_candidate')
    if re.sub(r'\s+','',before)==re.sub(r'\s+','',after):
        tags.append('intra_token_spacing_candidate')
    if re.search(r'\b(tidak|bukan|kecuali|tanpa|dan|atau)\b',before+' '+after,re.I):
        tags.append('negation_or_connector_candidate')
    return tags or ['lexical_or_punctuation_candidate']


def prepare():
    sources=check_source()
    original=json.loads((ROOT/'audit/tesseract_ind_pilot/baseline.json').read_text())
    for path,expected in original['input_sha256'].items():
        if digest(ROOT/path)!=expected:
            raise ValueError('Old baseline changed: '+path)
    target=[];excluded=[]
    def item(uid,kind,law,pages,parent,status,locator,**extra):
        return {'unit_id':uid,'unit_kind':kind,'law_id':law,'pdf_pages':pages,
                'source_sha256':sources[law]['sha256'],'official_url':sources[law]['official_url'],
                'parent_id':parent,'baseline_review_status':status,'input_record':locator,**extra}
    for u in read_jsonl('data/curated/normative_units.jsonl'):
        if u['unit_type']=='pasal':
            target.append(item(u['unit_id'],'article',u['law_id'],u['pdf_pages'],None,u['review_status'],
                               'data/curated/normative_units.jsonl',source_spans=u['source_spans']))
    for u in read_jsonl('data/curated/amendments_2026.jsonl'):
        target.append(item(u['item_id'],'amendment_item','UU-1-2026',u['source_2026_pdf_pages_visual'],None,
                           u['review_status'],'data/curated/amendments_2026.jsonl',
                           target_article=u['target_article'],operation=u['operation_verified'],
                           mapping_review_status=u['mapping_review_status']))
    for u in read_jsonl('data/curated/explanations.jsonl'):
        row=item(u['unit_id'],'explanation',u['law_id'],u['pdf_pages'],u['parent_id'],u['review_status'],
                 'data/curated/explanations.jsonl',scope=u['scope'],mapping_status=u['mapping_status'],
                 candidate_target_id=u['candidate_target_id'],source_spans=u['source_spans'],context=u['context'])
        if u['scope'] in {'kuhp','general'}:
            row['inclusion_reason']='KUHP explanation context' if u['scope']=='kuhp' else 'General explanation of included source law; kept separately'
            target.append(row)
        else:
            excluded.append({**row,'exclusion_reason':'Explanation of other provisions outside KUHP; raw archive retained'})
    assert len(target)==len({u['unit_id'] for u in target})==1758
    save('scope_manifest.json',{'sources':sources,'targets':target,'exclusions':excluded,
                              'counts':dict(Counter(u['unit_kind'] for u in target)),
                              'note':'Inventory only, not full-corpus processing or verification.'},True)
    save('baseline.json',{'input_sha256':{p:digest(ROOT/p) for p in INPUTS},
                         'previous_pilot_metrics_sha256':digest(ROOT/'audit/tesseract_ind_pilot/metrics.json'),
                         'plan_sha256':digest(ROOT/'plan/automation-verification-v2.md')},True)
    save('evaluation_protocol.json',{'seed':SEED,'development_units':72,'holdout_units':24,
         'holdout_composition':{'article':12,'amendment_item':6,'explanation':6},
         'holdout_minimum_cross_page':6,'agreement_audit_minimum':30,'agreement_pool_maximum':72,
         'audit_minimum_cross_page':6,'audit_maximum_cukup_jelas':6,'maximum_new_units':96,
         'split_policy':'Disjoint source-page/overlapping-content groups, exclude development and reused gold',
         'gold_policy':'Full visual gold before unseen comparisons; never majority-vote gold',
         'critical_misses_allowed':0,'false_agreements_allowed':0,'residual_reduction_minimum':0.25,
         'normalization':'NFC + line endings + inter-token whitespace; substantive characters retained',
         'full_corpus_requires_explicit_user_approval':True},True)
    rows=[]
    for split in ['calibration','holdout','extension']:
        rows.extend(r for r in read_jsonl(f'audit/tesseract_ind_pilot/{split}_unit_diffs.jsonl')
                    if r.get('config_id')=='200dpi-psm6')
    proof_path=OUT/'boundary_visual_reviews.jsonl'
    proven={r['unit_id'] for r in read_jsonl('audit/automation_v2/boundary_visual_reviews.jsonl')} if proof_path.exists() else set()
    diagnoses=[];patterns={}
    for row in rows:
        if row['comparison_class'] in {'machine_agreement','format_only'}:
            continue
        changes=row.get('differences',[])
        tags=sorted({t for c in changes for t in pattern_tags(c)})
        if row['comparison_class']=='missing_or_boundary':
            tags=['trailing_header_prefix']
        diagnoses.append({'unit_id':row['unit_id'],'law_id':row['law_id'],'pdf_pages':row['pdf_pages'],
                          'source_sha256':row['source_sha256'],'observed_class':row['comparison_class'],
                          'candidate_patterns':tags,'differences':changes,
                          'diagnosis_status':('boundary_root_cause_visually_confirmed' if row['unit_id'] in proven else
                                             'boundary_candidate_pending_visual_review') if not changes else 'cause_requires_development_analysis',
                          'decision':'Apply/test general boundary rule' if not changes else 'Diagnose systematic causes before residual referral',
                          'manual_residual_assigned':False})
        for c in changes:
            key=c['before'],c['after']
            pattern=patterns.setdefault(key,{'before':key[0],'after':key[1],'unit_ids':set(),'events':0})
            pattern['unit_ids'].add(row['unit_id']);pattern['events']+=1
    write_jsonl('audit/automation_v2/conflict_diagnoses.jsonl',diagnoses)
    save('conflict_patterns.json',{'conflict_units':len(diagnoses),'patterns':sorted(
        [{**p,'unit_ids':sorted(p['unit_ids']),'unit_count':len(p['unit_ids']),
          'automatic_substitution_allowed':False} for p in patterns.values()],key=lambda p:(-p['unit_count'],-p['events'],p['before']))})
    save('rule_registry.json',{'rules':[
        {'id':'literal_tsv_quotes_v2','state':'already_implemented_and_tested','action':'QUOTE_NONE parser; no text substitution'},
        {'id':'trailing_header_prefix_v1','state':'unit_tested_pending_pymupdf_integration',
         'action':'Drop trailing header-only span only with printed page number and next consecutive real heading',
         'visual_evidence':'boundary_visual_reviews.jsonl'},
        {'id':'direct_pymupdf_primary_v1','state':'implemented_dependency_preflight_required',
         'action':'Extract exact PyMuPDF words/coordinates; no substitution from OCR'},
        {'id':'substantive_normalization','state':'forbidden','action':'No O/0, l/1, numeric, negation, category or punctuation replacement'}]})
    if not (OUT/'execution_state.json').exists():
        save('execution_state.json',{'stage':'development_preflight','scope_inventory_complete':True,
             'conflicts_diagnosed_or_explicitly_uncertain':len(diagnoses),'full_corpus_executed':False,
             'holdout_selected':False,'holdout_evaluated':False,'full_corpus_gate':'NOT_PASSED'})
    print(json.dumps({'target_units':len(target),'excluded_other_provisions':len(excluded),
                      'counts':dict(Counter(u['unit_kind'] for u in target)),'conflicts':len(diagnoses)}))


def require_pymupdf():
    local=ROOT/'plan/tools/python'
    if local.is_dir():
        sys.path.insert(0,str(local))
    try:
        return importlib.import_module('pymupdf')
    except ImportError as error:
        raise RuntimeError('PyMuPDF unavailable. Install into plan/tools/python; do not replace primary with another PDF reader.') from error


def extract_primary_pages(pairs):
    """Extract only specified development pages, never enumerate the corpus."""
    pymupdf=require_pymupdf();sources=check_source();rows=[]
    for law in sorted({law for law,_ in pairs}):
        with pymupdf.open(ROOT/sources[law]['local_path']) as doc:
            for p in sorted({p for l,p in pairs if l==law}):
                page=doc[p-1]
                raw=page.get_text('text',sort=True)
                words=[{'x':w[0],'y':w[1],'w':w[2]-w[0],'h':w[3]-w[1],
                        't':w[4],'block':w[5],'line':w[6],'word':w[7]}
                       for w in page.get_text('words',sort=True)]
                rows.append({'law_id':law,'pdf_page':p,'source_sha256':sources[law]['sha256'],
                             'width':page.rect.width,'height':page.rect.height,'raw_text':raw,'words':words,
                             'primary_engine':'PyMuPDF','engine_version':pymupdf.__version__})
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['prepare','primary-development'])
    args=parser.parse_args()
    if args.stage=='prepare':
        prepare()
    else:
        old=read_jsonl('audit/tesseract_ind_pilot/pages.jsonl')+read_jsonl('audit/tesseract_ind_pilot/extension_pages.jsonl')
        pairs={(r['identity']['law_id'],r['identity']['pdf_page']) for r in old}
        try:
            rows=extract_primary_pages(pairs)
        except RuntimeError as error:
            save('dependency_preflight.json',{'result':'BLOCKED','python_executable':sys.executable,
                 'dependency':'pymupdf','reason':str(error),'cause':str(error.__cause__),
                 'local_target':str(ROOT/'plan/tools/python'),'fallback_reader_used':False})
            state=load('execution_state.json')
            state.update(stage='direct_primary_integration',status='blocked_dependency',
                         blocker='PyMuPDF unavailable; installation failed',
                         development_integration_complete=False,holdout_evaluated=False,
                         full_corpus_executed=False,full_corpus_gate='NOT_PASSED')
            save('execution_state.json',state)
            print(str(error),file=sys.stderr)
            raise SystemExit(2)
        write_jsonl('audit/automation_v2/primary_development_pages.jsonl',rows)
        print('Direct PyMuPDF development pages: '+str(len(rows)))


if __name__=='__main__':
    main()
