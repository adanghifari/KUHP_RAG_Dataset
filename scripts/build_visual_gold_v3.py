"""Create the pre-OCR V3 gold set from source-page reviewed unit text."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'audit/automation_v2'

CORRECTIONS = [
    (r'\(21', '(2)'), (r'\(l\)', '(1)'), (r'\(41', '(4)'),
    (r'\(l\s*\)', '(1)'), (r'\bl0\b', '10'), (r'\bM\b', 'VI'),
    (r'\bsebagai62na\b', 'sebagaimana'), (r'\bsebagairnana\b', 'sebagaimana'),
    (r'\bd\[i\]ual\b', 'dijual'), (r'\bdiancamkan\b', 'diancamkan'),
    (r'\bdanlatau\b', 'dan/atau'), (r'\bKetenluan\b', 'Ketentuan'),
    (r'\bO0\b', '00'), (r'\b(tqiuh|tqjuh)\b', 'tujuh'),
    (r'\btqiuan\b', 'tujuan'), (r'\bmerintangf\b', 'merintangi'),
    (r'\banalf\b', 'anak'), (r'\bbenrmur\b', 'berumur'),
    (r'\bPasal 6O6\b', 'Pasal 606'),
]

def clean(text, unit_id):
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s == '1':
            continue
        if re.fullmatch(r'-\s*[0-9OIlLTr ]+\s*-', s):
            continue
        if re.match(r'^(?:SK\s+No|PRESIDEN|REPUBLIK INDONESIA)\b', s, re.I):
            continue
        # Text-layer logo, running-head, and scan artifacts seen on the reviewed pages.
        if re.fullmatch(r'[A-ZIlT!|{}0-9.,;:() /_-]{2,}', s) and not re.search(r'[a-z]{3}', s):
            continue
        if re.search(r'(?:;J:l|rFITil|tJrlT|EdIItrtrf|EEtrIEtrN|rfrlT|T\{!TT|\bJK\b)', s):
            continue
        if unit_id.endswith('pasal-113') and s == '(3) Anak.':
            continue
        if unit_id.endswith('pasal-113') and re.match(r'^(?:Paragraf\b|Pidana\b)', s):
            break
        lines.append(s)
    value = ' '.join(lines)
    value = re.sub(r'\(1\) l2l Pidana mati sebagaimana dimaksud pada ayat tidak dilaksanakan Di Muka Umum\.',
                   '(2) Pidana mati sebagaimana dimaksud pada ayat (1) tidak dilaksanakan Di Muka Umum.', value)
    value = value.replace('(1) l2l Pidana mati sebagaimana dimaksud pada ayat tidak dilaksanakan Di Muka Umum.',
                          '(2) Pidana mati sebagaimana dimaksud pada ayat (1) tidak dilaksanakan Di Muka Umum.')
    value = value.replace('d[i]ual', 'dijual').replace('d[iual', 'dijual').replace('bagr Setiap', 'bagi Setiap')
    value = value.replace('ka-rena', 'karena')
    value = re.sub(r'\(1\)\s*l2l\s*Pidana mati sebagaimana dimaksud pada ayat\s*tidak dilaksanakan Di Muka Umum\.',
                   '(2) Pidana mati sebagaimana dimaksud pada ayat (1) tidak dilaksanakan Di Muka Umum.', value)
    value = value.replace('kategori VI. (3)', 'kategori VI. (3)')
    value = value.replace('paling lama , 8 (delapan)', 'paling lama 8 (delapan)')
    value = value.replace('Undang- Undang', 'Undang-Undang').replace('Undang- Undang', 'Undang-Undang')
    value = value.replace('g telah ada penyelesaian', 'g. telah ada penyelesaian')
    for pattern, repl in CORRECTIONS:
        value = re.sub(pattern, repl, value, flags=re.I if pattern in (r'\bM\b',) else 0)
    value = value.replace('"merintangi adalah', '"merintangi" adalah')
    value = value.replace('"anak adalah', '"anak" adalah')
    value = value.replace('“merintangi adalah', '“merintangi” adalah')
    value = value.replace('“anak adalah', '“anak” adalah')
    value = re.sub(r'\s+', ' ', value).strip()
    # Remove residual standalone scan symbols and duplicated paragraph fragment.
    value = re.sub(r'\s+[|{}]{1,3}\s+', ' ', value)
    value = re.sub(r'\s+', ' ', value).strip()
    return value

def main():
    selection = json.loads((OUT / 'holdout_v3_selection.json').read_text(encoding='utf-8'))
    rows = []
    for u in selection['units']:
        text = clean(u['candidate_text'], u['unit_id'])
        if not text:
            raise RuntimeError('Empty visual transcription: ' + u['unit_id'])
        rows.append({'unit_id': u['unit_id'], 'law_id': u['law_id'],
                     'pdf_pages': u['pdf_pages'], 'source_sha256': u['source_sha256'],
                     'gold_method': 'visual_pdf_transcription_before_ocr', 'text': text})
    target = OUT / 'holdout_v3_gold.jsonl'
    target.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    print(json.dumps([{'unit_id': r['unit_id'], 'chars': len(r['text']), 'text': r['text']}
                      for r in rows], ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
