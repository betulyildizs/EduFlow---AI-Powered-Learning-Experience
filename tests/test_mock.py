import unittest
from shared import mock_data as services
from shared.mock_data import next_level
class MockTests(unittest.TestCase):
    def test_flow(self):
        text=services.extract_text(b'demo')
        self.assertIn('DEMO',services.generate_summary(text,'Beginner'))
        quiz=services.generate_quiz(text,'Beginner')
        self.assertEqual(len(quiz),2)
        self.assertNotIn('correct_index',quiz[0])
        result=services.evaluate_quiz(quiz,{'q1':0,'q2':1},'Beginner')
        self.assertEqual(result['score'],100)
        self.assertEqual(result['next_level'],'Intermediate')
    def test_errors(self):
        with self.assertRaises(ValueError): services.extract_text(b'')
        with self.assertRaises(ValueError): services.generate_quiz('','Beginner')
        with self.assertRaises(ValueError): services.evaluate_quiz(services.generate_quiz('x','Beginner'),{},'Beginner')
    def test_levels(self):
        self.assertEqual(next_level('Beginner',0),'Beginner')
        self.assertEqual(next_level('Advanced',100),'Advanced')
        self.assertEqual(next_level('Intermediate',0),'Beginner')
if __name__=='__main__': unittest.main()
