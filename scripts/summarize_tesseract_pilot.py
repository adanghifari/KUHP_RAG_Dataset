"""Rebuild pilot decisions and descriptive metrics from frozen evidence, never curated data."""
from collections import Counter
import hashlib
import json

from curation_common import ROOT, read_jsonl, write_jsonl
from run_tesseract_pilot import OUT, digest, write_json
from compare_tesseract_units import diff, errors, normalize

PREFIX = 'audit/tesseract_ind_pilot/'
AGREEMENT = {'machine_agreement', 'format_only'}


def load(name):
    return json.loads((OUT/name).read_text(encoding='utf8'))


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def main():
    cfg=load('chosen_config.json')['config_id']
    initial=load('selection.json')['units']
    extension=[u for u in load('extension_selection.json')['units']
               if u['batch']<=load('extension_progress.json')['batches_completed']]
    units={u['unit_id']:u for u in initial+extension}
    gold={u['unit_id']:u['gold_text'] for u in initial if u.get('gold_text') is not None}
    references={uid:PREFIX+'selection.json#'+uid for uid in gold}
    for row in read_jsonl(PREFIX+'visual_findings.jsonl'):
        gold[row['unit_id']]=row['text']
        references[row['unit_id']]=PREFIX+'visual_findings.jsonl#'+row['unit_id']
    sample=read_jsonl(PREFIX+'agreement_sample.jsonl')
    for row in sample:
        if row['unit_id'] not in gold:
            gold[row['unit_id']]=row['reference_text']
            references[row['unit_id']]=PREFIX+'agreement_sample.jsonl#'+row['unit_id']
    all_rows=sum((read_jsonl(PREFIX+s+'_unit_diffs.jsonl')
                  for s in ['calibration','holdout','extension']),[])
    paired={c:{r['unit_id']:r for r in all_rows if r.get('config_id')==c}
            for c in [cfg,'windows_en_US']}
    for rows in paired.values():
        if set(rows)!=set(units):
            raise ValueError('Incomplete paired denominator')
    adjudications=[];corrections=[];quarantine=[]
    for uid, unit in units.items():
        row=paired[cfg][uid]
        decision={'unit_id':uid,'law_id':unit['law_id'],'source_sha256':unit['source_sha256'],
                  'pdf_pages':unit['pdf_pages'],'split':unit['split'],'config_id':cfg,
                  'comparison_class':row['comparison_class'],'reviewed_at':'2026-12-13',
                  'reviewer':'OpenAI assistant (visual PDF review)',
                  'scope':'pilot evidence only; global curated status unchanged',
                  'comparison_record':PREFIX+unit['split']+'_unit_diffs.jsonl#'+uid}
        if uid in gold and row['comparison_class']!='missing_or_boundary':
            primary=diff(row['raw_primary'],gold[uid]); secondary=diff(row['raw_secondary'],gold[uid])
            a=bool(primary['differences']);b=bool(secondary['differences'])
            cause=('both_differ_from_gold' if a and b else 'primary_only_error' if a else
                   'secondary_only_difference' if b else 'both_match_visual_gold')
            decision.update(review_status='verified_source',reference_evidence=references[uid],
                            reference_sha256=sha(gold[uid]),text=gold[uid],
                            primary_to_gold=primary['differences'],secondary_to_gold=secondary['differences'],
                            difference_cause=cause,alignment_status='visually_checked_against_gold_evidence',
                            reason='Complete visual transcription evidence adjudicates this pilot unit; raw candidates retained.')
            before=unit.get('original_candidate_text',unit['candidate_text'])
            candidate_diff=diff(before,gold[uid])
            if candidate_diff['differences']:
                corrections.append({**decision,'before':before,'after':gold[uid],
                                    'differences':candidate_diff['differences'],
                                    'before_sha256':sha(before),'after_sha256':sha(gold[uid]),
                                    'applied_to_curated':False})
        else:
            decision.update(review_status='quarantined',alignment_status=row['alignment_status'] if 'alignment_status' in row else 'unresolved',
                            reason=row.get('reason','Meaningful OCR difference remains without a complete visual transcription; no majority-vote correction.'))
            quarantine.append(decision)
        adjudications.append(decision)
    write_jsonl(PREFIX+'adjudications.jsonl',adjudications)
    write_jsonl(PREFIX+'corrections.jsonl',corrections)
    write_jsonl(PREFIX+'quarantine.jsonl',quarantine)
    cohorts={}
    sample_ids={r['unit_id'] for r in sample}
    for split,ids in [('all',set(units))]+[(s,{u['unit_id'] for u in units.values() if u['split']==s})
                                           for s in ['calibration','holdout','extension']]:
        cohorts[split]={}
        for c,lookup in paired.items():
            rows=[lookup[i] for i in sorted(ids)]
            review_ids={r['unit_id'] for r in rows if r['comparison_class'] not in AGREEMENT}
            cohorts[split][c]={'units':len(ids),'classes':dict(Counter(r['comparison_class'] for r in rows)),
                              'review_queue':len(review_ids),'queue_with_shared_agreement_audit':len(review_ids | (sample_ids & ids))}
        old=cohorts[split]['windows_en_US']['review_queue'];new=cohorts[split][cfg]['review_queue']
        cohorts[split]['queue_reduction_fraction']=1-new/old if old else None
    coverage={}
    for c,lookup in paired.items():
        coverage[c]={}
        for split in ['calibration','holdout']:
            rows=[r for r in lookup.values() if r['split']==split]
            known=[e for r in rows for e in diff(r['raw_primary'],gold[r['unit_id']])['differences']]
            missed=[{'unit_id':r['unit_id'],**e} for r in rows
                    for e in r['known_error_coverage']['missed_error_spans']]
            critical=[e for e in known if e['risk']=='critical_text']
            coverage[c][split]={'known_token_error_spans':len(known),'detected_token_error_spans':len(known)-len(missed),
                                'critical_known_spans':len(critical),'critical_missed_spans':sum(e['risk']=='critical_text' for e in missed),
                                'token_overlap_recall':1-len(missed)/len(known) if known else None,'missed_spans':missed}
    pages=read_jsonl(PREFIX+'pages.jsonl')+read_jsonl(PREFIX+'extension_pages.jsonl')
    unique={json.dumps(r['identity'],sort_keys=True):r for r in pages}
    legacy={r['unit_id']:r for r in read_jsonl('audit/ocr_crosscheck.jsonl') if r['unit_id'] in units and units[r['unit_id']]['unit_kind']=='article'}
    article_ids=set(legacy)
    legacy_stats={'article_units':len(legacy),'legacy_windows_differing_units':sum(r['difference_count']>0 for r in legacy.values()),
                  'same_geometry_windows_review':sum(paired['windows_en_US'][i]['comparison_class'] not in AGREEMENT for i in article_ids),
                  'same_geometry_ind_review':sum(paired[cfg][i]['comparison_class'] not in AGREEMENT for i in article_ids),
                  'note':'Old Windows diagnostic used different layout exclusions. Full original corpus 518/624 is not this pilot denominator.'}
    summary={'scope':{'unique_units':len(units),'initial_units':len(initial),'extension_units':len(extension),
                       'kinds':dict(Counter(u['unit_kind'] for u in units.values())),
                       'visual_gold_initial':sum(u['unit_id'] in gold for u in initial),'visual_gold_total':len(gold),
                       'review_status_pilot_only':dict(Counter(r['review_status'] for r in adjudications))},
             'config_id':cfg,'cohorts':cohorts,'legacy_articles':legacy_stats,
             'calibration_cer_wer':load('calibration_metrics.json'),'exposed_holdout_cer_wer':load('holdout_metrics.json'),
             'known_error_token_overlap':coverage,
             'difference_causes_gold_only':dict(Counter(r['difference_cause'] for r in adjudications if 'difference_cause' in r)),
             'agreement_audit':{'pool':load('agreement_selection.json')['frame_count'],'sample':len(sample),
                                'prior_visual_reused':sum(r['prior_visual_available'] for r in sample),
                                'new_visual_reviews':sum(not r['prior_visual_available'] for r in sample),
                                'false_agreements':sum(r['result']=='false_agreement' for r in sample),
                                'note':'Purposive pilot; reused gold and short explanations. No population error-rate guarantee.'},
             'compute':{'unique_source_pages':len({(r['identity']['law_id'],r['identity']['pdf_page']) for r in unique.values()}),
                        'unique_page_configurations':len(unique),'failed_page_configurations':sum(r['process_status']!='success' for r in unique.values()),
                        'sum_ocr_seconds':sum(r.get('ocr_seconds',0) for r in unique.values()),
                        'sum_recorded_render_seconds':sum(r.get('render_seconds',0) for r in unique.values()),
                        'initial_ocr_pool_wall_seconds':load('ocr_run.json')['wall_seconds_this_invocation'],
                        'extension_original_wall_seconds':None,'human_review_seconds':None,
                        'note':'Duration sums are process totals, not wall time or person-hours; initial wall excludes bbox extraction and visual review. Extension wall not recorded.'},
             'corrections_not_applied':len(corrections),'quarantined_units':len(quarantine),
             'decision':'pilot_complete_inconclusive_for_full_corpus',
             'limitations':['Holdout exposed before TSV parser/risk-label repair; fresh untouched confirmation required.',
                            'Four shared geometry failures are quarantined and included in both paired review queues.',
                            'No elapsed human review timing: queue reduction is a proxy, not measured time saving.',
                            'User-supplied float ind model hashed; upstream release/commit not independently authenticated.',
                            'Windows 120dpi en-US versus Tesseract 200dpi ind compares pipelines, not language alone.',
                            'No promotion of global curated units, legal snapshot, or active RAG index.']}
    write_json('metrics.json',summary)
    repair=load('parser_repair.json')
    write_json('chosen_config_revalidated.json',{'config_id':cfg,'unchanged_from_original_choice':True,
               'comparison_script_sha256':digest(ROOT/'scripts/compare_tesseract_units.py'),
               'current_calibration_metrics_sha256':digest(OUT/'calibration_metrics.json'),
               'original_selection_evidence':'chosen_config.json','repair_evidence':'parser_repair.json',
               'holdout_status':'exposed_descriptive_only','note':repair['holdout_note']})
    write_json('pending_visual_transcriptions.json',[])
    write_json('execution_state.json',{'stage':'pilot_report','status':'completed_with_limitations',
               'experiment_executed':True,'sample_units':len(units),'gold_available':len(gold),
               'gold_pending_initial':0,'agreement_visual_sample':len(sample),'quarantined_units':len(quarantine),
               'decision':summary['decision'],'next':'Fresh untouched confirmation and timed human review before proposing full-corpus execution; see REPORT.md.'})
    print(json.dumps({k:summary[k] for k in ['scope','cohorts','agreement_audit','compute','decision']},indent=2))


if __name__=='__main__':
    main()
