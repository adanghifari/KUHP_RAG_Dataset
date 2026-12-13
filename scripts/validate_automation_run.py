"""Validate frozen confirmation and exposed regression without approving full corpus."""
import hashlib
import json

from automation_v2 import ROOT, OUT, load, save
from curation_common import read_jsonl
from run_tesseract_pilot import digest
from validate_automation_v2 import validate as validate_preparation, require
from compare_tesseract_units import diff


def validate():
    validate_preparation()
    f=load('holdout_gold_freeze.json');c=load('candidate_freeze_v2.json');s=load('holdout_selection_v2.json')
    require(digest(OUT/'holdout_selection_v2.json')==f['selection_sha256'],'Holdout selection changed')
    require(digest(OUT/'holdout_gold.jsonl')==f['gold_sha256'],'Gold changed')
    require(digest(OUT/'frozen/compare_candidate_v2.py')==c['comparison_script_sha256'],'Frozen candidate snapshot changed')
    require(digest(ROOT/'scripts/automation_v2.py')==c['primary_script_sha256'],'Frozen primary adapter changed')
    require(digest(ROOT/'scripts/select_automation_holdout.py')==s['selection_script_sha256'],'Frozen sampling implementation changed')
    gold=read_jsonl('audit/automation_v2/holdout_gold.jsonl')
    require(len(gold)==len({r['unit_id'] for r in gold})==24,'Gold coverage')
    excluded={tuple(k) for k in s['excluded_development_and_prior_gold_pages']}
    selected={(u['law_id'],p) for u in s['units'] for p in u['pdf_pages']}
    require(not selected.intersection(excluded),'Development/confirmation page leakage')
    require(sum(r['genuine_cross_page'] for r in gold)>=6,'Cross-page gold coverage')
    for r in gold:
        require(hashlib.sha256(r['text'].encode()).hexdigest()==r['text_sha256'],'Gold text hash')
        for im in r['images']:require(digest(ROOT/im['path'])==im['sha256'],'Gold image hash')
    primary=read_jsonl('audit/automation_v2/primary_holdout_pages.jsonl')
    require({(r['law_id'],r['pdf_page']) for r in primary}==selected,'Primary page coverage')
    environment=load('environment_v2.json')
    require(all(r['primary_engine']=='PyMuPDF' and r['engine_version']==environment['pymupdf_version'] for r in primary),'Wrong primary engine')
    for name,h in environment['module_sha256'].items():
        require(digest(ROOT/name)==h,'PyMuPDF module changed')
    pages=read_jsonl('audit/automation_v2/holdout_pages.jsonl')
    require(len(pages)==len(selected)==30,'OCR page coverage')
    for r in pages:
        require(r['process_status']=='success' and r.get('tsv_parser_version')==2,'Failed OCR/stale parser')
        identity=r['identity'];key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()[:20]
        for name,h in r['cache_file_sha256'].items():
            require(digest(ROOT/'plan/pilot-cache/ocr'/key/name)==h,'OCR raw cache changed')
        image=ROOT/'plan/pilot-cache/images'/identity['law_id']/f"p{identity['pdf_page']:03}-{identity['dpi']}dpi.png"
        require(digest(image)==r['image_sha256'],'OCR image changed')
    comparisons=read_jsonl('audit/automation_v2/holdout_comparisons.jsonl')
    for mode in ['baseline','candidate']:
        subset=[r for r in comparisons if r['mode']==mode]
        require(len(subset)==len({r['unit_id'] for r in subset})==24,'Paired confirmation denominator')
    regressions=read_jsonl('audit/automation_v2/v3_regression_comparisons.jsonl')
    require(len(regressions)==len({r['unit_id'] for r in regressions})==96,'Regression denominator')
    for r in comparisons+regressions:
        if r['comparison_class']!='missing_or_boundary':
            require(diff(r['raw_primary'],r['raw_secondary'])['comparison_class']==r['comparison_class'],'Comparison class stale')
    decisions=read_jsonl('audit/automation_v2/v3_evaluation_decisions.jsonl')
    require(len(decisions)==96,'Decision coverage')
    for d in decisions:
        if d['review_status']=='verified_source':
            require(d['comparison_class'] not in {'machine_agreement','format_only'},'Agreement auto-promoted')
            require(d.get('reference') and not d['applied_to_curated'],'Missing visual evidence/unexpected promotion')
        if d['conflict_resolution']=='unresolved':require(d['review_status']=='quarantined','Unresolved conflict hidden')
    require(load('v3_regression_metrics.json')['evaluation_role'].startswith('Regression'),'Exposed set mislabeled')
    return {'result':'PASS artifact provenance/consistency; full-corpus gate NOT PASSED',
            'confirmation_units':24,'confirmation_ocr_pages':30,'regression_units':96,
            'baseline_unchanged':True,'independent_v3_confirmation':False,'full_corpus_approved':False}


if __name__=='__main__':
    result=validate();save('run_validation.json',result);print(result)
