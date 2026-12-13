"""Freeze the pilot baseline/selection and check local Tesseract ind prerequisites.

This preparation command does not run OCR or promote source verification.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess

from curation_common import ROOT, check_source, read_jsonl, write_jsonl

OUT = ROOT / 'audit/tesseract_ind_pilot'
SEED = 20261213
INPUTS = [
    'source_manifest.json', 'data/pages/UU-1-2023.jsonl', 'data/pages/UU-1-2026.jsonl',
    'data/candidates/kuhp_2023_articles.jsonl',
    'data/curated/normative_units.jsonl', 'data/curated/amendments_2026.jsonl',
    'data/curated/explanations.jsonl', 'audit/visual_findings.jsonl',
    'audit/amendment_text_visual_findings_2026.jsonl',
    'audit/secondary_ocr_pages.jsonl', 'audit/secondary_ocr_amendment_pages_2026.jsonl',
    'audit/quarantine.jsonl', 'audit/curation_validation.json',
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(args, timeout=30):
    try:
        result = subprocess.run(args, capture_output=True, text=True,
                                encoding='utf-8', errors='replace', timeout=timeout)
        return {'exit_code': result.returncode, 'stdout': result.stdout.strip(),
                'stderr': result.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {'exit_code': None, 'stdout': '', 'stderr': str(error)}


def write_json(name, value):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


def freeze(name, value):
    path = OUT / name
    if path.exists():
        old = json.loads(path.read_text(encoding='utf-8'))
        if old != value:
            raise ValueError(f'Frozen {name} differs; use a new run directory rather than overwrite')
    else:
        write_json(name, value)


def sample_units():
    rng = random.Random(SEED)
    articles = {u['article']: u for u in read_jsonl('data/curated/normative_units.jsonl')
                if u['unit_type'] == 'pasal'}
    raw_articles = {u['article']: u for u in read_jsonl('data/candidates/kuhp_2023_articles.jsonl')}
    visual = {x['article']: x for x in read_jsonl('audit/visual_findings.jsonl')
              if x['review_type'] == 'article'}
    eligible = sorted(visual)
    rng.shuffle(eligible)
    # Known failures belong in calibration; long units exercise page boundaries.
    calibration = [487, 494, 495, 622, 85]
    calibration += [n for n in eligible if n not in calibration][:11]
    holdout = [473] + [n for n in eligible if n not in calibration and n != 473][:15]
    records = []

    def record(uid, kind, split, law, pages, text, raw_text, status, proof=None, **extra):
        flags = {
            'cross_page': len(pages) > 1,
            'has_number': bool(re.search(r'\d', text)),
            'has_negation': bool(re.search(r'\b(tidak|bukan|kecuali|tanpa)\b', text, re.I)),
            'has_currency_or_fine': bool(re.search(r'Rp|kategori', text)),
            'has_reference': bool(re.search(r'\b(Pasal|ayat|huruf)\b', text)),
            'characters': len(text),
        }
        records.append({'unit_id': uid, 'unit_kind': kind, 'split': split, 'law_id': law,
                        'pdf_pages': pages, 'source_sha256': check_sources[law]['sha256'],
                        'candidate_text': text, 'original_candidate_text': raw_text,
                        'baseline_review_status': status,
                        'gold_text': proof['text'] if proof else None,
                        'gold_status': 'existing_visual_evidence' if proof else 'pending_visual_transcription',
                        'gold_evidence': proof, 'strata': flags, **extra})

    check_sources = check_source()
    for split, numbers in [('calibration', calibration), ('holdout', holdout)]:
        for number in numbers:
            u = articles[number]
            record(u['unit_id'], 'article', split, u['law_id'], u['pdf_pages'],
                   u['text'], raw_articles[number]['text'], u['review_status'], visual.get(number),
                   source_spans=u['source_spans'], raw_source_spans=u.get('raw_source_spans', []))

    amendments = read_jsonl('data/curated/amendments_2026.jsonl')
    normative = [u for u in amendments if u['operation_verified'] != 'penjelasan_diubah']
    exp_changes = [u for u in amendments if u['operation_verified'] == 'penjelasan_diubah']
    by_op = lambda op: next(u for u in normative if u['operation_verified'] == op)
    first = [next(u for u in normative if u['item_number'] == 1),
             by_op('pasal_dihapus'), by_op('pasal_disisipkan')]
    remaining = [u for u in normative if u not in first]
    rng.shuffle(remaining)
    second = remaining[:3]
    rng.shuffle(exp_changes)
    for split, items in [('calibration', first + exp_changes[:1]),
                         ('holdout', second + exp_changes[1:2])]:
        for u in items:
            proof = None
            if u['text_2026_review_status'] == 'verified_source':
                proof = {'text': u['text_2026_verified'], 'source_sha256': u['source_2026_sha256'],
                         'pdf_pages': u['source_2026_pdf_pages_visual'],
                         'ledger': 'audit/amendment_text_visual_findings_2026.jsonl',
                         'reason': u.get('text_2026_visual_reason')}
            record(u['item_id'], 'amendment_item', split, 'UU-1-2026',
                   u['source_2026_pdf_pages_visual'], u['text_2026_candidate'],
                   u['text_2026_candidate'], u['text_2026_review_status'], proof,
                   operation=u['operation_verified'], target_article=u['target_article'])

    explanations = read_jsonl('data/curated/explanations.jsonl')
    # Exclude general explanations (large multi-page essays) and repeated contexts
    # of the same amendment item; source content must be a distinct observation.
    occupied_items = {r['unit_id'].rsplit('-', 1)[-1] for r in records if r['unit_kind'] == 'amendment_item'}
    for law in ['UU-1-2023', 'UU-1-2026']:
        candidates = [u for u in explanations if u['law_id'] == law and
                      u['scope'] == 'kuhp' and u['explanation_type'] != 'umum' and
                      str(u['context'].get('item')) not in occupied_items]
        short = [u for u in candidates if len(u['text']) < 200]
        long = [u for u in candidates if len(u['text']) >= 200]
        rng.shuffle(short)
        rng.shuffle(long)
        chosen = []
        for pool in [long, short, long, short]:
            selected = next(u for u in pool if u not in chosen)
            chosen.append(selected)
        for i, u in enumerate(chosen):
            record(u['unit_id'], 'explanation', 'calibration' if i < 2 else 'holdout',
                   law, u['pdf_pages'], u['text'], u['text'], u['review_status'],
                   source_spans=u['source_spans'], heading_refs=u['heading_refs'])
    if len(records) != 48 or len({r['unit_id'] for r in records}) != 48:
        raise ValueError('Pilot selection must contain 48 unique units')
    return {'seed': SEED, 'sampling': 'purposive coverage plus seeded random selection; not population representative',
            'calibration_count': 24, 'holdout_count': 24, 'units': records,
            'ground_truth_note': 'Only existing visual evidence is copied. Missing gold requires full visual transcription before CER/WER evaluation.',
            'selection_script_sha256': digest(Path(__file__)),
            'agreement_sampling_rule': {'seed': SEED, 'minimum_agreement': 30,
                                        'extension_batch': 24, 'maximum_unique_units': 120}}


def preflight(executable=None, tessdata=None):
    found = executable or shutil.which('tesseract')
    version = command([found, '--version']) if found else None
    args = [found, '--list-langs'] if found else []
    if tessdata:
        args.extend(['--tessdata-dir', str(Path(tessdata).resolve())])
    langs = command(args) if found else None
    ind = bool(langs and langs['exit_code'] == 0 and 'ind' in langs['stdout'].splitlines())
    model = Path(tessdata) / 'ind.traineddata' if tessdata else None
    missing = []
    if not version or version['exit_code'] != 0:
        missing.append('tesseract_executable')
    if not ind:
        missing.append('tesseract_ind_language')
    if not model or not model.is_file():
        missing.append('explicit_ind_model_path_for_hash')
    return {'status': 'blocked' if missing else 'dependencies_available_smoke_test_pending',
            'checked_at': datetime.now(timezone.utc).isoformat(),
            'tesseract_executable': found, 'version_result': version, 'language_result': langs,
            'model_path': str(model.resolve()) if model and model.exists() else None,
            'model_sha256': digest(model) if model and model.is_file() else None,
            'missing': missing, 'ocr_executed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true', help='Freeze baseline and 48-unit sample')
    parser.add_argument('--tesseract', help='Existing tesseract.exe path')
    parser.add_argument('--tessdata', help='Directory containing ind.traineddata')
    args = parser.parse_args()
    if args.prepare:
        sources = check_source()
        versions = {name: command([name, '-v']) for name in ['pdftoppm', 'pdfinfo']}
        counts = {}
        for law, src in sources.items():
            result = command(['pdfinfo', str(ROOT / src['local_path'])])
            match = re.search(r'^Pages:\s+(\d+)', result['stdout'], re.M)
            if not match or int(match[1]) != src['pdf_pages']:
                raise ValueError(f'PDF page count differs or pdfinfo failed: {law}')
            counts[law] = int(match[1])
        baseline = {'commit': command(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'])['stdout'],
                    'branch': command(['git', '-C', str(ROOT), 'branch', '--show-current'])['stdout'],
                    'source_manifest': sources, 'pdf_counts_verified': counts,
                    'input_sha256': {p: digest(ROOT / p) for p in INPUTS},
                    'curation_validation': json.loads((ROOT / 'audit/curation_validation.json').read_text()),
                    'tools': versions, 'windows_render_dpi': 120}
        freeze('baseline.json', baseline)
        freeze('selection.json', sample_units())
        pending = [{'unit_id': r['unit_id'], 'gold_status': r['gold_status'],
                    'pdf_pages': r['pdf_pages'], 'law_id': r['law_id']}
                   for r in sample_units()['units'] if r['gold_text'] is None]
        write_json('pending_visual_transcriptions.json', pending)
    result = preflight(args.tesseract, args.tessdata)
    write_json('preflight.json', result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result['status'] == 'blocked':
        raise SystemExit(2)


if __name__ == '__main__':
    main()
