from __future__ import annotations
import argparse, copy, hashlib, json, os, tempfile
from collections import Counter
from pathlib import Path

SOURCE='30093fb70627df6a22327bb58a959502634d4efc110cd931291dd135b6eef389'
SOURCE_BATCH='audit/full_corpus_v1/source_review_batches/session04_uu2026_partial_165_source_review_candidate_2026-12-15.json'
BATCH_REL='audit/recuration_v2/source_review_batches/recuration_v2_uu2026_amendment_texts_from_session04_2026-12-15_v1.json'
OUT=Path('audit/recuration_v2')

def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def fsha(p:Path)->str:return sha(p.read_bytes())
def csha(x:dict)->str:return sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8'))
def j(p:Path):return json.loads(p.read_text(encoding='utf-8'))
def jl(p:Path):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def dumpj(x):return json.dumps(x,ensure_ascii=False,indent=2)+'\n'
def dumpjl(xs):return ''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in xs)
def atomic(p:Path,s:str):
 p.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(prefix=p.name+'.',suffix='.tmp',dir=p.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8',newline='\n') as f:f.write(s)
  os.replace(tmp,p)
 except Exception:
  try:os.unlink(tmp)
  except FileNotFoundError:pass
  raise

def main():
 ap=argparse.ArgumentParser(description='Adopt and register the 55 visually reviewed UU 1/2026 amendment texts into the v2 overlay after deterministic provenance preflight.')
 ap.add_argument('--root',type=Path,default=Path('.'));a=ap.parse_args();root=a.root.resolve();out=root/OUT
 source_pdf=root/'sources'/'UU Nomor 1 Tahun 2026.pdf'
 if not source_pdf.is_file() or fsha(source_pdf)!=SOURCE:raise SystemExit('STOP: UU 1/2026 source PDF hash mismatch.')
 source_batch_path=root/SOURCE_BATCH
 if not source_batch_path.is_file():raise SystemExit('STOP: source session-04 candidate batch missing.')
 original_batch=j(source_batch_path);original_hash=fsha(source_batch_path)
 reviews=jl(root/'audit/full_corpus_v1/source_reviews.jsonl')
 retractions=jl(root/'audit/full_corpus_v1/source_review_retractions.jsonl')
 retracted={x.get('source_review_id') for x in retractions}
 review_by={x['unit_id']:x for x in reviews if x.get('batch_id')==original_batch.get('batch_id') and x.get('unit_kind')=='amendment_item' and x.get('unit_id','').startswith('UU-1-2026:pasal-vii:item-') and x.get('review_id') not in retracted}
 expected={f'UU-1-2026:pasal-vii:item-{i}' for i in range(1,56)}
 if set(review_by)!=expected:raise SystemExit(f'STOP: session04 review coverage differs: missing={sorted(expected-set(review_by))}, extra={sorted(set(review_by)-expected)}')
 if any(x.get('batch_sha256')!=original_hash for x in review_by.values()):raise SystemExit('STOP: source review batch hash mismatch.')
 base=jl(root/'data/curated/amendments_2026.jsonl');base_by={x['item_id']:x for x in base}
 if set(base_by)!=expected:raise SystemExit('STOP: curated amendment IDs differ from expected 55.')
 scope=j(root/'audit/recuration_v2/scope_manifest_v2.json');targets=scope['targets'];target_by={x['unit_id']:x for x in targets}
 if not expected.issubset(target_by):raise SystemExit('STOP: one or more amendments absent from v2 scope.')
 current=jl(out/'recurated_amendments_2026.jsonl') if (out/'recurated_amendments_2026.jsonl').exists() else []
 evidence=jl(out/'amendment_text_review_evidence_v2.jsonl') if (out/'amendment_text_review_evidence_v2.jsonl').exists() else []
 changes=jl(out/'amendment_text_changes_v2.jsonl') if (out/'amendment_text_changes_v2.jsonl').exists() else []
 current_by={x['item_id']:x for x in current};evidence_by={x['unit_id']:x for x in evidence}
 manifest=j(out/'manifest.json');batch_id='recuration-v2-uu2026-amendment-texts-from-session04-2026-12-15-v1'
 already=next((x for x in manifest.get('registered_amendment_text_review_batches',[]) if x.get('batch_id')==batch_id),None)
 if already:
  receipt=out/'registered_batches'/f'{batch_id}.receipt.json'
  if already.get('batch_sha256')==fsha(root/BATCH_REL) and expected.issubset(current_by) and expected.issubset(evidence_by) and receipt.is_file() and j(receipt).get('batch_sha256')==already.get('batch_sha256'):
   print(json.dumps({'status':'ALREADY_REGISTERED','batch_id':batch_id,'items':55},ensure_ascii=False));return
  raise SystemExit('STOP: partial/mismatched previous registration requires manual recovery.')
 if expected.intersection(current_by) or expected.intersection(evidence_by):raise SystemExit('STOP: target IDs partially exist in amendment overlay; reconcile before registering.')
 pages=[json.loads(s) for s in (root/'audit/full_corpus_v1/primary_pages.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
 page_by={(x['law_id'],x['pdf_page']):x for x in pages}
 entries=[];images={};new_rows=[];new_proofs=[];new_changes=[]
 for i in range(1,56):
  uid=f'UU-1-2026:pasal-vii:item-{i}';r=review_by[uid];old=base_by[uid]
  if r.get('review_status')!='verified_source' or r.get('previous_review_status')!='needs_review' or r.get('review_scope')!='complete_unit_text_and_boundary':raise SystemExit(f'STOP: nonterminal/incorrect scope in source review {uid}.')
  if r.get('source_sha256')!=SOURCE or sha(r.get('verified_text','').encode('utf-8'))!=r.get('verified_text_sha256'):raise SystemExit(f'STOP: source/text hash mismatch {uid}.')
  if sha((r.get('previous_text') or '').encode('utf-8'))!=r.get('before_text_sha256'):raise SystemExit(f'STOP: source review previous-text hash mismatch {uid}.')
  if old.get('text_2026_candidate')!=r.get('verified_text'):raise SystemExit(f'STOP: current candidate text differs from visually reviewed transcript {uid}.')
  spans=r.get('verified_source_spans',[])
  if not spans:raise SystemExit(f'STOP: no verified source span {uid}.')
  chunks=[]
  for sp in spans:
   pg=page_by.get(('UU-1-2026',sp['pdf_page']))
   if not pg or sp['line_start']<1 or sp['line_end']<sp['line_start'] or sp['line_end']>len(pg['raw_text'].splitlines()):raise SystemExit(f'STOP: invalid text-layer span {uid}: {sp}')
   chunks.append('\n'.join(pg['raw_text'].splitlines()[sp['line_start']-1:sp['line_end']]))
  excerpt='\n'.join(chunks)
  image_refs=[]
  for im in r.get('images',[]):
   path=root/im['image_path'];rel=Path(im['image_path']).as_posix()
   if not path.is_file() or fsha(path)!=im.get('image_sha256'):raise SystemExit(f'STOP: missing/image hash mismatch {uid}: {rel}')
   images[rel]=im['image_sha256']
   image_refs.append({'pdf_page':im['pdf_page'],'path':rel,'sha256':im['image_sha256'],'role':'primary' if im['pdf_page'] in {s['pdf_page'] for s in spans} else 'boundary_context'})
  if not image_refs:raise SystemExit(f'STOP: no source image refs {uid}.')
  pages_seen=sorted(set(r.get('pdf_pages',[])))
  if set(s['pdf_page'] for s in spans)-set(pages_seen):raise SystemExit(f'STOP: verified span page missing in page set {uid}.')
  row=copy.deepcopy(old)
  row.update({'text_2026_verified':r['verified_text'],'text_2026_review_status':'verified_source','text_2026_visual_reason':r.get('finding'),'text_2026_source_spans_verified':spans,'text_2026_pdf_pages_verified':pages_seen,'text_2026_source_review_id':r['review_id'],'text_2026_source_review_batch_id':r['batch_id'],'text_2026_source_review_batch_sha256':r['batch_sha256'],'v2_registration_status':'verified_source'})
  proof={'review_id':f'recuration-v2-amendment-text:{uid}','unit_id':uid,'law_id':'UU-1-2026','source_sha256':SOURCE,'review_status':'verified_source','text_review_status':'verified_source','mapping_review_status':old.get('mapping_review_status'),'reviewed_at':r.get('reviewed_at'),'reviewer':r.get('reviewer'),'review_method':r.get('review_method'),'review_scope':r.get('review_scope'),'source_review_id':r['review_id'],'source_review_batch_id':r['batch_id'],'source_review_batch_sha256':r['batch_sha256'],'adopted_from_batch_path':SOURCE_BATCH,'adopted_from_batch_sha256':original_hash,'v2_batch_id':batch_id,'v2_batch_sha256':'', 'pdf_pages':pages_seen,'verified_source_spans':spans,'verified_text':r['verified_text'],'verified_text_sha256':r['verified_text_sha256'],'source_text_layer_excerpt':excerpt,'source_text_layer_excerpt_sha256':sha(excerpt.encode('utf-8')),'source_images':image_refs,'finding':r.get('finding'),'second_reviewer':r.get('second_reviewer','not_performed'),'before_record_sha256':csha(old),'before_text_sha256':sha(old.get('text_2026_candidate','').encode('utf-8')),'source_review_before_text_sha256':r['before_text_sha256'],'reconciliation_note':'Original single-pass visual review was adopted after source PDF, batch hash, text hash, page spans and image hashes passed preflight. This is not an independent second review.'}
  entries.append({'unit_id':uid,'source_review_id':r['review_id'],'verified_text':r['verified_text'],'pdf_pages':pages_seen,'source_spans':spans,'source_images':image_refs,'finding':r.get('finding'),'reviewer':r.get('reviewer'),'review_method':r.get('review_method'),'review_scope':r.get('review_scope'),'second_reviewer':r.get('second_reviewer','not_performed')})
  new_rows.append(row);new_proofs.append(proof)
  new_changes.append({'change_id':f'recuration-v2:amendment-text-review:item-{i:02d}','unit_id':uid,'operation':'adopt_visual_source_review_for_2026_amendment_text','source_review_id':r['review_id'],'source_review_batch_sha256':original_hash,'v2_batch_id':batch_id,'prior_text_sha256':sha(old.get('text_2026_candidate','').encode('utf-8')),'source_review_prior_text_sha256':r['before_text_sha256'],'new_text_sha256':r['verified_text_sha256'],'new_review_status':'verified_source','pdf_pages':pages_seen,'source_spans':spans,'reason':r.get('finding')})
 batch={'batch_id':batch_id,'batch_type':'amendment_text_review_adoption_and_provenance_reconciliation','reviewed_at':'2026-12-15','source_law_id':'UU-1-2026','source_sha256':SOURCE,'selected_from_candidate_batch':SOURCE_BATCH,'selected_from_candidate_batch_sha256':original_hash,'source_review_ids':[r['review_id'] for r in new_proofs],'unit_count':len(entries),'unit_ids':[x['unit_id'] for x in entries],'pages':sorted(images),'images':[{'path':p,'sha256':h} for p,h in sorted(images.items())],'entries':entries,'method':'Deterministic reconciliation of an existing single-pass visual review batch; original reviewer and method are retained. Every source hash, prior-text hash, source span, image hash, and ID was preflighted. Independent OCR is diagnostic only; no machine-agreement label is assigned.','limitations':['The original visual review is single-pass; no independent second reviewer was performed.','Registration establishes source-text correspondence only, not legal interpretation or snapshot effectiveness.']}
 batch_path=root/BATCH_REL;batch_path.parent.mkdir(parents=True,exist_ok=True);batch_path.write_text(dumpj(batch),encoding='utf-8');batch_hash=fsha(batch_path)
 for proof in new_proofs:proof['v2_batch_sha256']=batch_hash
 for row in new_rows:
  target=target_by[row['item_id']]
  target.update({'baseline_review_status':'verified_source','text_review_status':'verified_source','mapping_review_status':'verified_source','input_record':'audit/recuration_v2/recurated_amendments_2026.jsonl','pdf_pages':row['pdf_pages'],'source_spans':row['text_2026_source_spans_verified']})
 all_rows=current+new_rows;all_proofs=evidence+new_proofs;all_changes=changes+new_changes
 scope_text=dumpj(scope);manifest['recurated_scope_sha256']=sha(scope_text.encode('utf-8'))
 manifest['recurated_amendment_text_records']=len(all_rows);manifest['amendment_text_review_evidence_records']=len(all_proofs)
 reg={'batch_id':batch_id,'batch_path':BATCH_REL,'batch_sha256':batch_hash,'unit_ids':[x['unit_id'] for x in entries],'unit_count':len(entries),'verified_pdf_pages':sorted(images and {im['pdf_page'] for e in entries for im in e['source_images']}),'registered_at':'2026-12-15','append_only':True,'source_review_batch_id':original_batch['batch_id'],'source_review_batch_sha256':original_hash,'independent_second_review':'not_performed'}
 manifest.setdefault('registered_amendment_text_review_batches',[]).append(reg)
 for p,h in images.items():manifest.setdefault('image_sha256',{})[p]=h
 manifest.setdefault('known_changes',[]).append('55 UU 1/2026 Pasal VII amendment text units are now represented in the v2 overlay with retained session-04 visual-review provenance; text review is separate from the earlier mapping status.')
 gates=[]
 for gate in manifest.get('remaining_acceptance_gates',[]):
  if gate not in gates and '54' not in gate and '55' not in gate:gates.append(gate)
 gates.extend(['All 55 amendment text units now have source-backed v2 evidence; independent second review was not performed.','Resolve candidate explanation mappings and review excluded/out-of-scope units before RAG activation.','Create a current-law snapshot that applies the verified amendment operations and accounts for authoritative Constitutional Court decisions.','Build the importable RAG package and run retrieval/citation evaluation; source-text validation does not establish retrieval quality.','No active RAG index is created by this reconciliation.'])
 manifest['remaining_acceptance_gates']=list(dict.fromkeys(gates))
 receipt={'batch_id':batch_id,'batch_path':BATCH_REL,'batch_sha256':batch_hash,'unit_ids':[x['unit_id'] for x in entries],'unit_count':len(entries),'source_review_batch_id':original_batch['batch_id'],'source_review_batch_sha256':original_hash,'status':'registered_append_only','registered_at':'2026-12-15'}
 atomic(out/'recurated_amendments_2026.jsonl',dumpjl(all_rows));atomic(out/'amendment_text_review_evidence_v2.jsonl',dumpjl(all_proofs));atomic(out/'amendment_text_changes_v2.jsonl',dumpjl(all_changes));atomic(out/'scope_manifest_v2.json',scope_text);atomic(out/'manifest.json',dumpj(manifest));atomic(out/'registered_batches'/f'{batch_id}.receipt.json',dumpj(receipt))
 print(json.dumps({'status':'REGISTERED_APPEND_ONLY','batch_id':batch_id,'verified_amendment_texts':len(entries),'scope_status_counts':dict(Counter(x.get('baseline_review_status') for x in targets)),'v1_ledgers_modified':False,'active_rag_approval':False},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
