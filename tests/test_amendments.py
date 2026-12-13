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
        self.assertEqual([x["item_number"] for x in rows], list(range(1, 56)))
        self.assertEqual(len({x["mapping_id"] for x in rows}), 55)
        self.assertTrue(all(x["review_status"] == "needs_review" for x in rows))
        for row in rows:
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


if __name__ == "__main__":
    unittest.main()
