import unittest
from stress import run

class Layouts(unittest.TestCase):
    def test_registers(self):
        for case, expected, report in run():
            with self.subTest(case=case):
                self.assertEqual(report['status'], expected)
                if case == 'swap':
                    self.assertEqual([x['issue'] for x in report['findings']], ['amount_mismatch']*2)
                if case == 'raster_extra':
                    self.assertIn('image_content',[x['issue'] for x in report['findings']])
