import unittest
from prototype import *

class TestPrototype(unittest.TestCase):
    def test_prior_and_missing(self):
        self.assertAlmostEqual(posterior([]), PRIOR)
        self.assertAlmostEqual(posterior([dict(source='GNSS',value=None,rel=.9)]), PRIOR)
        self.assertLess(posterior([dict(source='GNSS',value=0,rel=.9)]), PRIOR)
    def test_dependence(self):
        rows=[dict(source='GNSS',value=1,rel=.9)]*2
        self.assertLess(posterior(rows,True),posterior(rows,False))
    def test_reproducibility(self):
        self.assertEqual(list(generate(10,42)),list(generate(10,42)))
    def test_reduction_all_cases(self):
        for s in generate(600):
            s=evaluate(s)
            self.assertLessEqual(abs(s['p'][3]-s['p'][4]),EPS+1e-12)
            self.assertEqual(s['p'][3]>=.5,s['p'][4]>=.5)
            self.assertLessEqual(s['after'],s['before'])
            self.assertTrue(set(s['retained_ids'])<=set(s['context_ids']))
            signs=lambda ids:{r['value'] for r in s['records'] if r['id'] in ids and r['value'] is not None}
            self.assertEqual(signs(s['retained_ids']),signs(s['context_ids']))
    def test_inference_does_not_read_truth(self):
        s=next(generate()); a=evaluate(s)['p'];s['truth']=1-s['truth']
        for r in s['records']: r['linked']=not r['linked']
        self.assertEqual(a,evaluate(s)['p'])
    def test_interval_context(self):
        r=dict(event_time=1.6,time_radius=1.2,distance=1.5,space_radius=1.1,semantic=.8)
        self.assertFalse(point(r));self.assertTrue(context(r))
    def test_metrics(self):
        m=metrics([0,1],[0,1]);self.assertEqual(m['f1'],1);self.assertEqual(m['brier'],0)

if __name__=='__main__':unittest.main()
