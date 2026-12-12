import unittest
from unittest.mock import patch
import numpy as np
import alignment
import stroke_registration_v2 as v2

class CharacterBalance(unittest.TestCase):
    def setUp(self):
        self.base=np.zeros((160,160),bool); self.base[80,50:101]=True
        self.sample=self.base.copy()
        self.guide=[np.array([[50.,80.],[100.,80.]])]
        self.patches=[patch.object(alignment,'strokes',v2),patch.object(alignment,'guides',return_value=self.guide)]
        for p in self.patches: p.start();self.addCleanup(p.stop)
    def fit(self, labels):
        return alignment.fit(labels,[self.base]*len(labels),[self.sample]*len(labels))
    def test_repetition_not_independent(self):
        p=self.fit('天天天天')
        self.assertEqual(p['matched'],1);self.assertEqual(p['guided'],1)
        self.assertEqual(p['families'],{});self.assertFalse(p['accepted'])
    def test_three_distinct_support(self):
        p=self.fit('天天天地玄')
        self.assertEqual(p['families']['horizontal']['count'],3)
        self.assertEqual(p['matched'],3)
    def test_duplicate_invariance(self):
        self.assertEqual(self.fit('天地玄'),self.fit('天天天地玄'))
    def test_all_held_out_observations(self):
        labels='天地玄黃天'; bases=[self.base]*5; samples=[self.sample]*5
        calls=[]
        def fake_fit(chars,b,s):
            calls.append(''.join(chars));return {'accepted':True,'families':{}}
        with patch.object(alignment,'fit',side_effect=fake_fit),patch.object(alignment,'warp',side_effect=lambda a,p,s:a):
            p=alignment.validated(labels,bases,samples,lambda a,b:0.)
        self.assertIn('地玄黃',calls);self.assertEqual(len(calls),5)
        self.assertEqual(p['validation_characters'],4);self.assertFalse(p['enabled'])
    def test_bounded_order_independent_validation(self):
        labels='天地玄黃宇宙洪荒日月盈昃辰宿列張'
        def evaluate(chars):
            calls=[]
            def fake_fit(c,b,s):
                calls.append(set(c));return {'accepted':True,'families':{}}
            with patch.object(alignment,'fit',side_effect=fake_fit),patch.object(alignment,'warp',side_effect=lambda a,p,s:a):
                p=alignment.validated(chars,[self.base]*len(chars),[self.sample]*len(chars),lambda a,b:0.)
            return [set(chars)-x for x in calls[1:]],p
        a,p=evaluate(labels);b,_=evaluate(labels[::-1]);self.assertEqual(a,b);self.assertEqual(p['validation_characters'],10)

if __name__=='__main__':unittest.main()
