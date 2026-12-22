import unittest
from aperture import inspect

def edge(i,a,b,k="instrument",c=1):
    return dict(id=i,accepts=a,emits=b,kind=k,cost=c,source="synthetic fixture")

class Aperture(unittest.TestCase):
    def test_cases(self):
        r=[edge("a","raw","tokens"),edge("b","tokens","result"),edge("c","result","native","translation"),edge("loop","tokens","raw")]
        for goal,status in [("raw","ALREADY_SATISFIED"),("tokens","DIRECT_CANDIDATE"),("result","COMPOSITION_CANDIDATE"),("native","TRANSLATION_REQUIRED"),("unknown","UNRESOLVED_INVENTORY")]:
            self.assertEqual(inspect(r,"raw",goal)["status"],status)
        self.assertEqual(inspect(r,"raw","unknown",True)["status"],"MISSING_IN_DECLARED_VOCABULARY")
        self.assertEqual(inspect(r,"raw","native"),inspect(list(reversed(r)),"raw","native"))
        self.assertEqual(inspect(r+[edge("expensive","raw","result",c=9)],"raw","result")["path"],["a","b"])
        self.assertEqual(inspect(r+[edge("z","raw","result",c=2)],"raw","result")["path"],["a","b"])
        self.assertFalse(inspect(r,"raw","native")["execution_verified"])
        with self.assertRaises(ValueError): inspect(r+r,"raw","result")
        with self.assertRaises(ValueError): inspect([None],"raw","result")
if __name__=="__main__": unittest.main()
