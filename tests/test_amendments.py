"""Independent integrity checks for the Task 3 candidate artifact."""
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AmendmentArtifactTests(unittest.TestCase):
    def test_coverage_provenance_and_no_promotion(self):
        manifest = json.loads((ROOT / "source_manifest.json").read_text(encoding="utf-8"))
        sources = {x["id"]: x for x in manifest["sources"]}
        rows = [json.loads(line) for line in
                (ROOT / "data/curated/amendments_2026.jsonl").read_text(encoding="utf-8").splitlines()]
        visual = [json.loads(line) for line in
                  (ROOT / "audit/amendment_visual_reviews_2026.jsonl").read_text(encoding="utf-8").splitlines()]
        replacements = [json.loads(line) for line in
                        (ROOT / "data/curated/explanation_changes_2026.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([x["item_number"] for x in rows], list(range(1, 56)))
        self.assertEqual([x["item_number"] for x in visual], list(range(1, 56)))
        self.assertEqual([x["item_number"] for x in replacements], [4, 39, 42, 43])
        self.assertEqual(len({x["mapping_id"] for x in rows}), 55)
        self.assertTrue(all(x["review_status"] == "needs_review" for x in rows))
        self.assertTrue(all(x["mapping_review_status"] == "verified_source" for x in rows))
        for row in rows:
            review = visual[row["item_number"] - 1]
            self.assertEqual(row["mapping_visual_review_id"], review["review_id"])
            self.assertTrue(row["affected_units_verified"])
            self.assertTrue(all(unit["operation"] in {"diubah", "dihapus", "ditambahkan", "disisipkan"}
                                for unit in row["affected_units_verified"]))
            self.assertEqual(row["source_2026_pdf_pages_visual"], review["visual_pdf_pages"])
            self.assertEqual(row["source_2026_sha256"], sources["UU-1-2026"]["sha256"])
            self.assertTrue(all(1 <= p <= sources["UU-1-2026"]["pdf_pages"]
                                for p in row["source_2026_pdf_pages"]))
            if row["item_number"] == 47:
                self.assertEqual(row["target_article"], "599A")
                self.assertIsNone(row["text_2023_candidate"])
            else:
                self.assertEqual(row["source_2023_sha256"], sources["UU-1-2023"]["sha256"])
                self.assertTrue(row["text_2023_candidate"])
                self.assertTrue(all(1 <= p <= sources["UU-1-2023"]["pdf_pages"]
                                    for p in row["source_2023_pdf_pages"]))
        self.assertNotIn("BAB IV", rows[-1]["text_2026_candidate"])
        self.assertTrue(all("SK No" not in row["text_2026_candidate"][:200]
                            for row in rows))
        self.assertNotIn("6.Ketentuan", rows[4]["text_2026_candidate"][-150:])
        self.assertNotIn("1O. Ketentuan", rows[8]["text_2026_candidate"][-150:])
        self.assertNotIn("49.Ketentuan", rows[47]["text_2026_candidate"][-150:])
        self.assertEqual(rows[-1]["source_2026_pdf_pages_visual"], list(range(39, 51)))
        self.assertEqual(rows[46]["affected_units_verified"],
                         [{"unit_type": "pasal", "operation": "disisipkan"}])
        self.assertEqual(rows[52]["affected_units_verified"],
                         [{"unit_type": "pasal", "operation": "dihapus"}])
        for replacement in replacements:
            row = rows[replacement["item_number"] - 1]
            self.assertEqual(row["affected_explanation_review_status"], "verified_source")
            self.assertEqual(row["text_2023_affected_explanation_verified"],
                             replacement["text_2023_verified"])
            self.assertEqual(row["text_2026_affected_explanation_verified"],
                             replacement["text_2026_verified"])


if __name__ == "__main__":
    unittest.main()
