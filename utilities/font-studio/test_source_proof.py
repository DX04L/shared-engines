import unittest
import numpy as np
import cv2
from source_proof import templates,proof,ink_mask

class TestProof(unittest.TestCase):
    def sample(self,thickness):
        a=np.zeros((340,360),np.uint8)
        for y in (40,100,160):cv2.line(a,(30,y),(145,y+4),1,thickness)
        for x in (220,280):cv2.line(a,(x,30),(x+3,145),1,thickness)
        return a.astype(bool)
    def test_source_thickness_not_base(self):
        thin,_=proof(templates(self.sample(4)));thick,_=proof(templates(self.sample(15)))
        for k in ('一','二','三','十','工','王'):
            self.assertIsNone(thin[k]['reason'],k);self.assertIsNone(thick[k]['reason'],k)
        self.assertGreater(thick['一']['mask'].sum(),2.4*thin['一']['mask'].sum())
    def test_missing_vertical_abstains(self):
        a=self.sample(6);a[:,190:]=0;r,_=proof(templates(a))
        self.assertIsNone(r['一']['reason']);self.assertIsNone(r['十']['mask'])
    def test_no_evidence(self):
        self.assertEqual(proof(templates(np.zeros((64,64),bool))),({},None))
    def test_input_immutable_and_threshold(self):
        a=self.sample(6);g=(255-200*a).astype('uint8');b=g.copy();m=ink_mask(g)
        np.testing.assert_array_equal(m,a);np.testing.assert_array_equal(g,b)
    def test_cross_not_a_template(self):
        a=np.zeros((200,200),np.uint8);cv2.line(a,(30,100),(170,100),1,8);cv2.line(a,(100,30),(100,170),1,8)
        self.assertEqual(sum(map(len,templates(a).values())),0)
if __name__=='__main__':unittest.main()
