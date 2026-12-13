from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from automation_v3_boundaries import article_label, regression_engine


def page(lines):
    return {'width':600,'height':900,'words':[{'t':t,'x':250,'y':y,'w':100,'h':10} for y,t in lines]}


class V3BoundaryTests(unittest.TestCase):
    def test_existing_grammar_handles_closing_bracket_in_root_label(self):
        self.assertEqual(article_label('Pasa] 416'),416)
        self.assertIsNone(article_label('dalam Pasal 416 dan Pasal 417'))

    def test_one_sided_marker_requires_header_context_before_body(self):
        E=regression_engine()
        p=page([(20,'PRESIDEN'),(40,'REPUBLIK INDONESIA'),(70,'7-'),(100,'Pasal 13'),(130,'body'),(800,'SK No123')])
        top,bottom,e=E.body_band(p)
        self.assertEqual((top,bottom),(81,799))
        self.assertEqual(e[0]['text'],'7-')
        self.assertEqual(p['words'][2]['t'],'7-')
        with self.assertRaises(ValueError):E.body_band(page([(70,'7-'),(100,'Pasal 13')]))

    def test_body_number_cannot_be_misclassified_as_header_marker(self):
        E=regression_engine()
        with self.assertRaises(ValueError):
            E.body_band(page([(20,'PRESIDEN'),(50,'Pasal 13'),(70,'7-'),(100,'body')]))


if __name__=='__main__':unittest.main()
