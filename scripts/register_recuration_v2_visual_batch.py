from __future__ import annotations
import argparse, copy, hashlib, json
from collections import Counter
from pathlib import Path

def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def sha_file(p:Path)->str:return sha(p.read_bytes())
def readj(p:Path):return json.loads(p.read_text(encoding='utf-8'))
def readjl(p:Path):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def writej(p:Path,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def writejl(p:Path,rs):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rs),encoding='utf-8')
def record_hash(r):return sha(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8'))
def main():
 ap=argparse.ArgumentParser(description='Register an append-only visual review batch against the versioned v2 scope; never edits v1 ledgers.')
 ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--batch',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();out=root/'audit'/'recuration_v2';batch_path=(root/a.batch).resolve()
 if not batch_path.is_file():raise SystemExit(f'Missing batch: {batch_path}')
 raw=batch_path.read_bytes();batch=json.loads(raw.decode('utf-8'));batch_hash=sha(raw)
 batch_id=batch.get('batch_id');
 if not batch_id or not batch.get('units'):raise SystemExit('Batch ID or unit list missing.')
 receipt_dir=out/'registered_batches';receipt=receipt_dir/f'{batch_id}.receipt.json'
 if receipt.exists():raise SystemExit(f'Refusing duplicate batch registration: {receipt}')
 manifest_path=out/'manifest.json';scope_path=out/'scope_manifest_v2.json';m=readj(manifest_path);scope=readj(scope_path)
 if sha_file(scope_path)!=m.get('recurated_scope_sha256'):raise SystemExit('Current v2 scope hash differs from manifest; validate/reconcile before registering.')
 if batch.get('source_sha256')!=m.get('source_sha256',{}).get(batch.get('law_id')):raise SystemExit('Batch source hash does not match v2 manifest.')
 targets=scope.get('targets',[]);by={x['unit_id']:x for x in targets};
 if len(by)!=len(targets):raise SystemExit('Duplicate IDs in v2 scope.')
 original=readjl(root/'data'/'curated'/'normative_units.jsonl');orig_by={x['unit_id']:x for x in original}
 existing=readjl(out/'recurated_normative_units_v2.jsonl') if (out/'recurated_normative_units_v2.jsonl').exists() else []
 evid=readjl(out/'normative_review_evidence_v2.jsonl') if (out/'normative_review_evidence_v2.jsonl').exists() else []
 exist_by={x['unit_id']:x for x in existing};evid_by={x['unit_id']:x for x in evid}
 if len(exist_by)!=len(existing) or set(exist_by)!=set(evid_by):raise SystemExit('Existing v2 normative overlay/evidence do not reconcile.')
 if any(x['unit_id'] in exist_by for x in batch['units']):raise SystemExit('Batch repeats an already registered v2 normative unit.')
 pages=readjl(root/'audit'/'full_corpus_v1'/'primary_pages.jsonl');page_by={(x['law_id'],x['pdf_page']):x for x in pages}
 image_refs={}
 for im in batch.get('source_images',[]):
  path=im.get('path');f=root/path if path else None
  if not f or not f.is_file() or sha_file(f)!=im.get('sha256'):raise SystemExit(f'Missing or hash-mismatched source image: {path}')
  image_refs[path]={'pdf_page':im['pdf_page'],'path':path,'sha256':im['sha256'],'role':im.get('role','review')}
 if not image_refs:raise SystemExit('Batch must cite rendered source images.')
 new_records=[];new_evidence=[];seen=set();source_sha=batch['source_sha256']
 for u in batch['units']:
  uid=u['unit_id']
  if uid in seen:raise SystemExit(f'Duplicate unit in batch: {uid}')
  seen.add(uid);t=by.get(uid);old=orig_by.get(uid)
  if not t or t.get('unit_kind')!='article' or t.get('law_id')!=batch['law_id']:raise SystemExit(f'{uid}: not an in-scope article target.')
  if t.get('baseline_review_status')!='needs_review':raise SystemExit(f'{uid}: scope status is not needs_review.')
  if not old or old.get('review_status')!='needs_review':raise SystemExit(f'{uid}: source curated status is not needs_review.')
  if old.get('source_sha256')!=source_sha:raise SystemExit(f'{uid}: curated source hash mismatch.')
  before=sha(old.get('text','').encode('utf-8'))
  if u.get('before_text_sha256')!=before:raise SystemExit(f'{uid}: stale before-text hash.')
  if u.get('before_source_spans')!=old.get('source_spans'):raise SystemExit(f'{uid}: before-source spans mismatch.')
  new_text=u.get('verified_text','')
  if not new_text.strip():raise SystemExit(f'{uid}: verified text is empty.')
  spans=u.get('verified_source_spans',[])
  if not spans:raise SystemExit(f'{uid}: verified source spans missing.')
  excerpts=[];span_pages=[]
  for sp in spans:
   pg=page_by.get((batch['law_id'],sp['pdf_page']))
   if not pg or sp['line_start']<1 or sp['line_end']<sp['line_start'] or sp['line_end']>len(pg['raw_text'].splitlines()):raise SystemExit(f'{uid}: invalid page line span {sp}.')
   excerpt='\n'.join(pg['raw_text'].splitlines()[sp['line_start']-1:sp['line_end']]);excerpts.append(excerpt);span_pages.append(sp['pdf_page'])
  refs=[]
  for pno in u.get('source_image_pages',[]):
   matches=[x for x in image_refs.values() if x['pdf_page']==pno]
   if not matches:raise SystemExit(f'{uid}: no batch image for source page {pno}.')
   refs.extend(matches)
  if not refs:raise SystemExit(f'{uid}: source image pages absent.')
  verified_pages=sorted(set(u.get('verified_pdf_pages',span_pages)))
  if not set(span_pages).issubset(verified_pages):raise SystemExit(f'{uid}: verified pages omit a source span page.')
  row=copy.deepcopy(old);row.update({'text':new_text,'review_status':'verified_source','pdf_pages':verified_pages,
    'source_spans':spans,'recuration_version':'v2','recuration_batch_id':batch_id,'recuration_batch_sha256':batch_hash})
  ev={'review_id':f'recuration-v2-visual:{batch_id}:{uid}','batch_id':batch_id,'batch_sha256':batch_hash,
    'unit_id':uid,'unit_kind':'article','law_id':batch['law_id'],'source_sha256':source_sha,
    'review_status':'verified_source','reviewed_at':batch['reviewed_at'],'reviewer':batch['reviewer'],
    'review_scope':'complete_article_text_and_boundary','review_method':batch['review_method'],
    'previous_review_status':'needs_review','before_record_sha256':record_hash(old),'before_text_sha256':before,
    'before_source_spans':old.get('source_spans'),'verified_text':new_text,
    'verified_text_sha256':sha(new_text.encode('utf-8')),'verified_pdf_pages':verified_pages,
    'verified_source_spans':spans,'source_text_layer_excerpt':'\n'.join(excerpts),
    'source_text_layer_excerpt_sha256':sha('\n'.join(excerpts).encode('utf-8')),'source_images':refs,
    'finding':u['finding'],'second_reviewer':'not_performed','versioned_ledger':'audit/recuration_v2/normative_review_evidence_v2.jsonl'}
  new_records.append(row);new_evidence.append(ev)
 # All checks passed. Prepare complete replacement outputs and update only generated v2 artifacts.
 for u in batch['units']:
  uid=u['unit_id'];t=by[uid];r=next(x for x in new_records if x['unit_id']==uid)
  t.update({'baseline_review_status':'verified_source','input_record':'audit/recuration_v2/recurated_normative_units_v2.jsonl',
   'pdf_pages':r['pdf_pages'],'source_spans':r['source_spans']})
 combined_records=existing+new_records;combined_evidence=evid+new_evidence
 status_counts=dict(Counter(x.get('baseline_review_status') for x in targets))
 scope['counts']=dict(Counter(x['unit_kind'] for x in targets))
 scope['recuration']['reason']='Versioned source-visual corrections, scope identity fixes, and explicit article-context explanation mappings; frozen v1 remains unchanged.'
 writejl(out/'recurated_normative_units_v2.jsonl',combined_records)
 writejl(out/'normative_review_evidence_v2.jsonl',combined_evidence)
 writej(scope_path,scope)
 m['recurated_scope_sha256']=sha_file(scope_path);m['status_counts']=status_counts
 m['recurated_normative_records']=len(combined_records);m['normative_review_evidence_records']=len(combined_evidence)
 batch_item={'batch_id':batch_id,'batch_path':str(a.batch).replace('\\','/'),'batch_sha256':batch_hash,
  'unit_ids':[x['unit_id'] for x in batch['units']],'unit_count':len(batch['units']),
  'verified_pdf_pages':sorted({p for x in batch['units'] for p in x.get('verified_pdf_pages',[])}),
  'registered_at':batch['reviewed_at'],'append_only':True}
 registered=m.setdefault('registered_visual_batches',[])
 if any(x.get('batch_id')==batch_id for x in registered):raise SystemExit('Manifest already contains this batch ID; no receipt written.')
 registered.append(batch_item)
 for path,im in image_refs.items():m.setdefault('image_sha256',{})[path]=im['sha256']
 n=status_counts.get('needs_review',0)
 m['remaining_acceptance_gates']=[x for x in m.get('remaining_acceptance_gates',[]) if not x.startswith(tuple(f'{i} in-scope targets still have needs_review' for i in range(0,2000)))]
 m['remaining_acceptance_gates'].insert(0,f'{n} in-scope targets still have needs_review status and require source verification.')
 writej(manifest_path,m)
 receipt_dir.mkdir(parents=True,exist_ok=True)
 writej(receipt,{'batch_id':batch_id,'batch_sha256':batch_hash,'batch_path':batch_item['batch_path'],
  'unit_ids':batch_item['unit_ids'],'unit_count':len(batch_item['unit_ids']),'scope_sha256_after_registration':m['recurated_scope_sha256'],
  'status_counts_after_registration':status_counts,'registered_at':batch['reviewed_at'],'append_only':True})
 print(json.dumps({'registered':batch_id,'batch_sha256':batch_hash,'units':len(new_records),
  'status_counts':status_counts,'scope_sha256':m['recurated_scope_sha256'],'receipt':str(receipt.relative_to(root))},ensure_ascii=False,indent=2))
if __name__=='__main__':main()