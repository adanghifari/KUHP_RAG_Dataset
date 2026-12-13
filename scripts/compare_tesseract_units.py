"""Geometric unit alignment and conservative OCR diff. No automatic legal-text edits."""
import argparse
from collections import Counter
from difflib import SequenceMatcher
import json
import re
from statistics import median
import unicodedata

from curation_common import ROOT, read_jsonl, write_jsonl, excluded_layout
from run_tesseract_pilot import OUT, digest, freeze, write_json


def normalize(text):
    text = unicodedata.normalize('NFC', text).replace('\r\n','\n')
    # Join only an explicit line break after an existing hyphen; retain the hyphen.
    text = re.sub(r'(?<=\w)-\n(?=\w)', '-', text)
    return re.sub(r'\s+', ' ', text).strip()


def grouped_lines(words):
    if not words:
        return []
    tolerance = max(1, median(w['h'] for w in words)*0.45)
    lines = []
    for word in sorted(words, key=lambda w: (w['y']+w['h']/2, w['x'])):
        center = word['y']+word['h']/2
        if not lines or abs(center-lines[-1][0]) > tolerance:
            lines.append((center, [word]))
        else:
            lines[-1][1].append(word)
    return [sorted(group, key=lambda w: w['x']) for _, group in lines]


def spatial(words):
    return '\n'.join(' '.join(w['t'] for w in line) for line in grouped_lines(words))


def inside(word, region):
    x = word['x']+word['w']/2
    y = word['y']+word['h']/2
    return region['x0'] <= x <= region['x1'] and region['y0'] <= y <= region['y1']


def line_mapping(page, positions):
    """Map exact PDF-layer tokens to physical words; unmatched tokens stay unresolved."""
    raw_tokens, raw_lines = [], []
    for line, text in enumerate(page['raw_text'].splitlines(), 1):
        for token in text.split():
            raw_tokens.append(token)
            raw_lines.append(line)
    ordered = [w for line in grouped_lines(positions['words']) for w in line]
    matcher = SequenceMatcher(None, raw_tokens, [w['t'] for w in ordered], autojunk=False)
    mapping = {}
    for a, b, count in matcher.get_matching_blocks():
        for i in range(count):
            mapping.setdefault(raw_lines[a+i], []).append(ordered[b+i])
    return mapping


def regions_from_spans(unit, pages, positions):
    regions = []
    evidence = []
    for span in unit['source_spans']:
        key = unit['law_id'], span['pdf_page']
        page, pos = pages[key], positions[key]
        mapping = line_mapping(page, pos)
        exclusions = excluded_layout([page])
        selected_lines = []
        raw = page['raw_text'].splitlines()
        for line in range(span['line_start'], span['line_end']+1):
            text = raw[line-1].strip()
            if not text or (span['pdf_page'], line) in exclusions:
                continue
            if unit['unit_kind'] == 'article':
                if line == unit['source_spans'][0]['line_start'] and span == unit['source_spans'][0]:
                    continue  # Printed root Pasal heading is outside candidate body.
                if re.match(r'^(BAB|BUKU|Bagian|Paragraf)\b', text):
                    break  # Next section belongs outside this article.
            words = mapping.get(line, [])
            # The selected scans have page numbers above 24.5% page height and
            # catchwords/footer below 90%; keep the complete excluded-word evidence.
            words = [w for w in words if pos['height']*.245 <= w['y']+w['h']/2 <= pos['height']*.90]
            if not words:
                evidence.append({'pdf_page': key[1], 'line': line, 'unmatched_raw_line': text})
            else:
                selected_lines.append((line, words))
        if not selected_lines:
            raise ValueError(f'Cannot locate source text: {unit["unit_id"]} p.{key[1]}')
        ys = [w for _, words in selected_lines for w in words]
        # Full body width retains the paragraph/list markers on the left.
        y0 = min(w['y'] for w in ys)-1
        y1 = max(w['y']+w['h'] for w in ys)+1
        region = {'pdf_page': key[1], 'x0': pos['width']*.10, 'x1': pos['width']*.96,
                  'y0': y0, 'y1': y1, 'method': 'exact PDF-token line map; contiguous vertical source span'}
        regions.append(region)
    return regions, evidence


def regions_for_amendment(unit, pages, positions):
    rows = read_jsonl('data/candidates/uu_2026_kuhp_amendment_items.jsonl')
    number = int(unit['unit_id'].rsplit('-',1)[1])
    row = next(r for r in rows if r['item_number'] == number)
    # Locate item labels only in the geometric PDF text layer, independently of OCR.
    regions = []
    for p in unit['pdf_pages']:
        pos = positions['UU-1-2026',p]
        lines = grouped_lines(pos['words'])
        start = None
        end = None
        for line in lines:
            text = ' '.join(w['t'] for w in line)
            match = re.match(r'^\s*(\d+)\.\s+[A-Z]', text)
            if match and int(match[1]) == number:
                start = min(w['y'] for w in line)-1
            elif match and int(match[1]) == number+1:
                end = min(w['y'] for w in line)-2
        if p == unit['pdf_pages'][0] and start is None:
            raise ValueError(f'Cannot locate amendment label {number} on page {p}')
        regions.append({'pdf_page': p, 'x0': pos['width']*.10, 'x1': pos['width']*.96,
                        'y0': start if start is not None else pos['height']*.25,
                        'y1': end if end is not None else pos['height']*.90,
                        'method': 'printed item label to next printed item or page body boundary'})
    return regions, []


def extract(words, regions, dpi=72):
    scale = 72/dpi
    scaled = [{**w, **{k:w[k]*scale for k in ['x','y','w','h']}} for w in words]
    included = [w for w in scaled if any(inside(w,r) for r in regions)]
    return spatial(included), included


def diff(primary, secondary):
    a, b = normalize(primary).split(), normalize(secondary).split()
    if a == b:
        return {'comparison_class': 'machine_agreement' if primary == secondary else 'format_only',
                'differences': [], 'normalized_primary': normalize(primary),
                'normalized_secondary': normalize(secondary)}
    changes = []
    for tag, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        before, after = ' '.join(a[i:j]), ' '.join(b[k:l])
        critical = bool(re.search(r'\d|\b(?:Rp|kategori|tidak|bukan|kecuali|tanpa|dan|atau|Pasal|ayat|huruf)\b|[()/]', before+' '+after, re.I))
        context_labels={'kategori','pasal','ayat','huruf','rp'}
        critical = critical or (i>0 and a[i-1].casefold() in context_labels) or (k>0 and b[k-1].casefold() in context_labels)
        changes.append({'operation':tag, 'primary_range':[i,j], 'secondary_range':[k,l],
                        'before':before, 'after':after,
                        'context_before':' '.join(a[max(0,i-5):min(len(a),j+5)]),
                        'risk':'critical_text' if critical else 'ordinary_text'})
    return {'comparison_class': 'critical_text' if any(c['risk']=='critical_text' for c in changes) else 'ordinary_text',
            'differences':changes, 'normalized_primary':normalize(primary),
            'normalized_secondary':normalize(secondary)}


def edit_distance(a, b):
    # Bit-vector Levenshtein keeps a 30k-character article practical without dependencies.
    if not a:
        return len(b)
    mask = (1 << len(a))-1
    high = 1 << (len(a)-1)
    matches = {}
    for i, token in enumerate(a):
        matches[token] = matches.get(token, 0) | (1 << i)
    positive, negative, score = mask, 0, len(a)
    for token in b:
        equal = matches.get(token, 0)
        vertical = equal | negative
        horizontal = (((equal & positive)+positive)^positive) | equal
        plus = negative | ~(horizontal | positive)
        minus = positive & horizontal
        score += bool(plus & high)-bool(minus & high)
        plus = (plus << 1) | 1
        minus <<= 1
        positive = (minus | ~(vertical | plus)) & mask
        negative = (plus & vertical) & mask
    return score


def errors(observed, reference):
    observed, reference = normalize(observed), normalize(reference)
    return {'character_edits':edit_distance(reference, observed), 'reference_characters':len(reference),
            'word_edits':edit_distance(reference.split(), observed.split()),
            'reference_words':len(reference.split())}


def error_coverage(primary, secondary, gold):
    known = diff(primary, gold)['differences']
    detected = diff(primary, secondary)['differences']
    missed=[]
    for error in known:
        a,b=error['primary_range']
        covered=any((max(a,c['primary_range'][0]) < min(b,c['primary_range'][1])) or
                    (a==b and c['primary_range'][0]<=a<=c['primary_range'][1]) or
                    (c['primary_range'][0]==c['primary_range'][1] and a<=c['primary_range'][0]<b)
                    for c in detected)
        if not covered:
            missed.append(error)
    return {'known_error_spans':len(known),'detected_error_spans':len(known)-len(missed),
            'missed_error_spans':missed,
            'note':'Exact token-range overlap diagnostic; inspect stored contexts. Not independent clinical/legal validation.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--split', choices=['calibration','holdout'], required=True)
    args=parser.parse_args()
    selection=json.loads((OUT/'selection.json').read_text(encoding='utf8'))
    units=[u for u in selection['units'] if u['split']==args.split]
    positions={(p['law_id'],p['pdf_page']):p for p in read_jsonl('audit/tesseract_ind_pilot/pdf_word_positions.jsonl')}
    pages={(p['law_id'],p['pdf_page']):p for law in ['UU-1-2023','UU-1-2026'] for p in read_jsonl(f'data/pages/{law}.jsonl')}
    ocr=read_jsonl('audit/tesseract_ind_pilot/pages.jsonl')
    ocr={(p['identity']['law_id'],p['identity']['pdf_page'],p['config_id']):p for p in ocr}
    visual={p['unit_id']:p for p in read_jsonl('audit/tesseract_ind_pilot/visual_findings.jsonl')}
    win_rows=read_jsonl('audit/secondary_ocr_pages.jsonl')+read_jsonl('audit/secondary_ocr_amendment_pages_2026.jsonl')
    windows={(p['law_id'],p['pdf_page']):p for p in win_rows}
    configs=['200dpi-psm3','200dpi-psm6','300dpi-psm3','300dpi-psm6']
    if args.split=='holdout':
        chosen=json.loads((OUT/'chosen_config.json').read_text())
        configs=[chosen['config_id']]
    results=[]
    for unit in units:
        try:
            if unit['unit_kind']=='amendment_item':
                regions, evidence=regions_for_amendment(unit,pages,positions)
            else:
                regions, evidence=regions_from_spans(unit,pages,positions)
        except ValueError as error:
            results.append({'unit_id':unit['unit_id'],'split':args.split,'alignment_status':'quarantined',
                            'comparison_class':'missing_or_boundary','reason':str(error)})
            continue
        primary=[]; win=[]
        for region in regions:
            key=unit['law_id'],region['pdf_page']
            primary.append(extract(positions[key]['words'],[region])[0])
            win.append(extract(windows[key]['words'],[region],120)[0])
        primary='\n'.join(primary);win='\n'.join(win)
        gold=visual.get(unit['unit_id'],{}).get('text',unit.get('gold_text'))
        for cfg in ['windows_en_US']+configs:
            text=win; failures=[]
            if cfg!='windows_en_US':
                fragments=[]
                for region in regions:
                    key=unit['law_id'],region['pdf_page'],cfg
                    page=ocr.get(key)
                    if not page or page['process_status']!='success':
                        failures.append(region['pdf_page']);continue
                    fragments.append(extract(page['words'],[region],page['identity']['dpi'])[0])
                text='\n'.join(fragments)
            result={'unit_id':unit['unit_id'],'split':args.split,'law_id':unit['law_id'],
                    'pdf_pages':unit['pdf_pages'],'source_sha256':unit['source_sha256'],
                    'config_id':cfg,'regions':regions,'alignment_evidence':evidence,
                    'alignment_status':'candidate_needs_visual_boundary_confirmation',
                    'raw_primary':primary,'raw_secondary':text,'raw_candidate':unit['original_candidate_text'],
                    'gold_available':gold is not None,'review_status':'needs_review', **diff(primary,text)}
            if failures or not text.strip():
                result.update(comparison_class='missing_or_boundary', review_status='quarantined', failed_pages=failures)
            if gold is not None:
                import hashlib
                result['gold_sha256']=hashlib.sha256(gold.encode()).hexdigest()
                result['ocr_errors']=errors(text,gold)
                result['primary_errors']=errors(primary,gold)
                result['known_error_coverage']=error_coverage(primary,text,gold)
            results.append(result)
    write_jsonl(f'audit/tesseract_ind_pilot/{args.split}_unit_diffs.jsonl',results)
    summary={}
    for cfg in ['windows_en_US']+configs:
        subset=[r for r in results if r.get('config_id')==cfg]
        measured=[r for r in subset if 'ocr_errors' in r]
        totals={k:sum(r['ocr_errors'][k] for r in measured) for k in ['character_edits','reference_characters','word_edits','reference_words']}
        summary[cfg]={'units':len(subset),'gold_units':len(measured),'classes':dict(Counter(r['comparison_class'] for r in subset)),
                      **totals,'cer':totals['character_edits']/totals['reference_characters'] if totals['reference_characters'] else None,
                      'wer':totals['word_edits']/totals['reference_words'] if totals['reference_words'] else None}
    write_json(f'{args.split}_metrics.json',summary)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
