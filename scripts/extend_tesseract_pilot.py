"""Preselect bounded extra batches and collect independent agreement candidates."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import random

from curation_common import ROOT, read_jsonl, write_jsonl
from run_tesseract_pilot import OUT, freeze, write_json, digest
from execute_tesseract_pilot import task, extract_bbox, CACHE
from compare_tesseract_units import regions_from_spans, regions_for_amendment, extract, diff


def selection():
    initial=json.loads((OUT/'selection.json').read_text())['units']
    used={u['unit_id'] for u in initial}
    rng=random.Random(20261213)
    sources=json.loads((OUT/'baseline.json').read_text())['source_manifest']
    pools={}
    pools['article']=[{**u,'unit_kind':'article'} for u in read_jsonl('data/curated/normative_units.jsonl') if u['unit_type']=='pasal' and u['unit_id'] not in used]
    pools['amendment_item']=[{'unit_id':u['item_id'],'unit_kind':'amendment_item','law_id':'UU-1-2026',
                              'pdf_pages':u['source_2026_pdf_pages_visual'],'text':u['text_2026_candidate'],
                              'operation':u['operation_verified']} for u in read_jsonl('data/curated/amendments_2026.jsonl') if u['item_id'] not in used]
    for law in ['UU-1-2023','UU-1-2026']:
        pools[law]=[{**u,'unit_kind':'explanation'} for u in read_jsonl('data/curated/explanations.jsonl') if u['law_id']==law and u['scope']=='kuhp' and u['unit_id'] not in used]
    for pool in pools.values():
        rng.shuffle(pool)
    out=[]
    def take(pool, count, predicate=lambda u:True):
        available=[u for u in pools[pool] if u['unit_id'] not in used and predicate(u)]
        if len(available)<count:
            raise ValueError('Insufficient sampling stratum '+pool)
        chosen=available[:count]
        used.update(u['unit_id'] for u in chosen)
        return chosen
    for batch in range(1,4):
        chosen=take('article',7,lambda u:len(u['text'])<400)+take('article',7,lambda u:len(u['text'])>=400)
        chosen+=take('amendment_item',4)
        for law in ['UU-1-2023','UU-1-2026']:
            chosen+=take(law,1,lambda u:len(u['text'])>=200)+take(law,2,lambda u:len(u['text'])<200)
        for u in chosen:
            out.append({**u,'batch':batch,'split':'extension','source_sha256':sources[u['law_id']]['sha256'],
                        'candidate_text':u['text'],'gold_text':None})
    return {'seed':20261213,'rule':'Each 24-unit batch: 7 short + 7 longer articles, 4 amendments, 3 explanations per source (1 longer, 2 shorter). Preselected before OCR. Stop at >=30 agreement/format-only units or 120 total units.',
            'units':out,'maximum_total_units':120}


def main():
    freeze('extension_selection.json',selection())
    units=json.loads((OUT/'extension_selection.json').read_text())['units']
    chosen=json.loads((OUT/'chosen_config.json').read_text())
    current_hash=digest(ROOT/'scripts/compare_tesseract_units.py')
    if current_hash!=chosen['comparison_script_sha256']:
        repair_path=OUT/'parser_repair.json'
        repair=json.loads(repair_path.read_text()) if repair_path.exists() else {}
        if (repair.get('current_comparison_script_sha256')!=current_hash or
                repair.get('config_id')!=chosen['config_id'] or not repair.get('holdout_note')):
            raise ValueError('Comparison changed without a documented repair and exposed-holdout limitation')
    cfg=chosen['config_id']
    dpi=int(cfg.split('dpi')[0]);psm=int(cfg.rsplit('psm',1)[1])
    settings=json.loads((OUT/'environment.json').read_text())
    positions={(p['law_id'],p['pdf_page']):p for p in read_jsonl('audit/tesseract_ind_pilot/pdf_word_positions.jsonl')}
    if (OUT/'extension_word_positions.jsonl').exists():
        positions.update({(p['law_id'],p['pdf_page']):p for p in read_jsonl('audit/tesseract_ind_pilot/extension_word_positions.jsonl')})
    initial=[]
    for split in ['calibration','holdout']:
        initial += [r for r in read_jsonl(f'audit/tesseract_ind_pilot/{split}_unit_diffs.jsonl') if r.get('config_id')==cfg]
    pages={(p['law_id'],p['pdf_page']):p for law in ['UU-1-2023','UU-1-2026'] for p in read_jsonl(f'data/pages/{law}.jsonl')}
    windows={(p['law_id'],p['pdf_page']):p for path in ['audit/secondary_ocr_pages.jsonl','audit/secondary_ocr_amendment_pages_2026.jsonl'] for p in read_jsonl(path)}
    all_ocr={};results=[]
    for batch in range(1,4):
        batch_units=[u for u in units if u['batch']==batch]
        pairs=sorted({(u['law_id'],p) for u in batch_units for p in u['pdf_pages']})
        for law,p in pairs:
            if (law,p) not in positions:
                file=CACHE/'bbox'/law/f'{p:03}.html';file.parent.mkdir(parents=True,exist_ok=True)
                positions[law,p]={'law_id':law,'pdf_page':p,'source_sha256':settings['sources'][law]['sha256'],
                                 **extract_bbox(settings['pdftotext'], ROOT/settings['sources'][law]['local_path'],p,file)}
        write_jsonl('audit/tesseract_ind_pilot/extension_word_positions.jsonl',sorted(positions.values(),key=lambda r:(r['law_id'],r['pdf_page'])))
        with ThreadPoolExecutor(max_workers=2) as pool:
            future_to_pair={pool.submit(task,law,p,dpi,psm,settings):(law,p) for law,p in pairs}
            for i,future in enumerate(as_completed(future_to_pair),1):
                pair=future_to_pair[future];all_ocr[pair]=future.result()
                write_jsonl('audit/tesseract_ind_pilot/extension_pages.jsonl', sorted(all_ocr.values(),key=lambda r:(r['identity']['law_id'],r['identity']['pdf_page'])))
                print(f'Extension batch {batch}: OCR page {i}/{len(pairs)}',flush=True)
        for unit in batch_units:
            try:
                regions,evidence=(regions_for_amendment(unit,pages,positions) if unit['unit_kind']=='amendment_item' else regions_from_spans(unit,pages,positions))
                primary=[];secondary=[];win=[]
                for region in regions:
                    key=unit['law_id'],region['pdf_page']
                    primary.append(extract(positions[key]['words'],[region])[0])
                    if all_ocr[key]['process_status']!='success':
                        raise ValueError('OCR failed on '+str(key))
                    secondary.append(extract(all_ocr[key]['words'],[region],dpi)[0])
                    win.append(extract(windows[key]['words'],[region],120)[0])
                primary='\n'.join(primary);secondary='\n'.join(secondary);win='\n'.join(win)
                for config,text in [(cfg,secondary),('windows_en_US',win)]:
                    result={'unit_id':unit['unit_id'],'law_id':unit['law_id'],'source_sha256':unit['source_sha256'],
                            'pdf_pages':unit['pdf_pages'],'batch':batch,'split':'extension','config_id':config,
                            'regions':regions,'alignment_evidence':evidence,'raw_primary':primary,'raw_secondary':text,
                            'review_status':'needs_review','alignment_status':'candidate_needs_visual_boundary_confirmation',**diff(primary,text)}
                    if not text.strip():
                        result.update(comparison_class='missing_or_boundary',review_status='quarantined')
                    results.append(result)
            except ValueError as error:
                # Both paired pipelines share this failed geometry. Keep both
                # denominators complete instead of dropping Windows failures.
                for config in [cfg,'windows_en_US']:
                    results.append({'unit_id':unit['unit_id'],'law_id':unit['law_id'],'source_sha256':unit['source_sha256'],
                                    'pdf_pages':unit['pdf_pages'],'batch':batch,'split':'extension','config_id':config,
                                    'review_status':'quarantined','comparison_class':'missing_or_boundary','reason':str(error)})
        write_jsonl('audit/tesseract_ind_pilot/extension_unit_diffs.jsonl',results)
        agreements=[r for r in initial+results if r.get('config_id')==cfg and r['comparison_class'] in {'machine_agreement','format_only'}]
        write_json('extension_progress.json',{'batches_completed':batch,'total_unique_units_processed':48+24*batch,
                                            'agreement_and_format_only_candidates':len(agreements),'chosen_config':cfg})
        print(f'Agreement pool after batch {batch}: {len(agreements)}',flush=True)
        if len(agreements)>=30:
            break


if __name__=='__main__':
    main()
