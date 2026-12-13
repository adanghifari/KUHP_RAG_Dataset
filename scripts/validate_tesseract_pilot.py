"""Validate bounded pilot provenance, complete denominators and evidence-based decisions."""
import hashlib
import json
from pathlib import Path

from curation_common import ROOT, read_jsonl
from run_tesseract_pilot import OUT, digest, write_json
from compare_tesseract_units import diff, normalize
from summarize_tesseract_pilot import load, PREFIX, AGREEMENT, sha

CLASSES=AGREEMENT | {'critical_text','ordinary_text','missing_or_boundary'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_row(row, unit, sources):
    require(row['unit_id']==unit['unit_id'],'Comparison ID mismatch')
    require(row['law_id']==unit['law_id'],'Comparison law mismatch')
    require(row['source_sha256']==sources[unit['law_id']]['sha256'],'Comparison source hash mismatch')
    require(row['pdf_pages']==unit['pdf_pages'],'Comparison page span mismatch')
    require(all(1<=p<=sources[unit['law_id']]['pdf_pages'] for p in row['pdf_pages']),'Page outside source')
    require(row['comparison_class'] in CLASSES,'Unknown comparison class')
    require(row['review_status'] in {'needs_review','quarantined'},'Comparison automatically promoted')
    if row['comparison_class']=='missing_or_boundary':
        require(row['review_status']=='quarantined','Failed comparison is not quarantined')
    else:
        expected=diff(row['raw_primary'],row['raw_secondary'])
        require(expected['comparison_class']==row['comparison_class'],'Stale comparison class')
        require(expected['differences']==row['differences'],'Stale diff spans')
        require(bool(row['regions']),'Missing geometric provenance')


def validate():
    baseline=load('baseline.json');sources=baseline['source_manifest']
    for path,expected in baseline['input_sha256'].items():
        require(digest(ROOT/path)==expected,'Baseline was changed: '+path)
    for law,src in sources.items():
        require(digest(ROOT/src['local_path'])==src['sha256'],'Source PDF changed: '+law)
    selection=load('selection.json')
    require(selection['selection_script_sha256']==digest(ROOT/'scripts/run_tesseract_pilot.py'),'Frozen selection implementation changed')
    initial=selection['units'];progress=load('extension_progress.json')
    extra=[u for u in load('extension_selection.json')['units'] if u['batch']<=progress['batches_completed']]
    units={u['unit_id']:u for u in initial+extra}
    require(len(initial)==48 and len(units)==len(initial)+len(extra)<=120,'Pilot selection duplicates/size')
    require(all(sum(u['split']==s for u in initial)==24 for s in ['calibration','holdout']),'Initial split coverage')
    cfg=load('chosen_config.json')['config_id'];repair=load('parser_repair.json')
    require(repair['config_id']==cfg and repair['current_comparison_script_sha256']==digest(ROOT/'scripts/compare_tesseract_units.py'),'Undocumented post-selection change')
    require(load('chosen_config_revalidated.json')['holdout_status']=='exposed_descriptive_only','Exposed holdout misrepresented')
    settings=load('environment.json')
    require(digest(ROOT/'plan/tools/tessdata/ind.traineddata')==settings['model_sha256'],'Model changed')
    require(digest(Path(settings['tesseract']))==settings['binary_sha256'],'Tesseract binary changed')
    require(digest(Path(settings['pdftoppm']))==settings['renderer_sha256'],'Renderer changed')
    initial_pages=read_jsonl(PREFIX+'pages.jsonl');extra_pages=read_jsonl(PREFIX+'extension_pages.jsonl')
    expected={(u['law_id'],p,c) for u in initial for p in u['pdf_pages']
              for c in ['200dpi-psm3','200dpi-psm6','300dpi-psm3','300dpi-psm6']}
    actual={(r['identity']['law_id'],r['identity']['pdf_page'],r['config_id']) for r in initial_pages}
    require(actual==expected and len(actual)==len(initial_pages),'Missing/duplicate initial page configuration')
    expected_extra={(u['law_id'],p,cfg) for u in extra for p in u['pdf_pages']}
    require({(r['identity']['law_id'],r['identity']['pdf_page'],r['config_id']) for r in extra_pages}==expected_extra,'Extension page coverage')
    for row in initial_pages+extra_pages:
        identity=row['identity'];key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()[:20]
        require(identity['source_sha256']==sources[identity['law_id']]['sha256'],'OCR source identity')
        require(identity['language']=='ind' and identity['oem']==1,'OCR language/engine')
        require(identity['model_sha256']==settings['model_sha256'],'OCR model identity')
        require(row['process_status']=='success' and row.get('tsv_parser_version')==2,'Failed/stale OCR parser')
        for name,h in row['cache_file_sha256'].items():
            require(digest(ROOT/'plan/pilot-cache/ocr'/key/name)==h,'Raw cache changed: '+name)
        image=ROOT/'plan/pilot-cache/images'/identity['law_id']/f"p{identity['pdf_page']:03}-{identity['dpi']}dpi.png"
        require(digest(image)==row['image_sha256'],'Render image changed')
    rows=sum((read_jsonl(PREFIX+s+'_unit_diffs.jsonl') for s in ['calibration','holdout','extension']),[])
    for row in rows:
        validate_row(row,units[row['unit_id']],sources)
    for config in [cfg,'windows_en_US']:
        selected=[r for r in rows if r['config_id']==config]
        require(len(selected)==len(units) and {r['unit_id'] for r in selected}==set(units),'Incomplete paired denominator')
    gold={u['unit_id']:u['gold_text'] for u in initial if u.get('gold_text') is not None}
    findings=read_jsonl(PREFIX+'visual_findings.jsonl')
    for f in findings:
        require(f['source_sha256']==sources[f['law_id']]['sha256'] and f['reviewer'] and f['reviewed_at'],'Incomplete visual evidence')
        gold[f['unit_id']]=f['text']
    sample=read_jsonl(PREFIX+'agreement_sample.jsonl');sample_selection=load('agreement_selection.json')
    require(len(sample)==len({r['unit_id'] for r in sample})==30,'Agreement sample size/duplicates')
    require([r['unit_id'] for r in sample]==[r['unit_id'] for r in sample_selection['units']],'Agreement selection changed')
    chosen={r['unit_id']:r for r in rows if r['config_id']==cfg}
    for r in sample:
        comparison=chosen[r['unit_id']]
        require(comparison['comparison_class'] in AGREEMENT,'Non-agreement sampled as agreement')
        require(sha(comparison['raw_primary'])==r['candidate_sha256'],'Sample candidate changed')
        require(sha(r['reference_text'])==r['reference_sha256'],'Sample reference changed')
        require(r['boundary_checked'] and r['reviewer'] and r['reference_evidence'],'Missing sample visual evidence')
        for im in r['images']:
            require(digest(ROOT/im['path'])==im['sha256'],'Visual evidence image changed')
        require(diff(comparison['raw_primary'],r['reference_text'])['differences']==r['escaped_differences'],'False agreement evidence stale')
        if r['prior_visual_available']:
            require(normalize(gold[r['unit_id']])==normalize(r['reference_text']),'Reused visual gold changed')
        else:
            require(r['images'],'Novel sample lacks image evidence')
            gold[r['unit_id']]=r['reference_text']
    decisions=read_jsonl(PREFIX+'adjudications.jsonl')
    require(len(decisions)==len(units) and {r['unit_id'] for r in decisions}==set(units),'Decision coverage')
    for d in decisions:
        require(d['review_status'] in {'verified_source','quarantined'},'Invalid pilot review status')
        require(d['comparison_class']==chosen[d['unit_id']]['comparison_class'],'Decision comparison class changed')
        if d['review_status']=='verified_source':
            require(d['unit_id'] in gold and sha(gold[d['unit_id']])==d['reference_sha256'],'Promotion without visual gold')
            require(d['text']==gold[d['unit_id']] and d['reference_evidence'],'Decision differs from visual evidence')
        else:
            require(d.get('reason'),'Quarantine lacks reason')
    quarantine=read_jsonl(PREFIX+'quarantine.jsonl')
    require({r['unit_id'] for r in quarantine}=={r['unit_id'] for r in decisions if r['review_status']=='quarantined'},'Quarantine coverage')
    for c in read_jsonl(PREFIX+'corrections.jsonl'):
        require(not c['applied_to_curated'] and c['after']==gold[c['unit_id']],'Correction lacks reference')
        require(c['differences']==diff(c['before'],c['after'])['differences'],'Correction diff changed')
    require(not (ROOT/'data/rag/active_chunks.jsonl').exists(),'Unexpected active RAG index')
    return {'result':'PASS: pilot provenance/structure; no claim of legal validity',
            'unique_units':len(units),'initial_page_configurations':len(initial_pages),
            'extension_page_configurations':len(extra_pages),'agreement_sample':len(sample),
            'visual_gold':len(gold),'quarantined':len(quarantine),'baseline_unchanged':True,
            'holdout_status':'exposed_descriptive_only','full_corpus_approved':False}


if __name__=='__main__':
    result=validate();write_json('validation.json',result)
    print(json.dumps(result,indent=2))
