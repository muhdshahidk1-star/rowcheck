import tempfile
import unittest
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from audit import audit

class Register(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.csv = Path(tmp.name)/'reference.csv'
        self.pdf = Path(tmp.name)/'register.pdf'
        self.csv.write_text('id,amount\nINV-0001,10.00\nINV-0002,20.00\n')
    def flags(self, *pages):
        c = Canvas(str(self.pdf))
        for text in pages:
            if text:
                c.drawString(50,750,text)
            c.showPage()
        c.save()
        return [x['issue'] for x in audit(self.csv,self.pdf)['findings']]
    def test_clean(self):
        self.assertEqual(self.flags('INV-0001 10.00','INV-0002 20.00'),[])
    def test_equal_total(self):
        self.assertEqual(self.flags('INV-0001 20.00','INV-0002 10.00'),['amount_mismatch']*2)
    def test_duplicate(self):
        self.assertEqual(self.flags(*['INV-0001 10.00']*2),['missing','duplicate'])
    def test_unknown(self):
        self.assertIn('unknown_id',self.flags('INV-0099 20.00'))
    def test_blank(self):
        self.assertIn('no_text',self.flags(''))
    def test_bad_line(self):
        self.assertIn('unparsed',self.flags('INV-0001 1O.00'))
    def test_bad_csv(self):
        self.csv.write_text('id,amount\nINV-0001,10.00\nINV-0001,20.00\n')
        with self.assertRaises(ValueError):
            self.flags('INV-0001 10.00')
