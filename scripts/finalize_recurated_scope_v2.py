from __future__ import annotations
import argparse, copy, hashlib, json, re, shutil
from collections import Counter
from pathlib import Path

SOURCE_2023 = '975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0'
P53_ID = 'UU-1-2023:penjelasan:pasal-53:ayat-2'
MAPPING_IDS = {
 'UU-1-2023:penjelasan:pasal-13:ayat-2','UU-1-2023:penjelasan:pasal-13:ayat-4',P53_ID,
 'UU-1-2023:penjelasan:pasal-66:ayat-2','UU-1-2023:penjelasan:pasal-69:ayat-2',
 'UU-1-2023:penjelasan:pasal-76:ayat-7','UU-1-2023:penjelasan:pasal-82:ayat-2',
 'UU-1-2023:penjelasan:pasal-82:ayat-4','UU-1-2023:penjelasan:pasal-93:ayat-2',
 *{f'UU-1-2023:penjelasan:pasal-103:ayat-2:huruf-{x}' for x in 'abcd'},
 'UU-1-2023:penjelasan:pasal-127:ayat-2','UU-1-2023:penjelasan:pasal-128:ayat-1',
 'UU-1-2023:penjelasan:pasal-188:ayat-4','UU-1-2023:penjelasan:pasal-323:ayat-1',
 *{f'UU-1-2023:penjelasan:pasal-372:ayat-1:huruf-{x}' for x in 'abc'},
 'UU-1-2023:penjelasan:pasal-372:ayat-2','UU-1-2023:penjelasan:pasal-386:ayat-1',
 'UU-1-2023:penjelasan:pasal-386:ayat-2','UU-1-2023:penjelasan:pasal-425:ayat-2',
 'UU-1-2023:penjelasan:pasal-426:ayat-2','UU-1-2023:penjelasan:pasal-473:ayat-2',
 'UU-1-2023:penjelasan:pasal-473:ayat-7','UU-1-2023:penjelasan:pasal-536:huruf-b',
 *{f'UU-1-2023:penjelasan:pasal-599:huruf-{x}' for x in 'bcd'},
}
P53_TEXT = ('Kepastian hukum dan keadilan merupakan 2 (dua) tujuan hukum yang kerap kali tidak sejalan satu sama lain dan sulit dihindarkan dalam praktik hukum. '
            'Suatu peraturan perundang-undangan yang lebih banyak memenuhi tuntutan kepastian hukum maka semakin besar pula kemungkinan aspek keadilan terdesak. '
            'Ketidaksempurnaan peraturan perundang-undangan ini dalam praktik dapat diatasi dengan jalan memberi penafsiran atas peraturan perundang-undangan tersebut '
            'dalam penerapannya pada kejadian konkret. Jika dalam penerapan yang konkret, terjadi pertentangan antara kepastian hukum dan keadilan, hakim sedapat mungkin '
            'mengutamakan keadilan di atas kepastian hukum.')
P53_SOURCE_IMAGE = 'audit/full_corpus_v1/drafts/session_02_evidence/UU-1-2023-p252-200dpi.png'
P53_OUTPUT_IMAGE = 'audit/recuration_v2/evidence_images/UU-1-2023-p252-200dpi.png'

def sha_bytes(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def sha_file(p: Path) -> str: return sha_bytes(p.read_bytes())
def readj(p: Path): return json.loads(p.read_text(encoding='utf-8'))
def readjl(p: Path): return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def writej(p: Path, o): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def writejl(p: Path, rows): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows),encoding='utf-8')
def raw_record_hash(row): return sha_bytes(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8'))
def main():
 ap=argparse.ArgumentParser(description='Finalize v2 visual recuration and explicit article-context mappings; frozen v1 ledgers remain read-only.')
 ap.add_argument('--root',type=Path,default=Path('.')); a=ap.parse_args(); root=a.root.resolve(); out=root/'audit'/'recuration_v2'
 m=readj(out/'manifest.json'); scope=readj(out/'scope_manifest_v2.json'); curated=readjl(root/'data'/'curated'/'explanations.jsonl')
 curated_by={x['unit_id']:x for x in curated}; recs=readjl(out/'recurated_explanations.jsonl'); rec_by={x['unit_id']:x for x in recs}
 proofs=readjl(out/'source_review_evidence.jsonl'); proof_by={x['unit_id']:x for x in proofs}
 normative=readjl(root/'data'/'curated'/'normative_units.jsonl'); norm_by={x['unit_id']:x for x in normative}
 targets=scope.get('targets',[]); target_by={x['unit_id']:x for x in targets}
 if len(target_by)!=len(targets): raise SystemExit('Duplicate IDs in v2 scope; stop.')
 unresolved={x['unit_id'] for x in targets if x.get('unit_kind')=='explanation' and x.get('mapping_status')=='needs_review'}
 if unresolved != MAPPING_IDS: raise SystemExit(f'Mapping queue differs from reviewed target list: expected {len(MAPPING_IDS)}, observed {len(unresolved)}, missing={sorted(MAPPING_IDS-unresolved)}, extra={sorted(unresolved-MAPPING_IDS)}')
 if P53_ID in rec_by: raise SystemExit('Pasal 53 Ayat (2) already exists in the v2 recuration; reconcile instead of duplicating.')
 base_p53=curated_by.get(P53_ID)
 if not base_p53: raise SystemExit('Pasal 53 Ayat (2) is missing from the curated source ledger.')
 page_rows=readjl(root/'audit'/'full_corpus_v1'/'primary_pages.jsonl'); page_by={(x['law_id'],x['pdf_page']):x for x in page_rows}
 page=page_by.get(('UU-1-2023',252))
 if not page: raise SystemExit('Missing PyMuPDF source page 252.')
 lines=page['raw_text'].splitlines(); start,end=10,20
 if end>len(lines): raise SystemExit('Pasal 53 source span exceeds extracted page lines.')
 excerpt='\n'.join(lines[start-1:end])
 src=root/P53_SOURCE_IMAGE; dst=root/P53_OUTPUT_IMAGE
 if not src.is_file(): raise SystemExit(f'Missing visually inspected source image: {P53_SOURCE_IMAGE}')
 dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
 image_hash=sha_file(dst)
 row=copy.deepcopy(base_p53)
 row.update({'unit_id':P53_ID,'law_id':'UU-1-2023','source_version':'UU-1-2023','source_sha256':SOURCE_2023,
  'pdf_pages':[252],'parent_id':'UU-1-2023:pasal-53','candidate_target_id':None,'target_ref':'UU-1-2023:pasal-53',
  'target_status':'existing_candidate','context':{'article':'53','paragraph':2},
  'heading_refs':{'article':{'raw':'Pasal 53','pdf_page':252,'line':6},'paragraph':{'raw':'Ayat (2)','pdf_page':252,'line':9}},
  'text':P53_TEXT,'source_spans':[{'pdf_page':252,'line_start':start,'line_end':end}],
  'mapping_status':'resolved_article_context_fallback','mapping_review_status':'verified_source','mapping_granularity':'article',
  'review_status':'verified_source'})
 rec_by[P53_ID]=row
 proof={'review_id':f'recuration-visual-v2:{P53_ID}','unit_id':P53_ID,'law_id':'UU-1-2023','source_sha256':SOURCE_2023,
  'review_status':'verified_source','reviewed_at':'2026-12-15','reviewer':'OpenAI assistant (direct visual inspection of rendered source PDF)',
  'review_method':'visual_page_review_with_page_context','verified_pdf_pages':[252],
  'verified_source_spans':[{'pdf_page':252,'line_start':start,'line_end':end}],
  'verified_source_text':P53_TEXT,'verified_source_text_sha256':sha_bytes(P53_TEXT.encode('utf-8')),
  'source_text_layer_excerpt':excerpt,'source_text_layer_excerpt_sha256':sha_bytes(excerpt.encode('utf-8')),
  'heading_label':'Ayat (2)','heading_locator':{'pdf_page':252,'line':9},
  'source_images':[{'pdf_page':252,'path':P53_OUTPUT_IMAGE,'sha256':image_hash,'role':'primary'}],
  'finding':'Rendered p.252 visibly prints Pasal 53, Ayat (2), and the complete explanation ending before Pasal 54. The OCR text layer contains character errors and a missing phrase; v2 transcribes from the page image. The frozen v1 record and text remain unchanged.',
  'before_record_sha256':raw_record_hash(base_p53),'before_text_sha256':sha_bytes(base_p53.get('text','').encode('utf-8')),
  'source_review_ledger_registration':'versioned_recuration_v2_evidence; not appended to frozen v1 ledger'}
 proof_by[P53_ID]=proof
 change={'change_id':'recuration-v2:text-correction:pasal53-ayat2','unit_id':P53_ID,'operation':'correct_ocr_text_and_source_anchor_same_id',
  'prior_record_sha256':raw_record_hash(base_p53),'prior_review_status':base_p53.get('review_status'),
  'prior_text_sha256':sha_bytes(base_p53.get('text','').encode('utf-8')),'prior_source_spans':base_p53.get('source_spans'),
  'new_record_sha256':raw_record_hash(row),'new_text_sha256':sha_bytes(P53_TEXT.encode('utf-8')),
  'new_source_spans':row['source_spans'],'new_review_status':'verified_source','source_evidence_id':proof['review_id'],
  'source_image_path':P53_OUTPUT_IMAGE,'source_image_sha256':image_hash,
  'reason':'Visual transcription from source p.252 corrects OCR corruption and confirms the printed Ayat (2) heading and boundary.'}
 # Resolve the 31 targets to an existing article root, retaining the precise printed context.
 reviews=readjl(root/'audit'/'full_corpus_v1'/'source_reviews.jsonl')
 retractions=readjl(root/'audit'/'full_corpus_v1'/'source_review_retractions.jsonl')
 retracted_ids={x.get('source_review_id') for x in retractions}
 by_unit={}
 for r in reviews:
  if r.get('review_status')=='verified_source' and r.get('review_id') not in retracted_ids:
   by_unit.setdefault(r['unit_id'],[]).append(r)
 mapping_rows=[]
 for uid in sorted(MAPPING_IDS):
  t=target_by[uid]; base=curated_by[uid]; c=rec_by.get(uid,base)
  context=c.get('context') or t.get('context') or {}
  article=str(context.get('article') or '')
  if not article: raise SystemExit(f'Missing article context for {uid}')
  root_id=f'UU-1-2023:pasal-{article}'
  if root_id not in norm_by: raise SystemExit(f'Missing canonical article root {root_id} for {uid}')
  old_target=base.get('target_ref') or t.get('target_ref')
  if old_target == root_id: raise SystemExit(f'{uid} was already mapped to article root; unexpected.')
  if old_target in norm_by: raise SystemExit(f'{uid} child target unexpectedly exists in normative ledger; do not downgrade mapping granularity.')
  proof_ref=None
  if uid==P53_ID:
   proof_ref={'evidence_type':'versioned_visual_recuration','review_id':proof['review_id'],'source_pdf_pages':[252],
    'source_spans':proof['verified_source_spans'],'source_images':proof['source_images']}
   text_status='verified_source'
  else:
   options=by_unit.get(uid,[])
   expected_text_hash=sha_bytes(base.get('text','').encode('utf-8'))
   matching=[x for x in options if x.get('source_sha256')==SOURCE_2023 and x.get('verified_text_sha256')==expected_text_hash]
   if len(matching)!=1: raise SystemExit(f'{uid}: expected one active source review matching current text, found {len(matching)}')
   r=matching[0]
   if not r.get('images'): raise SystemExit(f'{uid}: active source review has no rendered image reference')
   image_refs=[]
   for im in r['images']:
    ip=root/im['image_path']
    if not ip.is_file() or sha_file(ip)!=im.get('image_sha256'): raise SystemExit(f'{uid}: missing/mismatched review image {im.get("image_path")}')
    image_refs.append({'pdf_page':im.get('pdf_page'),'path':im['image_path'],'sha256':im['image_sha256']})
   proof_ref={'evidence_type':'active_source_review_ledger','review_id':r['review_id'],'batch_id':r['batch_id'],
    'batch_sha256':r['batch_sha256'],'source_pdf_pages':r.get('pdf_pages',[]),
    'source_spans':r.get('verified_source_spans',[]),'source_images':image_refs}
   text_status=base.get('review_status')
   if text_status!='verified_source': raise SystemExit(f'{uid}: nonterminal text status cannot be treated as verified mapping evidence.')
  rowmap={'mapping_id':f'recuration-v2-mapping:{uid}','unit_id':uid,'law_id':'UU-1-2023','source_sha256':SOURCE_2023,
   'previous_mapping':{'mapping_status':t.get('mapping_status'),'parent_id':t.get('parent_id'),'target_ref':old_target,
    'candidate_target_id':t.get('candidate_target_id')},
   'resolved_mapping':{'mapping_status':'resolved_article_context_fallback','mapping_review_status':'verified_source',
    'mapping_granularity':'article','parent_id':root_id,'target_ref':root_id,'candidate_target_id':None,'context':context},
   'text_review_status':text_status,'source_context':{'article':article,'paragraph':context.get('paragraph'),'letter':context.get('letter'),
    'printed_article_heading':c.get('heading_refs',{}).get('article'),'printed_subunit_heading':c.get('heading_refs',{}).get('paragraph') or c.get('heading_refs',{}).get('letter'),
    'source_spans':c.get('source_spans'),'pdf_pages':c.get('pdf_pages')},
   'mapping_evidence':proof_ref,
   'rationale':'The explanation source identifies this article and printed ayat/huruf, while the normative ledger has no standalone child target for the candidate ID. Link to the existing article root and retain the exact printed context as metadata; do not invent a normative child ID or claim clause-level mapping.',
   'scope':'kuhp','active_rag_approval':False}
  mapping_rows.append(rowmap)
  t.update({'parent_id':root_id,'target_ref':root_id,'candidate_target_id':None,
   'mapping_status':'resolved_article_context_fallback','mapping_review_status':'verified_source','mapping_granularity':'article'})
  if uid==P53_ID:
   t.update({'baseline_review_status':'verified_source','input_record':'audit/recuration_v2/recurated_explanations.jsonl',
    'pdf_pages':[252],'source_spans':row['source_spans'],'context':row['context']})
 # Reconcile full files deterministically and update the manifest only after all proof checks succeeded.
 recs=[rec_by[x['unit_id']] for x in recs]
 recs.append(row)
 proofs=[proof_by[x['unit_id']] for x in proofs]
 proofs.append(proof)
 writejl(out/'recurated_explanations.jsonl',recs)
 writejl(out/'source_review_evidence.jsonl',proofs)
 writejl(out/'recuration_changes_v2.jsonl',[change])
 writejl(out/'mapping_reconciliation_v2.jsonl',mapping_rows)
 writej(out/'scope_manifest_v2.json',scope)
 m['recurated_scope_sha256']=sha_file(out/'scope_manifest_v2.json')
 m['canonical_recurated_units']=len(recs); m['source_review_evidence_records']=len(proofs)
 m['mapping_reconciliation_records']=len(mapping_rows); m['mapping_resolved_article_context_fallbacks']=len(mapping_rows)
 m['status_counts']=dict(Counter(x['baseline_review_status'] for x in targets))
 m.setdefault('image_sha256',{})[P53_OUTPUT_IMAGE]=image_hash
 m['known_changes']=[x for x in m.get('known_changes',[]) if 'Pasal 53 Ayat (2)' not in x]
 m['known_changes'].append('Pasal 53 Ayat (2) OCR corruption is visually corrected in v2 with hashed p.252 evidence; frozen v1 is unchanged.')
 m['known_changes'].append('31 in-scope explanation mappings now target existing article roots with exact ayat/huruf retained as context metadata.')
 m['remaining_acceptance_gates']=[x for x in m.get('remaining_acceptance_gates',[]) if 'mapping ambiguities' not in x and 'needs_review targets' not in x]
 remaining=m['status_counts'].get('needs_review',0)
 m['remaining_acceptance_gates'].insert(0,f'{remaining} in-scope targets still have needs_review status and require source verification.')
 all_mapping_needs=sum(1 for x in curated if x.get('mapping_status')=='needs_review')
 outside=max(0,all_mapping_needs-len(mapping_rows))
 if outside: m['remaining_acceptance_gates'].append(f'{outside} curated explanation mapping rows outside the v2 scope still require separate reconciliation.')
 m['remaining_acceptance_gates'].append('Legal effective-date snapshot and independent retrieval/citation QA remain outstanding.')
 m['remaining_acceptance_gates'].append('No active RAG index is created by this preparation step.')
 writej(out/'manifest.json',m)
 print(json.dumps({'status':'PREPARED_NOT_ACTIVE','scope_status_counts':m['status_counts'],
  'mapping_rows_resolved':len(mapping_rows),'unresolved_mapping_ids_in_scope':[],
  'pasal53_text_status':'verified_source','corpus_or_rag_acceptance':'NOT_ESTABLISHED',
  'outputs':['audit/recuration_v2/recuration_changes_v2.jsonl','audit/recuration_v2/mapping_reconciliation_v2.jsonl']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()