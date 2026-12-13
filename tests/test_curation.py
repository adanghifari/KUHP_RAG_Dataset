import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from build_explanations import heading
from curation_common import label_number, read_jsonl
from validate_curated import validate

class CurationTests(unittest.TestCase):
    def test_structural_ocr_labels(self):
        self.assertEqual(heading("Pasa7624","UU-1-2023",None),("article","624"))
        self.assertEqual(heading("Pasp.l2O7","UU-1-2023",None),("article","207"))
        self.assertEqual(heading("Ang)<a 26","UU-1-2026","VII"),("item",26))
        self.assertEqual(heading("Ar:gka42","UU-1-2026","VII"),("item",42))
        self.assertEqual(heading("Pasal 599A","UU-1-2026","VII"),("article","599A"))
        self.assertEqual(label_number("l2l"),2)
        self.assertEqual(label_number("(21"),2)
        self.assertEqual(label_number("(21)"),21)
        self.assertIsNone(heading("Pasal 2 ayat (1).","UU-1-2026","VII"))
    def test_reviewed_heading_boundary(self):
        rows=read_jsonl("audit/reviews.jsonl")
        self.assertEqual(len([r for r in rows if r.get("disposition")=="actual_heading_reassigned"]),69)
        self.assertEqual(len([r for r in rows if r.get("disposition")=="inline_reference_confirmed"]),3)
    def test_599a_uses_amendment_context(self):
        rows=read_jsonl("data/curated/explanations.jsonl")
        item=next(r for r in rows if r["context"].get("article")=="599A")
        self.assertEqual(item["parent_id"],"UU-1-2026:pasal-vii:item-47")
        self.assertIsNone(item["candidate_target_id"])
        self.assertEqual(item["review_status"],"needs_review")
    def test_validate(self):
        self.assertEqual(validate()["crosscheck_records"],760)

if __name__=="__main__":
    unittest.main()
