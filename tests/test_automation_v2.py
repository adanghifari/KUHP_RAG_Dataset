import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from automation_v2 import ROOT, OUT, root_number, trim_header_prefix_spans, pattern_tags


class AutomationV2Tests(unittest.TestCase):
    def fixture(self,lines,last=2):
        unit={'unit_id':'UU-1-2023:pasal-9','law_id':'UU-1-2023','pdf_pages':[1,2],
              'source_spans':[{'pdf_page':1,'line_start':1,'line_end':2},
                              {'pdf_page':2,'line_start':1,'line_end':last}]}
        pages={('UU-1-2023',2):{'raw_text':'\n'.join(lines)},
               ('UU-1-2023',1):{'raw_text':'Pasal 9\nIsi sah.'}}
        return unit,pages

    def test_header_only_prefix_is_removed_without_mutating_original(self):
        unit,pages=self.fixture(['PRESIDEN','- 2-','','Pasal 10','Isi berikutnya'],3)
        fixed,evidence=trim_header_prefix_spans(unit,pages)
        self.assertEqual(fixed['pdf_pages'],[1])
        self.assertEqual(len(unit['source_spans']),2)
        self.assertEqual(evidence[0]['excluded_raw_lines'],['PRESIDEN','- 2-',''])

    def test_actual_continuation_before_heading_cannot_be_dropped(self):
        unit,pages=self.fixture(['PRESIDEN','- 2-','Lanjutan ayat yang sah.','Pasal 10'],3)
        fixed,evidence=trim_header_prefix_spans(unit,pages)
        self.assertEqual(fixed,unit)
        self.assertFalse(evidence)

    def test_missing_page_marker_and_nonconsecutive_heading_abstain(self):
        for lines in [['PRESIDEN','','Pasal 10'],['PRESIDEN','- 2-','Pasal 12']]:
            unit,pages=self.fixture(lines)
            self.assertEqual(trim_header_prefix_spans(unit,pages),(unit,[]))

    def test_structural_detection_does_not_rewrite_legal_text(self):
        self.assertEqual(root_number('Pasal 1O'),10)
        self.assertIsNone(root_number('Pasal 10...'))
        original={'before':'dan/ atau','after':'dan/atau'}
        self.assertIn('intra_token_spacing_candidate',pattern_tags(original))
        self.assertEqual(original['before'],'dan/ atau')

    def test_frozen_inventory_keeps_all_ambiguous_units(self):
        scope=json.loads((OUT/'scope_manifest.json').read_text(encoding='utf8'))
        self.assertEqual(scope['counts'],{'article':624,'amendment_item':55,'explanation':1079})
        self.assertEqual(len(scope['targets']),1758)
        self.assertEqual(len(scope['exclusions']),24)
        self.assertTrue(all(u['source_sha256'] and u['official_url'] for u in scope['targets']))
        diagnoses=[json.loads(s) for s in (OUT/'conflict_diagnoses.jsonl').read_text(encoding='utf8').splitlines()]
        self.assertEqual(len(diagnoses),40)
        self.assertTrue(all(not r['manual_residual_assigned'] for r in diagnoses))


if __name__=='__main__':
    unittest.main()
