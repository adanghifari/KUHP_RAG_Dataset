from __future__ import annotations
import argparse, copy, hashlib, json
from collections import Counter
from pathlib import Path

SOURCE = {
    'UU-1-2023': '975fc86cfa63204ee21810cb7a99918c3a16b5fd47e58dadd9562c5ff3f1dfa0',
    'UU-1-2026': '30093fb70627df6a22327bb58a959502634d4efc110cd931291dd135b6eef389',
}

# Exact canonical explanation units transcribed from rendered PDF pages and
# checked against the source images listed below. Scope v1 and its ledgers are
# intentionally read-only inputs; this script emits a new recuration version.
ROWS = [
  dict(id='UU-1-2023:penjelasan:pasal-110:ayat-3', origin='UU-1-2023:penjelasan:pasal-110:ayat-5', law='UU-1-2023', article='110', paragraph=3, page=267, label_line=36, spans=[{'pdf_page':267,'line_start':37,'line_end':37}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p267-200dpi.png',267,'primary')], reason='Scope v1 Ayat (5) points to rendered Ayat (3); v2 restores the printed source locator.'),
  dict(id='UU-1-2023:penjelasan:pasal-411:ayat-3', origin='UU-1-2023:penjelasan:pasal-411:ayat-3', law='UU-1-2023', article='411', paragraph=3, page=310, label_line=45, spans=[{'pdf_page':310,'line_start':46,'line_end':46}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p310-200dpi.png',310,'primary'),('audit/full_corpus_v1/source_review_images/UU-1-2023-p311-200dpi.png',311,'continuation')], reason='Split the frozen combined Ayat (3)/(4) record at the verified source boundary.'),
  dict(id='UU-1-2023:penjelasan:pasal-411:ayat-4', origin='UU-1-2023:penjelasan:pasal-411:ayat-3', law='UU-1-2023', article='411', paragraph=4, page=311, label_line=5, spans=[{'pdf_page':311,'line_start':6,'line_end':6}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p310-200dpi.png',310,'continuation_context'),('audit/full_corpus_v1/source_review_images/UU-1-2023-p311-200dpi.png',311,'primary')], reason='New canonical unit for the separate Ayat (4) entry missing from the frozen scope.'),
  dict(id='UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-3', origin='UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5', law='UU-1-2026', article='103', paragraph=3, item=19, page=62, label_line=27, spans=[{'pdf_page':62,'line_start':28,'line_end':28}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2026-p061-200dpi.png',61,'context'),('audit/full_corpus_v1/source_review_images/UU-1-2026-p062-200dpi.png',62,'primary')], reason='Rendered p.62 prints Ayat (3) at the former frozen Ayat (5) location.'),
  dict(id='UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5', origin='UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5:fragment-2', law='UU-1-2026', article='103', paragraph=5, item=19, page=62, label_line=31, spans=[{'pdf_page':62,'line_start':32,'line_end':32}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2026-p061-200dpi.png',61,'context'),('audit/full_corpus_v1/source_review_images/UU-1-2026-p062-200dpi.png',62,'primary')], reason='Re-key the verified separate Ayat (5) fragment to its canonical unit ID.'),
  dict(id='UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-3', origin='UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5', law='UU-1-2026', article='466', paragraph=3, item=43, page=68, label_line=40, spans=[{'pdf_page':68,'line_start':41,'line_end':41}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/zoom-p068-400dpi-068.png',68,'primary')], reason='Rendered p.68 prints Ayat (3) at the former frozen Ayat (5) location.'),
  dict(id='UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5', origin='UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5:fragment-2', law='UU-1-2026', article='466', paragraph=5, item=43, page=69, label_line=6, spans=[{'pdf_page':69,'line_start':7,'line_end':7}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2026-p069-200dpi.png',69,'primary')], reason='Re-key the actual Ayat (5) continuation into its canonical unit ID.'),
  dict(id='UU-1-2023:penjelasan:pasal-73:ayat-3', origin='UU-1-2023:penjelasan:pasal-73:ayat-5', law='UU-1-2023', article='73', paragraph=3, page=257, label_line=22, spans=[{'pdf_page':257,'line_start':23,'line_end':23}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p257-200dpi.png',257,'primary')], reason='The former Ayat (5) base row points to printed Ayat (3); source image shows later Ayat (5) separately.'),
  dict(id='UU-1-2023:penjelasan:pasal-73:ayat-5', origin='UU-1-2023:penjelasan:pasal-73:ayat-5:fragment-2', law='UU-1-2023', article='73', paragraph=5, page=257, label_line=26, spans=[{'pdf_page':257,'line_start':27,'line_end':27}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p257-200dpi.png',257,'primary')], reason='Re-key the separately printed Ayat (5) fragment to canonical Ayat (5).'),
  dict(id='UU-1-2023:penjelasan:pasal-85:ayat-3', origin='UU-1-2023:penjelasan:pasal-85:ayat-5', law='UU-1-2023', article='85', paragraph=3, page=261, label_line=29, spans=[{'pdf_page':261,'line_start':30,'line_end':32}], text='Pidana kerja sosial ini tidak dibayar karena sifatnya sebagai pidana. Oleh karena itu, pelaksanaan pidana ini tidak boleh mengandung hal-hal yang bersifat komersial.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p261-200dpi.png',261,'primary')], reason='Visually transcribed source paragraph; OCR errors in the frozen text are corrected and the true printed Ayat (3) label restored.'),
  dict(id='UU-1-2023:penjelasan:pasal-85:ayat-4', origin='UU-1-2023:penjelasan:pasal-85:ayat-4', law='UU-1-2023', article='85', paragraph=4, page=261, label_line=33, spans=[{'pdf_page':261,'line_start':34,'line_end':34}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p261-200dpi.png',261,'primary')], reason='Retain the existing Ayat (4) unit with verified printed label and text.'),
  dict(id='UU-1-2023:penjelasan:pasal-85:ayat-5', origin='UU-1-2023:penjelasan:pasal-85:ayat-5:fragment-2', law='UU-1-2023', article='85', paragraph=5, page=261, label_line=35, spans=[{'pdf_page':261,'line_start':36,'line_end':36}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p261-200dpi.png',261,'primary')], reason='Re-key the actual Ayat (5) fragment; the former base row is the substantive Ayat (3) explanation.'),
  dict(id='UU-1-2023:penjelasan:pasal-85:ayat-6', origin='UU-1-2023:penjelasan:pasal-85:ayat-6', law='UU-1-2023', article='85', paragraph=6, page=261, label_line=37, spans=[{'pdf_page':261,'line_start':38,'line_end':38}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p261-200dpi.png',261,'primary'),('audit/full_corpus_v1/source_review_images/UU-1-2023-p262-200dpi.png',262,'continuation_context')], reason='Correct the locator from p.262 page furniture to the actual Ayat (6) text on p.261.'),
  dict(id='UU-1-2023:penjelasan:pasal-92:ayat-3', origin='UU-1-2023:penjelasan:pasal-92:ayat-5', law='UU-1-2023', article='92', paragraph=3, page=263, label_line=37, spans=[{'pdf_page':263,'line_start':38,'line_end':40}], text='Ketentuan tentang pidana pengganti untuk pidana tambahan dirumuskan sebagai upaya untuk menuntaskan/menyelesaikan pelaksanaan putusan hakim.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p263-200dpi.png',263,'primary')], reason='Visually transcribed source under printed Ayat (3); OCR token “tambaharr” is corrected from the rendered PDF.'),
  dict(id='UU-1-2023:penjelasan:pasal-257:ayat-3', origin='UU-1-2023:penjelasan:pasal-257:ayat-5', law='UU-1-2023', article='257', paragraph=3, page=289, label_line=5, spans=[{'pdf_page':289,'line_start':6,'line_end':6}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_drafts/session_03_2026-12-14_v1/images/p-288.png',288,'context'),('audit/full_corpus_v1/source_review_images/UU-1-2023-p289-200dpi.png',289,'primary')], reason='The former Ayat (5) target is printed Ayat (3); page 288 context confirms this is continuation of Pasal 257.'),
  dict(id='UU-1-2023:penjelasan:pasal-395:ayat-3', origin='UU-1-2023:penjelasan:pasal-395:ayat-5', law='UU-1-2023', article='395', paragraph=3, page=308, label_line=23, spans=[{'pdf_page':308,'line_start':24,'line_end':24}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p308-200dpi.png',308,'primary')], reason='Printed Pasal 395 contains Ayat (1), (2), and (3); this “Cukup jelas” belongs to Ayat (3).'),
  dict(id='UU-1-2023:penjelasan:pasal-474:ayat-3', origin='UU-1-2023:penjelasan:pasal-474:ayat-5', law='UU-1-2023', article='474', paragraph=3, page=323, label_line=33, spans=[{'pdf_page':323,'line_start':34,'line_end':34}], text='Cukup jelas.', images=[('audit/full_corpus_v1/source_review_images/UU-1-2023-p323-200dpi.png',323,'primary')], reason='Rendered p.323 prints Pasal 474 Ayat (1)–(3); the final short explanation belongs to Ayat (3).'),
]

ALIAS = {
 'UU-1-2023:penjelasan:pasal-110:ayat-5':['UU-1-2023:penjelasan:pasal-110:ayat-3'],
 'UU-1-2023:penjelasan:pasal-73:ayat-5':['UU-1-2023:penjelasan:pasal-73:ayat-3'],
 'UU-1-2023:penjelasan:pasal-73:ayat-5:fragment-2':['UU-1-2023:penjelasan:pasal-73:ayat-5'],
 'UU-1-2023:penjelasan:pasal-85:ayat-5':['UU-1-2023:penjelasan:pasal-85:ayat-3'],
 'UU-1-2023:penjelasan:pasal-85:ayat-5:fragment-2':['UU-1-2023:penjelasan:pasal-85:ayat-5'],
 'UU-1-2023:penjelasan:pasal-92:ayat-5':['UU-1-2023:penjelasan:pasal-92:ayat-3'],
 'UU-1-2023:penjelasan:pasal-257:ayat-5':['UU-1-2023:penjelasan:pasal-257:ayat-3'],
 'UU-1-2023:penjelasan:pasal-395:ayat-5':['UU-1-2023:penjelasan:pasal-395:ayat-3'],
 'UU-1-2023:penjelasan:pasal-474:ayat-5':['UU-1-2023:penjelasan:pasal-474:ayat-3'],
 'UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5':['UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-3'],
 'UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5:fragment-2':['UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5'],
 'UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5':['UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-3'],
 'UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5:fragment-2':['UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5'],
}

SAME_ID_HOLDS = {
 'UU-1-2023:penjelasan:pasal-411:ayat-3': ['UU-1-2023:penjelasan:pasal-411:ayat-3','UU-1-2023:penjelasan:pasal-411:ayat-4'],
 'UU-1-2023:penjelasan:pasal-85:ayat-6': ['UU-1-2023:penjelasan:pasal-85:ayat-6'],
 'UU-1-2023:penjelasan:pasal-85:ayat-4': ['UU-1-2023:penjelasan:pasal-85:ayat-4'],
}

HOLD_RESOLUTIONS = {
 'UU-1-2023:penjelasan:pasal-110:ayat-5':['UU-1-2023:penjelasan:pasal-110:ayat-3'],
 'UU-1-2023:penjelasan:pasal-411:ayat-3':['UU-1-2023:penjelasan:pasal-411:ayat-3','UU-1-2023:penjelasan:pasal-411:ayat-4'],
 'UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5':['UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-3'],
 'UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5:fragment-2':['UU-1-2026:penjelasan:pasal-VII:item-19:pasal-103:ayat-5'],
 'UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-5':['UU-1-2026:penjelasan:pasal-VII:item-43:pasal-466:ayat-3'],
 'UU-1-2023:penjelasan:pasal-73:ayat-5':['UU-1-2023:penjelasan:pasal-73:ayat-3'],
 'UU-1-2023:penjelasan:pasal-85:ayat-5':['UU-1-2023:penjelasan:pasal-85:ayat-3'],
 'UU-1-2023:penjelasan:pasal-85:ayat-6':['UU-1-2023:penjelasan:pasal-85:ayat-6'],
 'UU-1-2023:penjelasan:pasal-92:ayat-5':['UU-1-2023:penjelasan:pasal-92:ayat-3'],
 'UU-1-2023:penjelasan:pasal-257:ayat-5':['UU-1-2023:penjelasan:pasal-257:ayat-3'],
 'UU-1-2023:penjelasan:pasal-395:ayat-5':['UU-1-2023:penjelasan:pasal-395:ayat-3'],
 'UU-1-2023:penjelasan:pasal-474:ayat-5':['UU-1-2023:penjelasan:pasal-474:ayat-3'],
}


def sha_bytes(data: bytes) -> str: return hashlib.sha256(data).hexdigest()
def sha_file(path: Path) -> str: return sha_bytes(path.read_bytes())
def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows),encoding='utf-8')
def read_jsonl(path: Path) -> list[dict]: return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]
def raw_jsonl_map(path: Path, key: str) -> tuple[dict,dict]:
    rows={}; raw={}
    for line in path.read_bytes().splitlines():
        if not line.strip(): continue
        row=json.loads(line.decode('utf-8')); rows[row[key]]=row; raw[row[key]]=line
    return rows,raw

def main() -> None:
    parser=argparse.ArgumentParser(description='Prepare versioned explanation scope recuration v2; does not modify v1 ledgers.')
    parser.add_argument('--root',type=Path,default=Path('.'))
    parser.add_argument('--force-generated-output',action='store_true',help='Overwrite only the five generated v2 data artifacts, never v1 inputs.')
    args=parser.parse_args(); root=args.root.resolve()
    out=root/'audit'/'recuration_v2'
    if (out/'manifest.json').exists():
        if not args.force_generated_output: raise SystemExit(f'Refusing to overwrite existing artifact directory: {out}')
        for name in ['manifest.json','scope_manifest_v2.json','recurated_explanations.jsonl','supersession_map.jsonl','source_review_evidence.jsonl','hold_resolutions.jsonl']:
            target=out/name
            if target.exists(): target.unlink()
    scope_path=root/'audit'/'automation_v2'/'scope_manifest.json'
    scope=json.loads(scope_path.read_text(encoding='utf-8'))
    original_targets=scope['targets']; original_by={x['unit_id']:x for x in original_targets}
    curated_path=root/'data'/'curated'/'explanations.jsonl'
    curated,curated_raw=raw_jsonl_map(curated_path,'unit_id')
    source_reviews=read_jsonl(root/'audit'/'full_corpus_v1'/'source_reviews.jsonl')
    review_ids={r.get('unit_id'):r.get('review_id') for r in source_reviews if r.get('review_status')=='verified_source'}
    pages=read_jsonl(root/'audit'/'full_corpus_v1'/'primary_pages.jsonl')
    page_by={(r['law_id'],r['pdf_page']):r for r in pages}
    holds=read_jsonl(root/'audit'/'full_corpus_v1'/'source_review_holds.jsonl')
    hold_ids={h['unit_id'] for h in holds}
    if set(HOLD_RESOLUTIONS)!=hold_ids: raise SystemExit('Hold list differs from frozen source_review_holds.jsonl; stop for reconciliation.')
    target_rows=[]; evidence=[]; supersessions=[]; outputs={}
    images_seen={}
    for spec in ROWS:
        old=curated.get(spec['origin'])
        if old is None: raise SystemExit(f"Missing curated origin {spec['origin']}")
        source_hash=SOURCE[spec['law']]
        # Validate all source page ranges and image bytes before emitting evidence.
        for span in spec['spans']:
            pg=page_by.get((spec['law'],span['pdf_page']))
            if pg is None or span['line_end']>len(pg['raw_text'].splitlines()): raise SystemExit(f"Invalid source span for {spec['id']}: {span}")
        image_refs=[]
        for rel,pdf_page,role in spec['images']:
            image=root/rel
            if not image.is_file(): raise SystemExit(f'Missing source image: {rel}')
            ih=sha_file(image); images_seen[rel]=ih
            image_refs.append({'pdf_page':pdf_page,'path':rel.replace('\\','/'),'sha256':ih,'role':role})
        if spec['law'].startswith('UU-1-2026'):
            ctx={'roman':'VII','item':spec['item'],'article':spec['article'],'paragraph':spec['paragraph']}
            parent=f"UU-1-2026:pasal-vii:item-{spec['item']}"
            # These notes explain the text as amended in 2026. Point to the amendment
            # item itself rather than a pre-amendment subparagraph that may not exist.
            target=parent
            mapping='amendment_context_only'
        else:
            ctx={'article':spec['article'],'paragraph':spec['paragraph']}
            if spec['id']=='UU-1-2023:penjelasan:pasal-85:ayat-4':
                # The curated norm ledger has the paragraph inside the full article
                # text but no standalone Ayat (4) child row; retain paragraph context
                # while attaching it to the verified article-level target.
                parent=f"UU-1-2023:pasal-{spec['article']}"
            else:
                parent=f"UU-1-2023:pasal-{spec['article']}:ayat-{spec['paragraph']}"
            target=parent; mapping='candidate_mapped'
        row=copy.deepcopy(old)
        row.update({
          'unit_id':spec['id'],'pdf_pages':sorted({x['pdf_page'] for x in spec['spans']}),
          'parent_id':parent,'target_ref':target,'target_status':'existing_candidate',
          'context':ctx,'text':spec['text'],'source_spans':spec['spans'],
          'mapping_status':mapping,'review_status':'verified_source',
          'heading_refs':copy.deepcopy(row.get('heading_refs',{})),
        })
        if mapping=='candidate_mapped': row['candidate_target_id']=None
        else: row['candidate_target_id']=None
        row.setdefault('heading_refs',{})['paragraph']={'raw':f"Ayat ({spec['paragraph']})",'pdf_page':spec['page'],'line':spec['label_line']}
        # The article/item headings are preserved where they were recorded; the
        # source evidence separately records continuation pages and context.
        outputs[spec['id']]=row
        proof_raw='\n'.join(line for span in spec['spans'] for line in page_by[(spec['law'],span['pdf_page'])]['raw_text'].splitlines()[span['line_start']-1:span['line_end']])
        evidence.append({
          'review_id':f"recuration-visual-v2:{spec['id']}",'unit_id':spec['id'],
          'law_id':spec['law'],'source_sha256':source_hash,'review_status':'verified_source',
          'reviewed_at':'2026-12-15','reviewer':'OpenAI assistant (direct inspection of rendered source PDF)',
          'review_method':'visual_page_review_with_page_context','verified_pdf_pages':row['pdf_pages'],
          'verified_source_spans':spec['spans'],'verified_source_text':spec['text'],
          'verified_source_text_sha256':sha_bytes(spec['text'].encode('utf-8')),
          'source_text_layer_excerpt':proof_raw,
          'source_text_layer_excerpt_sha256':sha_bytes(proof_raw.encode('utf-8')),
          'heading_label':f"Ayat ({spec['paragraph']})",
          'heading_locator':{'pdf_page':spec['page'],'line':spec['label_line']},
          'source_images':image_refs,'finding':spec['reason'],
          'source_review_ledger_registration':'versioned_recuration_v2_evidence; not appended to frozen v1 ledger',
        })
        if spec['id'] in outputs and spec['id'] in [x['id'] for x in ROWS[:len(evidence)-1]]: raise SystemExit(f'Duplicate canonical ID {spec["id"]}')
    # Explicit source identity replacement map, including fragment IDs re-keyed to canonical Ayat (5).
    for old_id,new_ids in ALIAS.items():
        if old_id not in original_by: raise SystemExit(f'Alias source missing from frozen scope: {old_id}')
        if old_id not in curated: raise SystemExit(f'Alias source missing from curated ledger: {old_id}')
        supersessions.append({'old_unit_id':old_id,'new_unit_ids':new_ids,'operation':'rekey_source_identity','old_scope_target_sha256':sha_bytes(json.dumps(original_by[old_id],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()),'old_curated_record_sha256':sha_bytes(curated_raw[old_id]),'reason':'Printed paragraph label and source location require a canonical paragraph ID; the frozen target is retained only as a superseded alias.'})
    for old_id,new_ids in SAME_ID_HOLDS.items():
        supersessions.append({'old_unit_id':old_id,'new_unit_ids':new_ids,'operation':'split_or_correct_same_identity','old_scope_target_sha256':sha_bytes(json.dumps(original_by[old_id],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()),'old_curated_record_sha256':sha_bytes(curated_raw[old_id]),'reason':'Source identity is corrected in v2; Ayat (3)/(4) are split where required. Frozen v1 record remains unchanged.'})
    # Recurated target rows for the versioned scope. Drop all old aliases, patch same-ID records,
    # and insert canonical replacements exactly once in place of the relevant source IDs.
    alias_sources=set(ALIAS)
    v2_targets=[]; inserted=set()
    specs_by_id={x['id']:x for x in ROWS}
    old_to_new=ALIAS
    for old_target in original_targets:
        old_id=old_target['unit_id']
        if old_id in old_to_new:
            for new_id in old_to_new[old_id]:
                if new_id not in inserted:
                    v2_targets.append(None); inserted.add(new_id)
            continue
        if old_id in SAME_ID_HOLDS:
            for new_id in SAME_ID_HOLDS[old_id]:
                if new_id not in inserted:
                    v2_targets.append(None); inserted.add(new_id)
            continue
        v2_targets.append(copy.deepcopy(old_target))
    expected_new=set(outputs)
    if inserted!=expected_new:
        missing=expected_new-inserted; extra=inserted-expected_new
        raise SystemExit(f'Recuration target insertion mismatch: missing={sorted(missing)} extra={sorted(extra)}')
    # Replace placeholders with canonical target records based on their source scope rows.
    scope_origin={}
    for old_id,new_ids in ALIAS.items():
        for new_id in new_ids: scope_origin.setdefault(new_id,old_id)
    for old_id,new_ids in SAME_ID_HOLDS.items():
        for new_id in new_ids: scope_origin.setdefault(new_id,old_id)
    rebuilt=[]
    for target_row in v2_targets:
        if target_row is not None:
            rebuilt.append(target_row); continue
        # Placeholder order is matched to canonical IDs in the original traversal order below.
    # Recreate sequentially deterministically, substituting each affected target as encountered.
    affected_order=[]; seen=set()
    for old_target in original_targets:
        oid=old_target['unit_id']
        mapped=old_to_new.get(oid) or SAME_ID_HOLDS.get(oid)
        if mapped:
            for nid in mapped:
                if nid not in seen: affected_order.append(nid); seen.add(nid)
    if set(affected_order)!=expected_new: raise SystemExit('Affected target order does not cover canonical records.')
    order_iter=iter(affected_order); rebuilt=[]
    for target_row in v2_targets:
        if target_row is not None: rebuilt.append(target_row)
        else:
            nid=next(order_iter); r=outputs[nid]
            spec=specs_by_id[nid]
            target={
              'unit_id':nid,'unit_kind':'explanation','law_id':r['law_id'],
              'pdf_pages':r['pdf_pages'],'source_sha256':r['source_sha256'],'official_url':r['official_url'],
              'parent_id':r['parent_id'],'baseline_review_status':'verified_source',
              'input_record':'audit/recuration_v2/recurated_explanations.jsonl','scope':'kuhp',
              'mapping_status':r['mapping_status'],'candidate_target_id':r.get('candidate_target_id'),
              'source_spans':r['source_spans'],'context':r['context'],
              'inclusion_reason':'Versioned canonical explanation unit after source-backed scope recuration',
            }
            rebuilt.append(target)
    v2_targets=rebuilt
    if len(v2_targets)!=1759: raise SystemExit(f'Expected 1759 targets after splitting Pasal 411 Ayat (3)/(4), got {len(v2_targets)}')
    if len({x['unit_id'] for x in v2_targets})!=len(v2_targets): raise SystemExit('Duplicate target ID after recuration.')
    new_scope=copy.deepcopy(scope)
    # Refresh v2 baseline status and mapping fields from the current curated ledgers,
    # rather than copying stale extraction-time values from the frozen v1 manifest.
    normative=read_jsonl(root/'data'/'curated'/'normative_units.jsonl')
    amendments=read_jsonl(root/'data'/'curated'/'amendments_2026.jsonl')
    exp_all=read_jsonl(curated_path)
    normative_by={r['unit_id']:r for r in normative}
    amendments_by={r['item_id']:r for r in amendments}
    explanations_by={r['unit_id']:r for r in exp_all}
    for target in v2_targets:
        uid=target['unit_id']
        if uid in outputs: rec=outputs[uid]
        elif target['unit_kind']=='article': rec=normative_by.get(uid)
        elif target['unit_kind']=='amendment_item': rec=amendments_by.get(uid)
        elif target['unit_kind']=='explanation': rec=explanations_by.get(uid)
        else: rec=None
        if rec is None: raise SystemExit(f'No current curated record for scope target {uid}')
        status=rec.get('review_status')
        if status not in {'verified_source','needs_review','machine_agreement'}: raise SystemExit(f'Invalid status for {uid}: {status}')
        target['baseline_review_status']=status
        if target['unit_kind']=='explanation':
            target['mapping_status']=rec.get('mapping_status')
            target['candidate_target_id']=rec.get('candidate_target_id')
            target['parent_id']=rec.get('parent_id')
    new_scope['targets']=v2_targets
    new_scope['counts']=dict(Counter(x['unit_kind'] for x in v2_targets))
    new_scope['recuration']={'version':'v2','supersedes_scope_manifest_sha256':sha_file(scope_path),'recuration_manifest':'audit/recuration_v2/manifest.json','status':'prepared_not_active','reason':'Correct explanation target identities and split one combined target using source-visual evidence; frozen v1 is unchanged.'}
    # Held old IDs now resolve to canonical units in the new scope. These are explicit disposition records, not silent status changes.
    hold_resolution_rows=[]
    for hold_id,new_ids in HOLD_RESOLUTIONS.items():
        hold_resolution_rows.append({'old_hold_unit_id':hold_id,'new_canonical_unit_ids':new_ids,'disposition':'resolved_by_versioned_recuration_v2','source_hold_finding_id':next(h['finding_id'] for h in holds if h['unit_id']==hold_id),'status_change_in_frozen_v1':False})
    write_json(out/'scope_manifest_v2.json',new_scope)
    write_jsonl(out/'recurated_explanations.jsonl',list(outputs.values()))
    write_jsonl(out/'supersession_map.jsonl',supersessions)
    write_jsonl(out/'source_review_evidence.jsonl',evidence)
    write_jsonl(out/'hold_resolutions.jsonl',hold_resolution_rows)
    manifest={
      'recuration_version':'v2','created_at_asia_jakarta_date':'2026-12-15',
      'status':'prepared_not_active','historical_scope_unchanged':True,
      'base_scope_path':'audit/automation_v2/scope_manifest.json','base_scope_sha256':sha_file(scope_path),
      'base_scope_targets':len(original_targets),'recurated_scope_path':'audit/recuration_v2/scope_manifest_v2.json',
      'recurated_scope_sha256':sha_file(out/'scope_manifest_v2.json'),'recurated_scope_targets':len(v2_targets),
      'source_sha256':SOURCE,'canonical_recurated_units':len(outputs),'supersession_records':len(supersessions),
      'source_review_evidence_records':len(evidence),'resolved_frozen_hold_records':len(hold_resolution_rows),
      'scope_counts':new_scope['counts'],'status_counts':dict(Counter(x['baseline_review_status'] for x in v2_targets)),'image_sha256':images_seen,
      'known_changes':['11 held/misidentified IDs are re-keyed or resolved through an explicit split; 4 fragment IDs become canonical Ayat (5) IDs.','Pasal 411 Ayat (3) combined text is split into distinct Ayat (3) and Ayat (4) entries; scope increases by one.','Pasal 85 Ayat (6) is re-located from p.262 page furniture to p.261.'],
      'remaining_acceptance_gates':['165 other v1 needs_review targets are not verified by this recuration.','37 explanation mapping ambiguities must be reconciled against normative units.','Legal effective-date snapshot and independent retrieval/citation QA remain outstanding.','No active RAG index is created by this preparation script.'],
    }
    write_json(out/'manifest.json',manifest)
    print(json.dumps({'status':manifest['status'],'base_targets':len(original_targets),'v2_targets':len(v2_targets),'canonical_records':len(outputs),'supersessions':len(supersessions),'hold_resolutions':len(hold_resolution_rows),'output':str(out)},ensure_ascii=False,indent=2))

if __name__=='__main__': main()