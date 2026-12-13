"""Development-only PyMuPDF/Tesseract comparison with explicit boundary guards."""
from collections import Counter
from copy import deepcopy
import hashlib
import json
import re

from automation_v2 import ROOT, OUT, load, save, trim_header_prefix_spans, root_number, require_pymupdf
from curation_common import read_jsonl, write_jsonl, excluded_layout, structural_number
from compare_tesseract_units import (grouped_lines, spatial, line_mapping, extract, diff,
                                    errors, error_coverage, regions_from_spans,
                                    regions_for_amendment, normalize)
from run_tesseract_pilot import digest
from build_explanations import heading as existing_explanation_heading

PREFIX='audit/automation_v2/'
CFG='200dpi-psm6'


def body_band(pos):
    """Derive header/footer from printed markers, never a fixed height crop."""
    lines=grouped_lines(pos['words']);top=None;bottom=pos['height'];evidence=[]
    for line in lines:
        text=' '.join(w['t'] for w in line)
        compact=re.sub(r'\s+','',text)
        center=(min(w['x'] for w in line)+max(w['x']+w['w'] for w in line))/2
        # Labels may contain OCR letters; identify their punctuation/position,
        # without rewriting the marker or any body character.
        marker=re.fullmatch(r'[-.]+([0-9A-Za-z]{1,5})[-.]+',compact)
        if (top is None and marker and (re.search(r'\d',marker[1]) or structural_number(marker[1]) is not None) and
                abs(center-pos['width']/2)<pos['width']*.15):
            top=max(w['y']+w['h'] for w in line)+1
            evidence.append({'kind':'printed_page_marker','text':text,'bbox_y':top})
        if re.match(r'^SK\s*No',text,re.I):
            bottom=min(w['y'] for w in line)-1
            evidence.append({'kind':'footer_marker','text':text,'bbox_y':bottom})
            break
    if top is None:
        raise ValueError('Printed page marker missing; dynamic body boundary unresolved')
    # A standalone printed continuation cue is not a real unit heading.
    for line in reversed(lines):
        text=' '.join(w['t'] for w in line)
        y=min(w['y'] for w in line)
        if y<bottom and re.search(r'(?:\.\s*){3,}$',text):
            bottom=y-1
            evidence.append({'kind':'continuation_cue','text':text,'bbox_y':bottom})
            break
        if y<bottom and y>top:
            break
    return top,bottom,evidence


def bounded_lines(pos):
    top,bottom,evidence=body_band(pos)
    return [line for line in grouped_lines(pos['words'])
            if top<=sum(w['y']+w['h']/2 for w in line)/len(line)<=bottom],evidence


def dynamic_regions(unit,pages,positions):
    evidence=[];regions=[]
    if unit['unit_kind']=='article':
        unit,removed=trim_header_prefix_spans(unit,pages)
        evidence.extend(removed)
    if unit['unit_kind']=='amendment_item':
        number=int(unit['unit_id'].rsplit('-',1)[1])
        for p in unit['pdf_pages']:
            pos=positions[unit['law_id'],p];top,bottom,excluded=body_band(pos)
            evidence.extend({'pdf_page':p,**e} for e in excluded)
            lines,_=bounded_lines(pos)
            start=top;end=bottom;found=False
            for line in lines:
                text=' '.join(w['t'] for w in line)
                match=re.match(r'^(\d+)\.\s+[A-Z]',text)
                if match and int(match[1])==number:
                    start=min(w['y'] for w in line)-1;found=True
                if match and int(match[1])==number+1:
                    end=min(w['y'] for w in line)-1
            if p==unit['pdf_pages'][0] and not found:
                raise ValueError('Primary amendment label missing')
            regions.append({'pdf_page':p,'x0':0,'x1':pos['width'],'y0':start,'y1':end})
        return unit,regions,evidence
    for span in unit['source_spans']:
        key=unit['law_id'],span['pdf_page'];pos=positions[key];page=pages[key]
        top,bottom,excluded=body_band(pos)
        evidence.extend({'pdf_page':key[1],**e} for e in excluded)
        mapped=line_mapping(page,pos);layout=excluded_layout([page]);words=[]
        for line in range(span['line_start'],span['line_end']+1):
            text=page['raw_text'].splitlines()[line-1].strip()
            if not text or (key[1],line) in layout:
                continue
            if unit['unit_kind']=='article':
                if span==unit['source_spans'][0] and line==span['line_start']:
                    continue
                if re.match(r'^(BAB|BUKU|Bagian|Paragraf)\b',text):
                    break
            selected=[w for w in mapped.get(line,[]) if top<=w['y']+w['h']/2<=bottom]
            if selected:
                # Partial mapping must not silently discard a substantive token.
                if ''.join(text.split())!=''.join(w['t'] for w in selected):
                    evidence.append({'pdf_page':key[1],'line':line,'kind':'partial_token_map',
                                     'source_line':text,'mapped_text':' '.join(w['t'] for w in selected)})
                words.extend(selected)
            else:
                evidence.append({'pdf_page':key[1],'line':line,'kind':'unmapped_or_layout_line','text':text})
        if not words:
            raise ValueError('Primary source span has no located body words')
        regions.append({'pdf_page':key[1],'x0':0,'x1':pos['width'],
                        'y0':min(w['y'] for w in words)-1,'y1':max(w['y']+w['h'] for w in words)+1})
    return unit,regions,evidence


def heading_kind(text):
    parsed=existing_explanation_heading(text,'UU-1-2026','VII')
    if parsed:
        kind,value=parsed
        if kind=='article' and str(value).isdigit():
            value=int(value)
        return kind,value
    if root_number(text) is not None:
        return 'article',root_number(text)
    match=re.fullmatch(r'Ayat\s*\(([0-9OIlLT ]+)\)',text)
    if match:
        return 'paragraph',structural_number(match[1])
    match=re.fullmatch(r'Huruf\s*([a-z])',text)
    if match:
        return 'letter',match[1]
    match=re.fullmatch(r'Angka\s+([0-9OIlLT]+)',text)
    if match:
        return 'item',structural_number(match[1])
    return None


def independent_ocr_regions(unit,ocr_positions):
    """Locate OCR boundaries by printed labels, without primary text similarity."""
    regions=[];evidence=[]
    for p in unit['pdf_pages']:
        pos=ocr_positions[unit['law_id'],p];lines,excluded=bounded_lines(pos)
        evidence.extend({'pdf_page':p,**e} for e in excluded)
        texts=[' '.join(w['t'] for w in line) for line in lines]
        top,bottom,_=body_band(pos);start=top;end=bottom
        if unit['unit_kind']=='article':
            number=int(unit['unit_id'].rsplit('-',1)[1])
            roots=[(i,root_number(t.strip(' |\"\''))) for i,t in enumerate(texts)
                   if root_number(t.strip(' |\"\'')) is not None]
            if p==unit['pdf_pages'][0]:
                hits=[i for i,n in roots if n==number]
                if len(hits)!=1:
                    raise ValueError('OCR root article heading missing/ambiguous')
                start=max(w['y']+w['h'] for w in lines[hits[0]])+1
            elif any(n==number for _,n in roots):
                raise ValueError('Repeated root on continuation page')
            stops=[min(w['y'] for w in lines[i])-1 for i,n in roots if n>number]
            stops += [min(w['y'] for w in line)-1 for line,t in zip(lines,texts)
                      if re.match(r'^(BAB|BUKU|Bagian|Paragraf)\b',t) and min(w['y'] for w in line)>start]
            if stops:
                end=min(stops)
        elif unit['unit_kind']=='amendment_item':
            number=int(unit['unit_id'].rsplit('-',1)[1])
            labels=[(i,int(m[1])) for i,t in enumerate(texts) if (m:=re.match(r'^(\d+)\.\s+[A-Z]',t))]
            if p==unit['pdf_pages'][0]:
                hits=[i for i,n in labels if n==number]
                if len(hits)!=1:
                    raise ValueError('OCR amendment item label missing/ambiguous')
                start=min(w['y'] for w in lines[hits[0]])-1
            stops=[min(w['y'] for w in lines[i])-1 for i,n in labels if n==number+1]
            if stops:
                end=min(stops)
        else:
            refs=unit.get('heading_refs',{})
            leaf=next((kind for kind in ['letter','paragraph','article'] if kind in refs),None)
            if leaf is None:
                raise ValueError('Explanation leaf label unavailable')
            target=heading_kind(refs[leaf]['raw'])
            if target is None:
                raise ValueError('Unsupported explanation leaf label; cannot infer a boundary')
            if refs[leaf]['pdf_page']==p:
                hits=[];active={}
                for i,t in enumerate(texts):
                    label=heading_kind(t)
                    if label:
                        kind,value=label
                        active[kind]=value
                        if kind=='item':
                            active.pop('article',None);active.pop('paragraph',None)
                        elif kind=='article':
                            active.pop('paragraph',None);active.pop('letter',None)
                        elif kind=='paragraph':
                            active.pop('letter',None)
                    if label==target:
                        parents=[heading_kind(refs[k]['raw']) for k in ['item','article','paragraph'] if k in refs and k!=leaf]
                        if all(k not in active or active[k]==v for k,v in parents if k in ['item','article','paragraph']):
                            hits.append(i)
                if len(hits)!=1:
                    raise ValueError('OCR explanation leaf missing/ambiguous')
                start=max(w['y']+w['h'] for w in lines[hits[0]])+1
            elif p==unit['pdf_pages'][0]:
                raise ValueError('Explanation parent leaf outside first selected page')
            stops=[min(w['y'] for w in line)-1 for line,t in zip(lines,texts)
                   if heading_kind(t) is not None and min(w['y'] for w in line)>start]
            if stops:
                end=min(stops)
        if end<=start:
            raise ValueError('OCR boundary inverted')
        regions.append({'pdf_page':p,'x0':0,'x1':pos['width'],'y0':start,'y1':end})
    return regions,evidence


def development_units():
    initial=json.loads((ROOT/'audit/tesseract_ind_pilot/selection.json').read_text())['units']
    extras=json.loads((ROOT/'audit/tesseract_ind_pilot/extension_selection.json').read_text())['units']
    extras=[u for u in extras if u['batch']==1]
    # Extension explanations retain the full curated hierarchy metadata.
    explanations={u['unit_id']:u for u in read_jsonl('data/curated/explanations.jsonl')}
    return [{**(explanations.get(u['unit_id'],{})),**u} for u in initial+extras]


def main():
    positions={(r['law_id'],r['pdf_page']):r for r in read_jsonl(PREFIX+'primary_development_pages.jsonl')}
    pages={(r['law_id'],r['pdf_page']):r for law in ['UU-1-2023','UU-1-2026'] for r in read_jsonl(f'data/pages/{law}.jsonl')}
    old=read_jsonl('audit/tesseract_ind_pilot/pages.jsonl')+read_jsonl('audit/tesseract_ind_pilot/extension_pages.jsonl')
    ocr={}
    for row in old:
        if row['config_id']!=CFG:
            continue
        identity=row['identity'];key=identity['law_id'],identity['pdf_page'];dpi=identity['dpi']
        ocr[key]={'width':positions[key]['width'],'height':positions[key]['height'],
                  'words':[{**w,**{k:w[k]*72/dpi for k in ['x','y','w','h']}} for w in row['words']]}
    gold={r['unit_id']:r['text'] for r in read_jsonl('audit/tesseract_ind_pilot/adjudications.jsonl') if r['review_status']=='verified_source'}
    results=[]
    for unit in development_units():
        for mode in ['baseline','candidate']:
            result={'unit_id':unit['unit_id'],'unit_kind':unit['unit_kind'],'law_id':unit['law_id'],
                    'source_sha256':unit['source_sha256'],'pdf_pages':unit['pdf_pages'],'mode':mode,
                    'primary_engine':'PyMuPDF','config_id':CFG,'review_status':'needs_review'}
            try:
                if mode=='candidate':
                    fixed=unit;evidence=[]
                    if unit['unit_kind']=='article':
                        fixed,evidence=trim_header_prefix_spans(unit,pages)
                    # Both streams locate their own complete printed unit. Old
                    # line numbers cannot truncate the current PyMuPDF stream.
                    regions,primary_evidence=independent_ocr_regions(fixed,positions)
                    evidence+=primary_evidence
                else:
                    fixed=unit
                    regions,evidence=(regions_for_amendment(unit,pages,positions) if unit['unit_kind']=='amendment_item'
                                      else regions_from_spans(unit,pages,positions))
                primary='\n'.join(extract(positions[unit['law_id'],r['pdf_page']]['words'],[r])[0] for r in regions)
                secondary_regions,secondary_evidence=independent_ocr_regions(fixed,ocr)
                secondary='\n'.join(extract(ocr[unit['law_id'],r['pdf_page']]['words'],[r])[0] for r in secondary_regions)
                result.update(raw_primary=primary,raw_secondary=secondary,regions=regions,
                              secondary_regions=secondary_regions,alignment_evidence=evidence,
                              secondary_boundary_evidence=secondary_evidence,**diff(primary,secondary))
                if not primary.strip() or not secondary.strip():
                    raise ValueError('Empty unit body')
                if any(e.get('kind')=='partial_token_map' for e in evidence):
                    result['text_comparison_class']=result['comparison_class']
                    result.update(comparison_class='missing_or_boundary',reason='Partial primary token map requires diagnosis')
                if unit['unit_id'] in gold:
                    text=gold[unit['unit_id']]
                    result.update(gold_sha256=hashlib.sha256(text.encode()).hexdigest(),
                                  primary_errors=errors(primary,text),ocr_errors=errors(secondary,text),
                                  known_error_coverage=error_coverage(primary,secondary,text))
            except ValueError as error:
                result.update(comparison_class='missing_or_boundary',reason=str(error))
            results.append(result)
    write_jsonl(PREFIX+'development_comparisons.jsonl',results)
    summary={mode:{'units':72,'classes':dict(Counter(r['comparison_class'] for r in results if r['mode']==mode)),
                   'gold_measured':sum('ocr_errors' in r for r in results if r['mode']==mode)} for mode in ['baseline','candidate']}
    for mode in summary:
        summary[mode]['review_queue']=sum(v for k,v in summary[mode]['classes'].items() if k not in {'machine_agreement','format_only'})
    summary['review_queue_reduction']=1-summary['candidate']['review_queue']/summary['baseline']['review_queue']
    summary['note']='Development only; direct PyMuPDF primary, independent OCR label boundaries. Not a fresh holdout.'
    save('development_metrics.json',summary)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
