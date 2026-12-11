from pathlib import Path
import unittest
from model import load_bom, scenario
class TestModel(unittest.TestCase):
    def setUp(self):
        self.df,self.excluded=load_bom(Path(__file__).with_name('bom.csv'))
        self.left=self.df[self.df.item.str.startswith('1.3.2.')]
    def test_rollup(self):
        self.assertAlmostEqual(self.df.cost.sum(),9907.52)
        self.assertAlmostEqual(self.left.cost.sum(),2628.69)
        self.assertAlmostEqual(self.df[self.df.item.str.startswith('1.3.3.')].cost.sum(),2627.71)
        self.assertAlmostEqual(self.excluded.extended.sum(),.13)
    def test_scenario(self):
        out,s=scenario(self.left,{'Printed plastic':50},{},100,1000,2,50,0,0)
        self.assertAlmostEqual(s['savings'],212.095)
        self.assertAlmostEqual(s['effective'],2628.69-212.095+100+10)
    def test_override(self):
        out,s=scenario(self.left,{'Printed plastic':50},{'P-100054':0},100,0,0,0,0,0)
        self.assertAlmostEqual(s['savings'],212.095-217.39/2)
if __name__=='__main__': unittest.main()
