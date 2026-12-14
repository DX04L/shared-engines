import unittest
import cv2
import numpy as np
from connected_geometry import _graph,_chains,extract_connected


def cross():
    a=np.zeros((160,160),np.uint8)
    cv2.line(a,(20,80),(140,80),1,7)
    cv2.line(a,(80,20),(80,140),1,7)
    return a


class ConnectedTests(unittest.TestCase):
    def test_cross_body_not_terminal(self):
        a=cross();before=a.copy();r=extract_connected(a)
        self.assertEqual(r['accepted'],1)
        self.assertEqual(set(r['rows'][0]['directions']),{'horizontal','vertical'})
        self.assertFalse(r['terminal_evidence']);self.assertFalse(r['absolute_width_transferable'])
        self.assertIsNone(r['scale_px_per_em']);np.testing.assert_array_equal(a,before)
        for v in r['rows'][0]['directions'].values():self.assertLess(v['median'][0],.01)

    def test_graph_edges_unique(self):
        a=np.zeros((20,20),bool);a[10,3:17]=True;a[3:17,10]=True
        g=_graph(a);chains=list(_chains(g));self.assertEqual(len(chains),4)
        edges=[tuple(sorted((tuple(p),tuple(q)))) for c in chains for p,q in zip(c,c[1:])]
        self.assertEqual(len(edges),len(set(edges)))
        self.assertEqual(len(edges),sum(map(len,g.values()))//2)

    def test_cycle_and_isolated_line_excluded(self):
        a=np.zeros((100,100),np.uint8);cv2.circle(a,(30,30),15,1,3)
        cv2.line(a,(10,80),(60,80),1,3)
        self.assertEqual(extract_connected(a)['accepted'],0)

    def test_unresolved_short_branches(self):
        a=np.zeros((60,60),np.uint8);cv2.line(a,(25,30),(35,30),1,1);cv2.line(a,(30,25),(30,35),1,1)
        self.assertEqual(extract_connected(a)['accepted'],0)

    def test_edge_component_rejected(self):
        a=cross();a[0:21,80]=1
        self.assertEqual(extract_connected(a)['accepted'],0)

    def test_two_components_count_once_each(self):
        a=np.concatenate([cross(),cross()],axis=1)
        self.assertEqual(extract_connected(a)['accepted'],2)
        self.assertEqual(extract_connected(a,max_components=1)['accepted'],1)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):extract_connected(np.zeros((5,5)))
        with self.assertRaises(ValueError):extract_connected(cross(),0)

if __name__=='__main__':unittest.main()
