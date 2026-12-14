"""Select and freeze a fresh V3 confirmation set before visual gold/OCR."""
from collections import Counter
import json
import random
import re
from pathlib import Path

from automation_v2 import ROOT, OUT, trim_header_prefix_spans
from curation_common import read_jsonl
from compare_automation_v2 import development_units
from run_tesseract_pilot import digest

SEED = 2026121401
OUTFILE = OUT / 'holdout_v3_selection.json'


def rows(path):
    p = ROOT / path
    return read_jsonl(path) if p.exists() else []


def pages_of(row):
    if 'identity' in row:
        return [(row['identity']['law_id'], row['identity']['pdf_page'])]
    law = row.get('law_id')
    if not law and isinstance(row.get('unit_id'), str):
        law = 'UU-1-2023' if row['unit_id'].startswith('UU-1-2023:') else ('UU-1-2026' if row['unit_id'].startswith('UU-1-2026:') else None)
    return [(law, p) for p in row.get('pdf_pages', [])] if law else []


def main():
    if OUTFILE.exists():
        raise SystemExit('Frozen V3 selection already exists; refusing to replace it.')
    page_rows = {(p['law_id'], p['pdf_page']): p
                 for law in ['UU-1-2023', 'UU-1-2026']
                 for p in read_jsonl(f'data/pages/{law}.jsonl')}
    used = set()
    # Exclude every page previously exposed to the OCR/comparison pipeline.
    for path in [
        'audit/tesseract_ind_pilot/pages.jsonl',
        'audit/tesseract_ind_pilot/extension_pages.jsonl',
        'audit/automation_v2/holdout_pages.jsonl',
        'audit/automation_v2/primary_development_pages.jsonl',
        'audit/automation_v2/primary_holdout_pages.jsonl',
    ]:
        for row in rows(path):
            used.update(pages_of(row))
    for unit in development_units():
        used.update(pages_of(unit))
    previous = json.loads((OUT / 'holdout_selection_v2.json').read_text(encoding='utf-8'))
    for unit in previous.get('units', []):
        used.update(pages_of(unit))
    # Exclude pages used as visual gold or to diagnose the exposed regression.
    for path in [
        'audit/visual_findings.jsonl',
        'audit/amendment_text_visual_findings_2026.jsonl',
        'audit/tesseract_ind_pilot/visual_findings.jsonl',
        'audit/tesseract_ind_pilot/adjudications.jsonl',
        'audit/automation_v2/boundary_visual_reviews.jsonl',
        'audit/automation_v2/v3_conflict_visual_reviews.jsonl',
        'audit/automation_v2/holdout_gold.jsonl',
    ]:
        for row in rows(path):
            used.update(pages_of(row))
    # Persist only the exclusions used in this sampling decision.
    units = []
    for u in read_jsonl('data/curated/normative_units.jsonl'):
        if u.get('unit_type') == 'pasal':
            fixed, _ = trim_header_prefix_spans({**u, 'unit_kind': 'article'}, page_rows)
            if all((fixed['law_id'], p) not in used for p in fixed['pdf_pages']):
                units.append({**fixed, 'candidate_text': fixed['text']})
    articles = units
    amendments = []
    for u in read_jsonl('data/curated/amendments_2026.jsonl'):
        amendment = {'unit_id': u['item_id'], 'unit_kind': 'amendment_item',
                     'law_id': 'UU-1-2026', 'pdf_pages': u['source_2026_pdf_pages_visual'],
                     'source_sha256': u['source_2026_sha256'],
                     'candidate_text': u['text_2026_candidate'],
                     'operation': u['operation_verified'], 'target_article': u['target_article']}
        if all((amendment['law_id'], p) not in used for p in amendment['pdf_pages']):
            amendments.append(amendment)
    explanations = []
    for u in read_jsonl('data/curated/explanations.jsonl'):
        if u.get('scope') != 'kuhp' or u.get('explanation_type') == 'umum' or len(u.get('text', '')) < 60:
            continue
        exp = {**u, 'unit_kind': 'explanation', 'candidate_text': u['text']}
        if all((exp['law_id'], p) not in used for p in exp['pdf_pages']):
            explanations.append(exp)

    rng = random.Random(SEED)
    for pool in [articles, amendments, explanations]:
        rng.shuffle(pool)
    selected, selected_pages = [], set()

    def can_take(u):
        return all((u['law_id'], p) not in selected_pages for p in u['pdf_pages'])

    def take(pool, count, predicate, label):
        eligible = [u for u in pool if predicate(u)]
        eligible.sort(key=lambda u: (len(u['candidate_text']) > 1400, len(u['candidate_text'])))
        chosen = []
        for u in eligible:
            if not can_take(u):
                continue
            chosen.append(u)
            selected_pages.update((u['law_id'], p) for p in u['pdf_pages'])
            if len(chosen) == count:
                break
        if len(chosen) != count:
            raise RuntimeError(f'Insufficient page-disjoint candidates for {label}: {len(chosen)}/{count}')
        selected.extend(chosen)

    def has_real_continuation(u):
        if len(u['pdf_pages']) < 2 or not u.get('source_spans'):
            return False
        span = u['source_spans'][-1]
        source = page_rows[u['law_id'], span['pdf_page']]['raw_text'].splitlines()
        marker = next((i for i, line in enumerate(source)
                       if re.fullmatch(r'\s*-\s*[0-9OIlLTr ]+\s*-\s*', line)), None)
        if marker is None:
            return False
        body = []
        for line in source[max(marker + 1, span['line_start'] - 1):span['line_end']]:
            if re.match(r'^\s*(?:BAB|BUKU|Bagian|Paragraf|Pasal)\b', line):
                break
            body.append(line)
        return len(' '.join(body).split()) >= 12

    take(articles, 6, has_real_continuation, 'cross-page articles')
    take(articles, 6, lambda u: len(u['pdf_pages']) == 1, 'single-page articles')
    take(amendments, 6, lambda u: True, 'amendment items')
    for law in ['UU-1-2023', 'UU-1-2026']:
        take(explanations, 3, lambda u, law=law: u['law_id'] == law,
             f'{law} explanations')

    if len(selected) != 24 or len({u['unit_id'] for u in selected}) != 24:
        raise RuntimeError('Fresh confirmation set must contain 24 unique units')
    payload = {
        'seed': SEED,
        'selection_method': 'Seeded, source-page-disjoint stratified selection; no V3 OCR comparison inspected.',
        'composition': dict(Counter(u['unit_kind'] for u in selected)),
        'cross_page_articles': sum(u['unit_kind'] == 'article' and len(u['pdf_pages']) > 1 for u in selected),
        'selected_source_pages': len(selected_pages),
        'excluded_prior_exposure_pages': [list(x) for x in sorted(used)],
        'confirmation_role': 'Fresh V3 confirmation; exact visual gold must be completed before OCR comparison.',
        'approval_context': 'User instructed continuation through dataset readiness on 2026-12-14 Asia/Jakarta.',
        'selection_script_sha256': digest(Path(__file__)),
        'units': selected,
    }
    OUTFILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in payload.items() if k != 'units'}, ensure_ascii=False, indent=2))
    print(json.dumps([{'unit_id': u['unit_id'], 'law_id': u['law_id'], 'pdf_pages': u['pdf_pages'], 'chars': len(u['candidate_text'])} for u in selected], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
