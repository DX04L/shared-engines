import unittest
import numpy as np
from stroke_family_v2 import stroke_family

class StrokeFamilyTests(unittest.TestCase):
    def test_straight_and_diagonal(self):
        for end,expected in [((60,0),'horizontal'),((0,60),'vertical'),((-45,45),'left-fall'),((45,45),'right-fall'),((45,-45),'rising'),((10,10),'dot')]:
            self.assertEqual(stroke_family(np.linspace((0,0),end,9)),expected)
    def test_turn_and_hook(self):
        self.assertEqual(stroke_family(np.array([[0,0],[15,0],[30,0],[40,0],[40,10],[40,20],[40,30],[40,40],[40,50]])),'turn')
        self.assertEqual(stroke_family(np.array([[0,0],[0,10],[0,20],[0,30],[0,40],[0,50],[-5,46],[-10,42],[-15,38]])),'hook')
    def test_tiny(self):
        self.assertIsNone(stroke_family([[0,0],[1,1]]))
if __name__=='__main__': unittest.main()
