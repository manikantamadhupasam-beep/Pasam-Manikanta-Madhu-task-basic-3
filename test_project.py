import unittest
import json
import tempfile
from pathlib import Path
from checker import normalize,compare
from cli import save_report
from app import render

class CheckerTests(unittest.TestCase):
    def setUp(self): self.q='Solar panels convert sunlight into electricity using photovoltaic cells. Battery storage provides energy after sunset.'
    def test_normalization(self): self.assertEqual(normalize(' HELLO,   World! '),'hello world')
    def test_identical(self):
        r=compare(self.q,{'copy':self.q})[0]; self.assertEqual(r['score'],100); self.assertTrue(r['flag'])
    def test_partial(self):
        r=compare(self.q,{'copy':'Other introductory material describes renewable installations. '+self.q+' More information follows.'})[0]; self.assertTrue(r['flag']); self.assertTrue(r['passages'])
    def test_unrelated(self): self.assertFalse(compare(self.q,{'other':'A library lends books and magazines to local readers.'})[0]['flag'])
    def test_empty(self):
        for q in ['', '!!!','one two']:
            with self.assertRaises(ValueError): compare(q,{'copy':self.q})
    def test_invalid_sources(self):
        for s in [{},{'bad':''},{'':self.q}]:
            with self.assertRaises(ValueError): compare(self.q,s)
    def test_threshold(self):
        for t in [0,101,float('nan')]:
            with self.assertRaises(ValueError): compare(self.q,{'copy':self.q},t)
    def test_short_valid(self): self.assertEqual(compare('a b c',{'copy':'a b c'})[0]['score'],100)
    def test_report(self):
        with tempfile.TemporaryDirectory() as d:
            save_report(compare(self.q,{'copy':self.q}),d); self.assertTrue((Path(d)/'report.csv').exists()); self.assertEqual(json.loads((Path(d)/'report.json').read_text())[0]['score'],100)
    def test_html_escape(self): self.assertNotIn('<script>alert(1)</script>',render('<script>alert(1)</script>'))
    def test_oversize(self):
        with self.assertRaises(ValueError): compare('word '*3000,{'copy':self.q})
if __name__=='__main__': unittest.main()
