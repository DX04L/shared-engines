import unittest
from unittest.mock import patch
import numpy as np
from geometry_profile import descriptor,profile,compare
from stroke_geometry import describe_path


def row(d='horizontal', bend=8):
    x=np.linspace(0,40,81);y=bend*np.sin(np.pi*x/40)
    return dict(direction=d,**describe_path(np.c_[x,y],np.linspace(2,5,len(x))))


def page(i):
    a=np.zeros((32,32),bool);a[i,1:8]=True;return a


class ProfileTests(unittest.TestCase):
    def test_reverse_invariant(self):
        a=row();b=dict(a,bend=(-np.array(a['bend'])[::-1]).tolist(),turn=(-np.array(a['turn'])[::-1]).tolist(),relative_width=a['relative_width'][::-1])
        np.testing.assert_allclose(descriptor(a),descriptor(b))
        self.assertGreater(descriptor(a)[6],0)

    def test_distinguishes_curvature(self):
        self.assertGreater(descriptor(row(bend=8))[0],descriptor(row(bend=0))[0])

    def test_exact_duplicate_cannot_supply_second_page(self):
        with patch('geometry_profile.extract_geometry',return_value={'paths':[row()]*8}):
            self.assertEqual(profile([page(1),page(1)])['families'],{})

    def test_equal_page_weight(self):
        a,b=row(bend=0),row(bend=8)
        with patch('geometry_profile.extract_geometry',side_effect=[{'paths':[a]*100},{'paths':[b]*5}]):
            p=profile([page(1),page(2)])['families']['horizontal']
        self.assertEqual(p['support'],105);self.assertEqual(p['pages'],2)
        np.testing.assert_allclose(p['median'],(descriptor(a)+descriptor(b))/2)

    def test_comparison_abstains_for_missing_common_family(self):
        a={'families':{'horizontal':{'median':descriptor(row()).tolist()}}}
        self.assertIsNone(compare(a,{'one':a,'two':a})['candidate'])

    def test_tie_and_distinct_match(self):
        def p(b):return {'families':{d:{'median':descriptor(row(d,b)).tolist()} for d in ('horizontal','vertical')}}
        a,b=p(0),p(15)
        self.assertEqual(compare(a,{'a':a,'b':a})['status'],'ambiguous')
        self.assertEqual(compare(a,{'a':a,'b':b})['candidate'],'a')

    def test_bad_values(self):
        a=row();a['bend'][0]=float('nan')
        with self.assertRaises(ValueError):descriptor(a)
        with self.assertRaises(ValueError):profile([np.zeros((4,4))])

if __name__=='__main__':unittest.main()
