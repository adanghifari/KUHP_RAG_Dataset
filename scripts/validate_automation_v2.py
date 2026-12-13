"""Validate preparation evidence without treating a dependency blocker as a passed gate."""
from collections import Counter

from automation_v2 import OUT, ROOT, load, save, trim_header_prefix_spans
from curation_common import read_jsonl, check_source
from run_tesseract_pilot import digest


def require(value,message):
    if not value:
        raise ValueError(message)


def validate():
    sources=check_source();scope=load('scope_manifest.json');baseline=load('baseline.json')
    for name,expected in baseline['input_sha256'].items():
        require(digest(ROOT/name)==expected,'Baseline changed: '+name)
    require(digest(ROOT/'plan/automation-verification-v2.md')==baseline['plan_sha256'],'Approved plan changed')
    require(digest(ROOT/'audit/tesseract_ind_pilot/metrics.json')==baseline['previous_pilot_metrics_sha256'],'Previous pilot changed')
    targets=scope['targets']
    require(len(targets)==len({u['unit_id'] for u in targets})==1758,'Inventory missing/duplicate')
    require(dict(Counter(u['unit_kind'] for u in targets))==scope['counts'],'Inventory counts changed')
    require(len(scope['exclusions'])==24 and all(r['exclusion_reason'] for r in scope['exclusions']),'Silent exclusion')
    for u in targets+scope['exclusions']:
        src=sources[u['law_id']]
        require(u['source_sha256']==src['sha256'] and u['official_url']==src['official_url'],'Source provenance differs')
        require(all(1<=p<=src['pdf_pages'] for p in u['pdf_pages']),'Page outside source')
    diagnoses=read_jsonl('audit/automation_v2/conflict_diagnoses.jsonl')
    require(len(diagnoses)==len({r['unit_id'] for r in diagnoses})==40,'Diagnostic coverage')
    require(all(not r['manual_residual_assigned'] for r in diagnoses),'Premature residual referral')
    reviews=read_jsonl('audit/automation_v2/boundary_visual_reviews.jsonl')
    repairs=read_jsonl('audit/automation_v2/boundary_repairs.jsonl')
    require(len(reviews)==len(repairs)==4,'Boundary evidence coverage')
    pages={(p['law_id'],p['pdf_page']):p for p in read_jsonl('data/pages/UU-1-2023.jsonl')}
    units={u['unit_id']:u for u in read_jsonl('data/curated/normative_units.jsonl')}
    for r in repairs:
        fixed,evidence=trim_header_prefix_spans(units[r['unit_id']],pages)
        require(fixed['source_spans']==r['after'] and evidence==r['excluded'],'Non-reproducible boundary repair')
        require(not r['applied_to_curated'],'Pilot correction unexpectedly promoted')
    for r in reviews:
        require(r['source_sha256']==sources[r['law_id']]['sha256'] and r['review_scope'],'Missing boundary provenance')
        for im in r['images']:
            require(digest(ROOT/im['path'])==im['sha256'],'Visual evidence changed')
    state=load('execution_state.json')
    require(not state['full_corpus_executed'] and state['full_corpus_gate']=='NOT_PASSED','Unexpected full-corpus execution/approval')
    require(not (ROOT/'data/rag/active_chunks.jsonl').exists(),'Unexpected active index')
    return {'result':'PASS preparation structure/provenance only',
            'target_units':len(targets),'conflict_records':len(diagnoses),'boundary_repairs_reproduced':len(repairs),
            'baseline_unchanged':True,'primary_integration_tested':bool(state.get('primary_integration_tested')),
            'holdout_evaluated':bool(state.get('holdout_evaluated')),
            'full_corpus_gate':'NOT_PASSED','blocker':state.get('blocker')}


if __name__=='__main__':
    result=validate();save('preparation_validation.json',result)
    print(result)
