import unittest, json, io
from unittest.mock import patch
from backend import engine, generation, feedback
from pypdf import PdfWriter
class EngineTests(unittest.TestCase):
    def test_quiz(self):
        item={'prompt':'Question?','options':['A','B','C','D'],'topic':'Topic','correct_index':1,'explanation':'B is correct.'}
        keys = {}
        with patch.object(generation,'_request',return_value=json.dumps([item])), patch.object(generation,'_store',return_value=keys), patch.object(feedback,'_store',return_value=keys):
            quiz=engine.generate_quiz('text','Beginner',1)
            self.assertNotIn('correct_index',quiz[0])
            result=engine.evaluate_quiz(quiz,{quiz[0]['id']:quiz[0]['options'].index('B')},'Beginner')
            self.assertEqual(result['score'],100)
            self.assertEqual(result['next_level'],'Intermediate')
    def test_empty_pdf(self):
        with self.assertRaises(ValueError): engine.extract_text(b'')
        writer=PdfWriter(); writer.add_blank_page(width=100,height=100); buf=io.BytesIO(); writer.write(buf)
        with self.assertRaises(ValueError): engine.extract_text(buf.getvalue())
    def test_summary(self):
        with patch.object(generation,'_request',return_value='Summary'): self.assertEqual(engine.generate_summary('text','Advanced'),'Summary')
