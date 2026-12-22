import unittest
from question import discriminate
class Question(unittest.TestCase):
    def test_minimum(self):
        m=["a","b","c"]
        e=[dict(id="x",cost=1,predictions=dict(a="0",b="1",c="1")),dict(id="y",cost=1,predictions=dict(a="0",b="0",c="1")),dict(id="z",cost=3,predictions=dict(a="0",b="1",c="2"))]
        self.assertEqual(discriminate(m,e)["experiments"],["x","y"])
        self.assertEqual(discriminate(m,e[:1])["status"],"UNRESOLVED_DISCRIMINATOR")
        self.assertEqual(discriminate(m,e),discriminate(m,e[::-1]))
        with self.assertRaises(ValueError): discriminate(m,e+e)
if __name__=="__main__": unittest.main()
