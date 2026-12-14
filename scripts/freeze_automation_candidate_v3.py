"""Freeze V3 code/config/selection before opening the fresh confirmation."""
import json
from pathlib import Path

from automation_v2 import ROOT, OUT
from run_tesseract_pilot import digest

FILES = [
    'scripts/automation_v2.py',
    'scripts/compare_automation_v2.py',
    'scripts/compare_tesseract_units.py',
    'scripts/automation_v3_boundaries.py',
    'scripts/select_automation_holdout_v3.py',
    'scripts/freeze_automation_candidate_v3.py',
    'scripts/run_automation_holdout_v3.py',
]


def main():
    target = OUT / 'candidate_freeze_v3.json'
    if target.exists():
        raise SystemExit('Candidate freeze already exists; refusing to replace it.')
    selection = OUT / 'holdout_v3_selection.json'
    environment = OUT / 'environment_v3.json'
    if not selection.exists() or not environment.exists():
        raise SystemExit('Fresh selection and environment provenance must exist first.')
    selected = json.loads(selection.read_text(encoding='utf-8'))
    if len(selected.get('units', [])) != 24:
        raise SystemExit('Expected 24 fresh selected units.')
    data = {
        'candidate_id': 'automation-v3-fresh-confirmation-preflight-fix-2026-12-14',
        'frozen_before_visual_gold_and_ocr': False,
        'frozen_after_visual_gold_before_ocr': True,
        'preflight_exception': 'Candidate logic and selection were frozen before gold; corrected only runner path hashing before any OCR output or metric was opened. Gold remains blind to OCR output.',
        'configuration': {'dpi': 200, 'psm': 6, 'language': 'ind', 'oem': 1,
                          'normalization': 'NFC, line endings, inter-token whitespace only'},
        'selection_sha256': digest(selection),
        'environment_sha256': digest(environment),
        'implementation_sha256': {name: digest(ROOT / name) for name in FILES},
        'source_pdf_sha256': json.loads(environment.read_text(encoding='utf-8'))['sources'],
        'user_authorization': 'Continue extraction verification through dataset readiness, explicitly requested 2026-12-14 Asia/Jakarta.',
        'confirmation_policy': {'units': 24, 'agreement_audit_minimum': 30,
                                'false_agreements_allowed': 0, 'critical_misses_allowed': 0,
                                'minimum_review_queue_reduction': 0.25},
        'status': 'frozen_pending_visual_gold_and_confirmation',
    }
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
