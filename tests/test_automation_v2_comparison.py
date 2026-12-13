from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from compare_automation_v2 import body_band, independent_ocr_regions, heading_kind
from compare_tesseract_units import extract


def page(lines):
    return {'width':600,'height':900,'words':[
        {'t':text,'x':250,'y':y,'w':100,'h':10} for y,text in lines]}


class AutomationV2ComparisonTests(unittest.TestCase):
    def test_printed_marker_drives_dynamic_band_and_keeps_source_text(self):
        p=page([(30,'PRESIDEN'),(80,'-.3-'),(110,'Pasal 2'),(140,'Isi.'),(800,'SK No123')])
        before=deepcopy(p)
        top,bottom,_=body_band(p)
        self.assertEqual((top,bottom),(91,799))
        self.assertEqual(p,before)

    def test_unrecognized_marker_abstains_instead_of_using_fixed_percentage(self):
        with self.assertRaises(ValueError):
            body_band(page([(100,'body without a page marker')]))

    def test_article_boundaries_exclude_neighbor_and_preserve_negation(self):
        p=page([(30,'-7-'),(60,'Pasal 9'),(90,'tidak dipidana'),(120,'Pasal 10'),(150,'neighbor'),(800,'SK No123')])
        u={'unit_id':'UU-1-2023:pasal-9','unit_kind':'article','law_id':'UU-1-2023','pdf_pages':[1]}
        regions,_=independent_ocr_regions(u,{('UU-1-2023',1):p})
        self.assertEqual(extract(p['words'],regions)[0],'tidak dipidana')

    def test_explanation_parent_context_disambiguates_repeated_leaf(self):
        p=page([(30,'-7-'),(60,'Pasal 90'),(80,'Ayat (1)'),(100,'wrong parent'),
                (130,'Pasal 91'),(150,'Ayat (1)'),(170,'correct body'),(200,'Ayat (2)'),(800,'SK No123')])
        u={'unit_id':'test','unit_kind':'explanation','law_id':'test','pdf_pages':[1],
           'heading_refs':{'article':{'raw':'Pasal 91','pdf_page':1},'paragraph':{'raw':'Ayat (1)','pdf_page':1}}}
        regions,_=independent_ocr_regions(u,{('test',1):p})
        self.assertEqual(extract(p['words'],regions)[0],'correct body')

    def test_label_aliases_are_structural_and_never_change_body_text(self):
        self.assertEqual(heading_kind('Hunrf g'),('letter','g'))
        self.assertEqual(heading_kind('Ayat (s)'),('paragraph',5))
        self.assertEqual(heading_kind('Pasal 599A'),('article','599A'))
        self.assertIsNone(heading_kind('Isi tidak boleh diubah.'))

    def test_unsupported_leaf_cannot_match_every_non_heading_line(self):
        p=page([(30,'-7-'),(80,'unparsed label'),(100,'body'),(800,'SK No123')])
        u={'unit_id':'test','unit_kind':'explanation','law_id':'test','pdf_pages':[1],
           'heading_refs':{'paragraph':{'raw':'unparsed label','pdf_page':1}}}
        with self.assertRaisesRegex(ValueError,'Unsupported'):
            independent_ocr_regions(u,{('test',1):p})


if __name__=='__main__':
    unittest.main()
