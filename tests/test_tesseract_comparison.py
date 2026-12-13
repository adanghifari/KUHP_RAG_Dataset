import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from compare_tesseract_units import diff, edit_distance, normalize, extract, error_coverage
from execute_tesseract_pilot import parse_tsv, refresh_words
import execute_tesseract_pilot as runner
from run_tesseract_pilot import digest
from validate_tesseract_pilot import validate_row


class TesseractComparisonTests(unittest.TestCase):
    def test_critical_differences_cannot_be_normalized_away(self):
        for a,b in [('Rp1.000,00','Rp1.O00,00'),('(2)','(21'),('tidak dipidana','dipidana'),
                    ('dan/atau','dan atau'),('Pasal 81','Pasal 8l'),('kategori II','kategori III')]:
            self.assertEqual(diff(a,b)['comparison_class'],'critical_text')
            self.assertNotEqual(normalize(a),normalize(b))
        self.assertEqual(normalize('perundang-\nundangan'),'perundang-undangan')
        self.assertEqual(diff('Cukup  jelas.\n','Cukup jelas.')['comparison_class'],'format_only')
        self.assertEqual(normalize('di bawah'),'di bawah')

    def test_exact_distance_matches_small_reference_implementation(self):
        def reference(a,b):
            prev=list(range(len(b)+1))
            for i,x in enumerate(a,1):
                cur=[i]
                for j,y in enumerate(b,1):
                    cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
                prev=cur
            return prev[-1]
        rng=random.Random(42)
        for _ in range(100):
            a=''.join(rng.choices('abc12',k=rng.randrange(20)))
            b=''.join(rng.choices('abc12',k=rng.randrange(20)))
            self.assertEqual(edit_distance(a,b),reference(a,b))
            self.assertEqual(edit_distance(list(a),list(b)),reference(a,b))

    def test_geometry_scaling_does_not_include_neighbor_unit(self):
        region={'x0':0,'x1':100,'y0':10,'y1':30}
        words=[{'t':'inside','x':10,'y':40,'w':20,'h':10},
               {'t':'neighbor','x':10,'y':160,'w':20,'h':10}]
        text,_=extract(words,[region],144)
        self.assertEqual(text,'inside')

    def test_literal_quotes_do_not_swallow_following_tsv_rows(self):
        content='level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n'
        for i,text in enumerate(['Pasal','478','"','Jika','tidak']):
            content+=f'5\t1\t1\t1\t1\t{i}\t10\t20\t10\t10\t90\t{text}\n'
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'ocr.tsv';path.write_text(content,encoding='utf8')
            words=parse_tsv(path)
            self.assertEqual([w['t'] for w in words],['Pasal','478','"','Jika','tidak'])
            old={'process_status':'success','cache_file_sha256':{'ocr.tsv':digest(path)}}
            self.assertEqual(refresh_words(old,Path(folder))['tsv_parser_version'],2)
            path.write_text(content+'corruption',encoding='utf8')
            with self.assertRaises(ValueError):refresh_words(old,Path(folder))

    def test_agreement_can_still_be_wrong_against_visual_reference(self):
        result=error_coverage('Pasal 8l','Pasal 8l','Pasal 81')
        self.assertEqual(result['detected_error_spans'],0)
        self.assertEqual(len(result['missed_error_spans']),1)
        self.assertEqual(result['missed_error_spans'][0]['risk'],'critical_text')

    def test_validator_rejects_false_agreement_and_automatic_promotion(self):
        unit={'unit_id':'test:1','law_id':'test','pdf_pages':[1]}
        sources={'test':{'sha256':'source','pdf_pages':2}}
        row={**unit,'source_sha256':'source','review_status':'needs_review',
             'raw_primary':'tidak dipidana','raw_secondary':'dipidana','regions':[{'pdf_page':1}],
             **diff('tidak dipidana','dipidana')}
        validate_row(row,unit,sources)
        with self.assertRaisesRegex(ValueError,'Stale comparison'):
            validate_row({**row,'comparison_class':'machine_agreement'},unit,sources)
        with self.assertRaisesRegex(ValueError,'automatically promoted'):
            validate_row({**row,'review_status':'verified_source'},unit,sources)

    def test_validator_keeps_boundary_failures_quarantined_and_checks_provenance(self):
        unit={'unit_id':'test:1','law_id':'test','pdf_pages':[1]}
        sources={'test':{'sha256':'source','pdf_pages':2}}
        row={**unit,'source_sha256':'source','review_status':'quarantined',
             'comparison_class':'missing_or_boundary','reason':'unresolved boundary'}
        validate_row(row,unit,sources)
        with self.assertRaisesRegex(ValueError,'not quarantined'):
            validate_row({**row,'review_status':'needs_review'},unit,sources)
        with self.assertRaisesRegex(ValueError,'hash mismatch'):
            validate_row({**row,'source_sha256':'different'},unit,sources)

    def test_render_failure_is_checkpointed_and_can_be_retried(self):
        settings={'sources':{'test':{'local_path':'missing.pdf','sha256':'pdf'}},
                  'model_sha256':'model','binary_sha256':'binary','renderer_sha256':'renderer',
                  'pdftoppm':'nonexistent-pilot-renderer.exe','tesseract':'unused','tessdata':'unused'}
        previous=runner.CACHE
        with tempfile.TemporaryDirectory() as folder:
            try:
                runner.CACHE=Path(folder)
                for _ in range(2):
                    result=runner.task('test',1,200,6,settings)
                    self.assertEqual(result['process_status'],'failed')
                    self.assertTrue(result['error'])
                self.assertEqual(len(list(Path(folder).glob('ocr/*/result.json'))),1)
            finally:
                runner.CACHE=previous


if __name__=='__main__':
    unittest.main()
