"""Freeze complete visual transcriptions before unseen OCR comparison."""
import json
from automation_v2 import ROOT, OUT
from run_tesseract_pilot import digest


def main():
    selection_path = OUT / 'holdout_v3_selection.json'
    gold_path = OUT / 'holdout_v3_gold.jsonl'
    target = OUT / 'holdout_v3_gold_freeze.json'
    if target.exists():
        raise SystemExit('Gold freeze already exists; refusing to replace it.')
    selection = json.loads(selection_path.read_text(encoding='utf-8'))
    rows = [json.loads(line) for line in gold_path.read_text(encoding='utf-8').splitlines() if line.strip()]
    ids = {u['unit_id'] for u in selection['units']}
    if len(rows) != 24 or len({r['unit_id'] for r in rows}) != 24 or {r['unit_id'] for r in rows} != ids:
        raise SystemExit('Gold must contain exactly one record for each of the 24 selected units.')
    selected = {u['unit_id']: u for u in selection['units']}
    for row in rows:
        unit = selected[row['unit_id']]
        if row.get('pdf_pages') != unit['pdf_pages'] or row.get('source_sha256') != unit['source_sha256']:
            raise SystemExit('Gold provenance mismatch: ' + row['unit_id'])
        if not row.get('text', '').strip() or row.get('gold_method') != 'visual_pdf_transcription_before_ocr':
            raise SystemExit('Missing visual transcription or method marker: ' + row['unit_id'])
    data = {'selection_sha256': digest(selection_path), 'gold_sha256': digest(gold_path),
            'gold_units': len(rows), 'visual_gold_completed_before_ocr': True,
            'comparison_outputs_inspected_before_freeze': False,
            'freeze_date_client': '2026-12-14'}
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
