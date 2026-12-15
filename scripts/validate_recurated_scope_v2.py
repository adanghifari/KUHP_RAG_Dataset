from __future__ import annotations
import argparse, hashlib, json
from collections import Counter
from pathlib import Path

EXPECTED_SOURCE={
 'UU-1-2023':'975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0',
 'UU-1-2026':'30093fb70627df6a22327bb58a959502634d4efc110cd931291dd135b6eef389',
}

def sha_bytes(value:bytes)->str:return hashlib.sha256(value).hexdigest()
def sha_file(path:Path)->str:return sha_bytes(path.read_bytes())
def j(path:Path):return json.loads(path.read_text(encoding='utf-8'))
def jl(path:Path):return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]
def fail(msg):raise SystemExit('FAIL: '+msg)
def main():
 p=argparse.ArgumentParser(description='Validate source-backed scope recuration v2 integrity; does not approve active RAG.')
 p.add_argument('--root',type=Path,default=Path('.'));a=p.parse_args();root=a.root.resolve();out=root/'audit'/'recuration_v2'
 m=j(out/'manifest.json');scope=j(out/'scope_manifest_v2.json');base=j(root/'audit'/'automation_v2'/'scope_manifest.json')
 base_path=root/'audit'/'automation_v2'/'scope_manifest.json';source_manifest=j(root/'source_manifest.json')
 targets=scope.get('targets',[]);base_targets=base.get('targets',[]);by={x.get('unit_id'):x for x in targets}
 recs=jl(out/'recurated_explanations.jsonl');rec_by={x['unit_id']:x for x in recs}
 proofs=jl(out/'source_review_evidence.jsonl');proof_by={x['unit_id']:x for x in proofs}
 amendment_text_recs=jl(out/'recurated_amendments_2026.jsonl') if (out/'recurated_amendments_2026.jsonl').exists() else []
 amendment_text_by={x['item_id']:x for x in amendment_text_recs}
 amendment_text_proofs=jl(out/'amendment_text_review_evidence_v2.jsonl') if (out/'amendment_text_review_evidence_v2.jsonl').exists() else []
 amendment_text_proof_by={x['unit_id']:x for x in amendment_text_proofs}
 norm_recs=jl(out/'recurated_normative_units_v2.jsonl') if (out/'recurated_normative_units_v2.jsonl').exists() else []
 norm_by={x['unit_id']:x for x in norm_recs}
 norm_proofs=jl(out/'normative_review_evidence_v2.jsonl') if (out/'normative_review_evidence_v2.jsonl').exists() else []
 norm_proof_by={x['unit_id']:x for x in norm_proofs}
 aliases=jl(out/'supersession_map.jsonl');resolutions=jl(out/'hold_resolutions.jsonl')
 mappings=jl(out/'mapping_reconciliation_v2.jsonl')
 source_reviews=jl(root/'audit'/'full_corpus_v1'/'source_reviews.jsonl')
 retractions=jl(root/'audit'/'full_corpus_v1'/'source_review_retractions.jsonl')
 page_rows=jl(root/'audit'/'full_corpus_v1'/'primary_pages.jsonl');page_by={(x['law_id'],x['pdf_page']):x for x in page_rows}
 normative={x['unit_id']:x for x in jl(root/'data'/'curated'/'normative_units.jsonl')}
 amendments={x['item_id']:x for x in jl(root/'data'/'curated'/'amendments_2026.jsonl')}
 checks=[]
 def check(name,ok,observed=None,expected=None):checks.append({'name':name,'status':'PASS' if ok else 'FAIL','observed':observed,'expected':expected})
 actual_base_hash=sha_file(base_path)
 check('base frozen scope hash unchanged',actual_base_hash==m['base_scope_sha256'],actual_base_hash,m['base_scope_sha256'])
 actual_scope_hash=sha_file(out/'scope_manifest_v2.json')
 check('recurated scope manifest hash',actual_scope_hash==m['recurated_scope_sha256'],actual_scope_hash,m['recurated_scope_sha256'])
 check('v2 explicitly not active',m.get('status')=='prepared_not_active' and scope.get('recuration',{}).get('status')=='prepared_not_active',m.get('status'),'prepared_not_active')
 check('scope count and unique ids',len(targets)==1759 and len(by)==len(targets),{'rows':len(targets),'unique_ids':len(by)},1759)
 counts=dict(Counter(x['unit_kind'] for x in targets))
 check('scope kind counts',counts=={'article':624,'amendment_item':55,'explanation':1080},counts,{'article':624,'amendment_item':55,'explanation':1080})
 statuses=dict(Counter(x.get('baseline_review_status') for x in targets))
 check('current status counts reconcile',statuses==m.get('status_counts') and sum(statuses.values())==len(targets),statuses,m.get('status_counts'))
 check('no machine status assigned',statuses.get('machine_agreement',0)==0,statuses.get('machine_agreement',0),0)
 expected_recs=m.get('canonical_recurated_units')
 check('canonical explanation/evidence ID coverage',len(recs)==expected_recs and len(rec_by)==expected_recs and set(rec_by)==set(proof_by),{'records':len(recs),'proofs':len(proofs),'unique_records':len(rec_by),'same_ids':set(rec_by)==set(proof_by)},expected_recs)
 expected_amendment_texts=m.get('recurated_amendment_text_records',0)
 check('2026 amendment text/evidence ID coverage',len(amendment_text_recs)==expected_amendment_texts and len(amendment_text_by)==expected_amendment_texts and set(amendment_text_by)==set(amendment_text_proof_by),{'records':len(amendment_text_recs),'proofs':len(amendment_text_proofs),'unique_records':len(amendment_text_by),'same_ids':set(amendment_text_by)==set(amendment_text_proof_by)},expected_amendment_texts)
 expected_norm=m.get('recurated_normative_records',0)
 check('recurated normative/evidence ID coverage',len(norm_recs)==expected_norm and len(norm_by)==expected_norm and set(norm_by)==set(norm_proof_by)=={x.get('unit_id') for x in norm_proofs}, {'records':len(norm_recs),'proofs':len(norm_proofs),'unique_records':len(norm_by),'same_ids':set(norm_by)==set(norm_proof_by)},expected_norm)
 expected_aliases=m.get('supersession_records')
 check('supersession records are unique',len(aliases)==expected_aliases and len({x['old_unit_id'] for x in aliases})==expected_aliases,len(aliases),expected_aliases)
 base_ids={x['unit_id'] for x in base_targets};alias_by={x['old_unit_id']:x for x in aliases}
 check('superseded ids exist in frozen scope',all(x['old_unit_id'] in base_ids for x in aliases),[x['old_unit_id'] for x in aliases if x['old_unit_id'] not in base_ids],[])
 hold_ids={x['unit_id'] for x in jl(root/'audit'/'full_corpus_v1'/'source_review_holds.jsonl')}
 resolution_by={x['old_hold_unit_id']:x for x in resolutions}
 resolution_ok=(set(resolution_by)==hold_ids and all(x.get('status_change_in_frozen_v1') is False and set(x['new_canonical_unit_ids']).issubset(set(by)) for x in resolutions))
 check('all frozen holds explicitly resolved in v2',resolution_ok,{'resolutions':len(resolutions),'hold_ids':len(hold_ids),'unresolved':[x for x in hold_ids if x not in resolution_by]},12)
 check('source hashes match frozen manifest',m.get('source_sha256')==EXPECTED_SOURCE=={x['id']:x['sha256'] for x in source_manifest['sources']},m.get('source_sha256'),EXPECTED_SOURCE)
 image_errors=[];span_errors=[];mapping_errors=[];scope_errors=[];evidence_errors=[];batch_errors=[]
 for uid,r in rec_by.items():
  law=r.get('law_id');proof=proof_by[uid];t=by.get(uid)
  if t is None: scope_errors.append({'id':uid,'issue':'missing from v2 scope'})
  if r.get('review_status')!='verified_source' or proof.get('review_status')!='verified_source': evidence_errors.append({'id':uid,'issue':'nonterminal record or proof'})
  if r.get('source_sha256')!=EXPECTED_SOURCE.get(law) or proof.get('source_sha256')!=EXPECTED_SOURCE.get(law): evidence_errors.append({'id':uid,'issue':'source hash mismatch'})
  if proof.get('verified_source_text')!=r.get('text') or proof.get('verified_source_text_sha256')!=sha_bytes(r.get('text','').encode('utf-8')): evidence_errors.append({'id':uid,'issue':'text proof mismatch'})
  if proof.get('batch_id'):
   registered_batch=next((x for x in m.get('registered_explanation_review_batches',[]) if x.get('batch_id')==proof.get('batch_id')),None)
   if not registered_batch or registered_batch.get('batch_sha256')!=proof.get('batch_sha256') or uid not in registered_batch.get('unit_ids',[]): evidence_errors.append({'id':uid,'issue':'explanation proof batch is not registered for this unit'})
  span_excerpts=[]
  for span in r.get('source_spans',[]):
   pg=page_by.get((law,span.get('pdf_page')))
   if not pg or span['line_start']<1 or span['line_end']<span['line_start'] or span['line_end']>len(pg['raw_text'].splitlines()):
    span_errors.append({'id':uid,'span':span,'issue':'invalid PDF line span'});continue
   span_excerpts.append('\n'.join(pg['raw_text'].splitlines()[span['line_start']-1:span['line_end']]))
  extracted='\n'.join(span_excerpts)
  if extracted!=proof.get('source_text_layer_excerpt'): span_errors.append({'id':uid,'issue':'joined proof excerpt differs from source text layer spans'})
  if sha_bytes(extracted.encode('utf-8'))!=proof.get('source_text_layer_excerpt_sha256'): span_errors.append({'id':uid,'issue':'joined source excerpt hash mismatch'})
  if proof.get('verified_source_spans')!=r.get('source_spans'): span_errors.append({'id':uid,'issue':'proof spans differ from canonical overlay spans'})
  refs=proof.get('source_images',[])
  if not refs: image_errors.append({'id':uid,'issue':'no source image evidence'})
  for ref in refs:
   f=root/ref['path']
   if not f.is_file() or sha_file(f)!=ref.get('sha256'): image_errors.append({'id':uid,'image':ref.get('path'),'issue':'missing image or hash mismatch'})
  if r.get('mapping_status')=='candidate_mapped':
   if not r.get('parent_id') or r.get('parent_id')!=r.get('target_ref') or r.get('target_ref') not in normative: mapping_errors.append({'id':uid,'issue':'invalid normative parent/target'})
  elif r.get('mapping_status')=='amendment_context_only':
   if r.get('parent_id') not in amendments or r.get('target_ref')!=r.get('parent_id'): mapping_errors.append({'id':uid,'issue':'invalid amendment-item context target'})
  elif r.get('mapping_status')=='resolved_article_context_fallback':
   root_id=f"UU-1-2023:pasal-{r.get('context',{}).get('article')}"
   if r.get('law_id')!='UU-1-2023' or r.get('parent_id')!=root_id or r.get('target_ref')!=root_id or root_id not in normative or r.get('mapping_review_status')!='verified_source' or r.get('mapping_granularity')!='article': mapping_errors.append({'id':uid,'issue':'invalid verified article-context fallback'})
  else: mapping_errors.append({'id':uid,'issue':'unsupported mapping state','state':r.get('mapping_status')})
  if t:
   for field in ['pdf_pages','parent_id','mapping_status','mapping_review_status','mapping_granularity','source_spans','baseline_review_status']:
    rec_field='review_status' if field=='baseline_review_status' else field
    if field in r and t.get(field)!=r.get(rec_field): scope_errors.append({'id':uid,'field':field,'scope':t.get(field),'record':r.get(rec_field)})
 # Validate versioned normative review overlays and immutable batch receipts.
 original_norm={x['unit_id']:x for x in jl(root/'data'/'curated'/'normative_units.jsonl')}
 for uid,r in norm_by.items():
  proof=norm_proof_by.get(uid);t=by.get(uid)
  if not proof or not t: evidence_errors.append({'id':uid,'issue':'normative overlay lacks proof or scope target'});continue
  if r.get('review_status')!='verified_source' or proof.get('review_status')!='verified_source': evidence_errors.append({'id':uid,'issue':'normative overlay/proof is not verified_source'})
  if r.get('source_sha256')!=EXPECTED_SOURCE.get(r.get('law_id')) or proof.get('source_sha256')!=r.get('source_sha256'): evidence_errors.append({'id':uid,'issue':'normative overlay source hash mismatch'})
  if proof.get('verified_text')!=r.get('text') or proof.get('verified_text_sha256')!=sha_bytes(r.get('text','').encode('utf-8')): evidence_errors.append({'id':uid,'issue':'normative overlay text/proof mismatch'})
  old=original_norm.get(uid)
  if not old or proof.get('previous_review_status')!='needs_review' or proof.get('before_text_sha256')!=sha_bytes(old.get('text','').encode('utf-8')) or proof.get('before_source_spans')!=old.get('source_spans'): evidence_errors.append({'id':uid,'issue':'normative overlay does not preserve the prior state'})
  for span in r.get('source_spans',[]):
   pg=page_by.get((r.get('law_id'),span.get('pdf_page')))
   if not pg or span.get('line_start',0)<1 or span.get('line_end',0)<span.get('line_start',0) or span.get('line_end',0)>len(pg['raw_text'].splitlines()): span_errors.append({'id':uid,'span':span,'issue':'invalid normative source span'});continue
   excerpt='\n'.join(pg['raw_text'].splitlines()[span['line_start']-1:span['line_end']])
   if excerpt not in proof.get('source_text_layer_excerpt',''): span_errors.append({'id':uid,'span':span,'issue':'normative proof excerpt does not contain source span'})
  for ref in proof.get('source_images',[]):
   f=root/ref.get('path','')
   if not f.is_file() or sha_file(f)!=ref.get('sha256'): image_errors.append({'id':uid,'image':ref.get('path'),'issue':'normative evidence image missing or hash mismatch'})
  if t.get('baseline_review_status')!='verified_source' or t.get('input_record')!='audit/recuration_v2/recurated_normative_units_v2.jsonl' or t.get('source_spans')!=r.get('source_spans') or t.get('pdf_pages')!=r.get('pdf_pages'): scope_errors.append({'id':uid,'issue':'v2 scope does not match normative overlay'})
 for batch in m.get('registered_visual_batches',[]):
  bp=root/batch.get('batch_path','');
  if not bp.is_file() or sha_file(bp)!=batch.get('batch_sha256'): batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'batch missing or hash mismatch'});continue
  receipt=out/'registered_batches'/f"{batch.get('batch_id')}.receipt.json"
  if not receipt.is_file(): batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'registration receipt missing'});continue
  rr=j(receipt)
  if rr.get('batch_sha256')!=batch.get('batch_sha256') or set(rr.get('unit_ids',[]))!=set(batch.get('unit_ids',[])): batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'receipt does not match manifest'})
 check('registered v2 visual batch hashes and receipts',not batch_errors,batch_errors,[])
 explanation_batch_errors=[]
 explanation_batches=m.get('registered_explanation_review_batches',[])
 for batch in explanation_batches:
  bp=root/batch.get('batch_path','')
  if not bp.is_file() or sha_file(bp)!=batch.get('batch_sha256'):
   explanation_batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'explanation batch missing or hash mismatch'});continue
  batch_data=j(bp)
  receipt=out/'registered_batches'/f"{batch.get('batch_id')}.receipt.json"
  if not receipt.is_file(): explanation_batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'explanation registration receipt missing'});continue
  rr=j(receipt)
  batch_ids={x.get('unit_id') for x in batch_data.get('entries',[])}
  if (rr.get('batch_sha256')!=batch.get('batch_sha256') or batch_ids!=set(batch.get('unit_ids',[]))
      or set(rr.get('unit_ids',[]))!=batch_ids or len(batch_ids)!=batch.get('unit_count')):
   explanation_batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'explanation receipt, manifest and batch IDs/count do not reconcile'})
 check('registered explanation batch hashes and receipts',not explanation_batch_errors,explanation_batch_errors,[])
 # Validate the separate full-text review state for 2026 amendment items; mapping status alone is insufficient.
 amendment_text_errors=[]
 original_amendments={x['item_id']:x for x in amendments.values()}
 for uid,r in amendment_text_by.items():
  proof=amendment_text_proof_by.get(uid);t=by.get(uid);old=original_amendments.get(uid)
  if not proof or not t or not old: amendment_text_errors.append({'id':uid,'issue':'amendment text record/proof/scope/base row missing'});continue
  if r.get('text_2026_review_status')!='verified_source' or proof.get('text_review_status')!='verified_source' or proof.get('review_status')!='verified_source': amendment_text_errors.append({'id':uid,'issue':'amendment text status is not verified_source'})
  if r.get('text_2026_verified')!=proof.get('verified_text') or proof.get('verified_text_sha256')!=sha_bytes((r.get('text_2026_verified') or '').encode('utf-8')): amendment_text_errors.append({'id':uid,'issue':'amendment verified text/proof mismatch'})
  if r.get('text_2026_candidate')!=r.get('text_2026_verified'): amendment_text_errors.append({'id':uid,'issue':'verified amendment text differs from canonical candidate; explicit reconciliation required'})
  if r.get('source_2026_sha256')!=EXPECTED_SOURCE.get('UU-1-2026') or proof.get('source_sha256')!=EXPECTED_SOURCE.get('UU-1-2026'): amendment_text_errors.append({'id':uid,'issue':'amendment source hash mismatch'})
  spans=r.get('text_2026_source_spans_verified',[]);chunks=[]
  if proof.get('verified_source_spans')!=spans: amendment_text_errors.append({'id':uid,'issue':'amendment proof spans differ from overlay'})
  if proof.get('pdf_pages')!=r.get('text_2026_pdf_pages_verified'): amendment_text_errors.append({'id':uid,'issue':'amendment proof pages differ from overlay'})
  for span in spans:
   pg=page_by.get(('UU-1-2026',span.get('pdf_page')))
   if not pg or span.get('line_start',0)<1 or span.get('line_end',0)<span.get('line_start',0) or span.get('line_end',0)>len(pg['raw_text'].splitlines()): amendment_text_errors.append({'id':uid,'span':span,'issue':'invalid amendment source line span'});continue
   chunks.append('\n'.join(pg['raw_text'].splitlines()[span['line_start']-1:span['line_end']]))
  excerpt='\n'.join(chunks)
  if excerpt!=proof.get('source_text_layer_excerpt') or sha_bytes(excerpt.encode('utf-8'))!=proof.get('source_text_layer_excerpt_sha256'): amendment_text_errors.append({'id':uid,'issue':'amendment source text-layer excerpt mismatch'})
  if not proof.get('source_images'): amendment_text_errors.append({'id':uid,'issue':'amendment proof lacks source images'})
  for image in proof.get('source_images',[]):
   f=root/image.get('path','')
   if not f.is_file() or sha_file(f)!=image.get('sha256'): amendment_text_errors.append({'id':uid,'image':image.get('path'),'issue':'amendment proof image missing/hash mismatch'})
  if proof.get('before_text_sha256')!=sha_bytes((old.get('text_2026_candidate') or '').encode('utf-8')): amendment_text_errors.append({'id':uid,'issue':'amendment before-text hash does not match canonical prior record'})
  t_spans=r.get('text_2026_source_spans_verified',[])
  if t.get('baseline_review_status')!='verified_source' or t.get('text_review_status')!='verified_source' or t.get('input_record')!='audit/recuration_v2/recurated_amendments_2026.jsonl' or t.get('source_spans')!=t_spans or t.get('pdf_pages')!=r.get('text_2026_pdf_pages_verified'): amendment_text_errors.append({'id':uid,'issue':'v2 scope does not match verified amendment-text overlay'})
  if t.get('mapping_review_status')!='verified_source' or r.get('mapping_review_status')!='verified_source': amendment_text_errors.append({'id':uid,'issue':'amendment mapping status lost or not verified'})
 check('2026 amendment text proof, spans, images and separate mapping status',not amendment_text_errors,amendment_text_errors,[])
 # Validate registered amendment-text batches and receipts.
 amendment_batch_errors=[]
 for batch in m.get('registered_amendment_text_review_batches',[]):
  bp=root/batch.get('batch_path','')
  if not bp.is_file() or sha_file(bp)!=batch.get('batch_sha256'):
   amendment_batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'amendment text batch missing/hash mismatch'});continue
  bd=j(bp);receipt=out/'registered_batches'/f"{batch.get('batch_id')}.receipt.json"
  if not receipt.is_file(): amendment_batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'amendment text batch receipt missing'});continue
  rr=j(receipt);batch_ids={x.get('unit_id') for x in bd.get('entries',[])}
  if rr.get('batch_sha256')!=batch.get('batch_sha256') or batch_ids!=set(batch.get('unit_ids',[])) or set(rr.get('unit_ids',[]))!=batch_ids or len(batch_ids)!=batch.get('unit_count'): amendment_batch_errors.append({'batch_id':batch.get('batch_id'),'issue':'amendment batch receipt/count/IDs mismatch'})
 for uid,proof in amendment_text_proof_by.items():
  batch=next((x for x in m.get('registered_amendment_text_review_batches',[]) if x.get('batch_id')==proof.get('v2_batch_id')),None)
  if not batch or batch.get('batch_sha256')!=proof.get('v2_batch_sha256') or uid not in batch.get('unit_ids',[]): amendment_batch_errors.append({'id':uid,'issue':'amendment text proof not covered by registered batch'})
 check('registered amendment-text batches and receipts',not amendment_batch_errors,amendment_batch_errors,[])
 # Validate explicit article-context fallbacks against the canonical rows and active source evidence.
 mapping_by={x.get('unit_id'):x for x in mappings}
 mapping_errors_v2=[]
 expected_mapping_ids={x['unit_id'] for x in targets if x.get('unit_kind')=='explanation' and x.get('mapping_status')=='resolved_article_context_fallback'}
 active_retracted={x.get('source_review_id') for x in retractions}
 review_by={x.get('review_id'):x for x in source_reviews}
 curated_explanations={x['unit_id']:x for x in jl(root/'data'/'curated'/'explanations.jsonl')}
 if len(mapping_by)!=len(mappings): mapping_errors_v2.append({'issue':'duplicate mapping overlay IDs'})
 if set(mapping_by)!=expected_mapping_ids: mapping_errors_v2.append({'issue':'mapping overlay coverage mismatch','missing':sorted(expected_mapping_ids-set(mapping_by)),'extra':sorted(set(mapping_by)-expected_mapping_ids)})
 for uid,mr in mapping_by.items():
  t=by.get(uid); rr=mr.get('resolved_mapping',{}); ctx=rr.get('context',{}); root_id=f"UU-1-2023:pasal-{ctx.get('article')}"
  original=curated_explanations.get(uid)
  if not t or not original: mapping_errors_v2.append({'id':uid,'issue':'overlay ID missing from scope or source ledger'}); continue
  if rr.get('mapping_status')!='resolved_article_context_fallback' or rr.get('mapping_review_status')!='verified_source' or rr.get('mapping_granularity')!='article': mapping_errors_v2.append({'id':uid,'issue':'unexpected mapping resolution status'})
  if rr.get('parent_id')!=root_id or rr.get('target_ref')!=root_id or root_id not in normative: mapping_errors_v2.append({'id':uid,'issue':'article root target does not exist or mismatch'})
  if not (ctx.get('paragraph') is not None or ctx.get('letter') is not None) or str(ctx.get('article'))!=str(original.get('context',{}).get('article')): mapping_errors_v2.append({'id':uid,'issue':'specific source context absent or mismatched'})
  if rr.get('target_ref')!=t.get('parent_id') or t.get('mapping_status')!=rr.get('mapping_status') or t.get('mapping_review_status')!='verified_source' or t.get('mapping_granularity')!='article' or t.get('candidate_target_id') is not None: mapping_errors_v2.append({'id':uid,'issue':'scope row differs from mapping overlay'})
  if mr.get('text_review_status')!=t.get('baseline_review_status'): mapping_errors_v2.append({'id':uid,'issue':'text review status does not match scope'})
  ev=mr.get('mapping_evidence',{}); et=ev.get('evidence_type')
  if et=='active_source_review_ledger':
   review=review_by.get(ev.get('review_id'))
   if not review or review.get('review_id') in active_retracted or review.get('review_status')!='verified_source' or review.get('unit_id')!=uid or review.get('source_sha256')!=mr.get('source_sha256') or review.get('batch_id')!=ev.get('batch_id') or review.get('batch_sha256')!=ev.get('batch_sha256'): mapping_errors_v2.append({'id':uid,'issue':'mapping evidence does not link to active source review'})
  elif et=='versioned_visual_recuration':
   pr=proof_by.get(uid)
   if not pr or ev.get('review_id')!=pr.get('review_id') or pr.get('review_status')!='verified_source': mapping_errors_v2.append({'id':uid,'issue':'mapping evidence does not link to v2 visual proof'})
  else: mapping_errors_v2.append({'id':uid,'issue':'unsupported mapping evidence type','type':et})
  for im in ev.get('source_images',[]):
   f=root/im.get('path','')
   if not f.is_file() or sha_file(f)!=im.get('sha256'): mapping_errors_v2.append({'id':uid,'issue':'mapping evidence image missing or hash mismatch','image':im.get('path')})
 check('mapping reconciliation coverage and provenance',not mapping_errors_v2,mapping_errors_v2,[])
 check('no unresolved in-scope explanation mappings',not any(x.get('unit_kind')=='explanation' and x.get('mapping_status')=='needs_review' for x in targets),sum(1 for x in targets if x.get('unit_kind')=='explanation' and x.get('mapping_status')=='needs_review'),0)
 # Validate each old ID supersession retains explicit, in-scope, one-to-many destinations.
 supersession_errors=[]
 for row in aliases:
  old=row['old_unit_id'];new=set(row['new_unit_ids'])
  if not new or not new.issubset(set(by)): supersession_errors.append({'old':old,'new':sorted(new),'issue':'destination absent'})
  if old not in base_ids: supersession_errors.append({'old':old,'issue':'source absent'})
 check('source spans and source text-layer excerpts',not span_errors,span_errors,[])
 check('visual source image hashes',not image_errors,image_errors,[])
 check('verified status and proof records',not evidence_errors,evidence_errors,[])
 check('normative/amendment mapping integrity',not mapping_errors,mapping_errors,[])
 check('scope rows match canonical records',not scope_errors,scope_errors,[])
 check('supersession destinations reconcile',not supersession_errors,supersession_errors,[])
 result={'validator':'validate_recurated_scope_v2.py','status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','interpretation':'Versioned scope and evidence integrity only. This does not establish the entire corpus, legal currency, active RAG readiness, or retrieval quality.','summary':{'base_targets':len(base_targets),'v2_targets':len(targets),'status_counts':statuses,'canonical_recurated_records':len(recs),'resolved_frozen_holds':len(resolutions),'source_review_evidence_records':len(proofs),'recurated_normative_records':len(norm_recs),'normative_review_evidence_records':len(norm_proofs),'registered_visual_batches':len(m.get('registered_visual_batches',[])),'registered_explanation_review_batches':len(m.get('registered_explanation_review_batches',[])),'recurated_amendment_text_records':len(amendment_text_recs),'amendment_text_review_evidence_records':len(amendment_text_proofs),'registered_amendment_text_review_batches':len(m.get('registered_amendment_text_review_batches',[])),'resolved_article_context_mappings':len(mappings),'remaining_needs_review':statuses.get('needs_review',0),'mapping_ambiguities_in_v2_scope':sum(1 for x in targets if x.get('unit_kind')=='explanation' and x.get('mapping_status')=='needs_review')},'checks':checks}
 path=out/'validation.json';path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':result['status'],'summary':result['summary'],'failed_checks':[x for x in checks if x['status']!='PASS'],'output':str(path)},ensure_ascii=False,indent=2))
 if result['status']!='PASS': raise SystemExit(1)
if __name__=='__main__':main()