import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import run_tesseract_pilot as pilot


class TesseractPilotPreparationTests(unittest.TestCase):
    def test_selection_has_disjoint_prespecified_groups(self):
        selection = pilot.sample_units()
        self.assertEqual(selection, pilot.sample_units())
        rows = selection['units']
        self.assertEqual(len({r['unit_id'] for r in rows}), 48)
        for split in ['calibration', 'holdout']:
            group = [r for r in rows if r['split'] == split]
            self.assertEqual(len(group), 24)
            self.assertEqual(sum(r['unit_kind'] == 'article' for r in group), 16)
            changes = [r for r in group if r['unit_kind'] == 'amendment_item']
            self.assertEqual(len(changes), 4)
            self.assertEqual(sum(r['operation'] == 'penjelasan_diubah' for r in changes), 1)
            for law in ['UU-1-2023', 'UU-1-2026']:
                self.assertEqual(sum(r['unit_kind'] == 'explanation' and r['law_id'] == law
                                     for r in group), 2)
        for number in [487, 494, 495]:
            row = next(r for r in rows if r['unit_id'] == f'UU-1-2023:pasal-{number}')
            self.assertEqual(row['split'], 'calibration')
            self.assertEqual(row['gold_status'], 'existing_visual_evidence')
        for row in rows:
            if row['gold_text'] is not None:
                self.assertEqual(row['gold_evidence']['source_sha256'], row['source_sha256'])
                self.assertEqual(row['baseline_review_status'], 'verified_source')
            else:
                self.assertEqual(row['gold_status'], 'pending_visual_transcription')

    def test_missing_tool_cannot_be_reported_as_ocr_success(self):
        with patch.object(pilot.shutil, 'which', return_value=None):
            result = pilot.preflight()
        self.assertEqual(result['status'], 'blocked')
        self.assertIn('tesseract_executable', result['missing'])
        self.assertFalse(result['ocr_executed'])

    def test_existing_executable_without_ind_is_blocked(self):
        outcomes = [{'exit_code': 0, 'stdout': 'tesseract 5.x', 'stderr': ''},
                    {'exit_code': 0, 'stdout': 'List of available languages (1):\neng', 'stderr': ''}]
        with patch.object(pilot, 'command', side_effect=outcomes):
            result = pilot.preflight('existing.exe')
        self.assertEqual(result['status'], 'blocked')
        self.assertIn('tesseract_ind_language', result['missing'])
        self.assertFalse(result['ocr_executed'])

    def test_frozen_baseline_rejects_overwrite(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(pilot, 'OUT', Path(directory)):
            pilot.freeze('baseline.json', {'hash': 'first'})
            pilot.freeze('baseline.json', {'hash': 'first'})
            with self.assertRaises(ValueError):
                pilot.freeze('baseline.json', {'hash': 'changed'})
            self.assertEqual(json.loads((Path(directory) / 'baseline.json').read_text()),
                             {'hash': 'first'})


if __name__ == '__main__':
    unittest.main()
