import unittest
from seed8 import reachability,check_candidate,integration_status

class Recombination(unittest.TestCase):
    def test_reference(self):
        request={"edges":[["a","b"],["b","c"],["c","a"],["x","y"]],"start":"a"}
        self.assertEqual(reachability(request),["a","b","c"])
        self.assertEqual(check_candidate(request,["a","b","c"])["status"],"matches_reference")
        self.assertEqual(check_candidate(request,["a","b"])["status"],"rejected")
        self.assertEqual(check_candidate(request,["a","b","c","x"])["status"],"rejected")
        self.assertEqual(integration_status({"project":"egglog"}),"unresolved")
        self.assertEqual(integration_status(dict.fromkeys(["project","revision","license","source_sha256","audit_receipt"],"example")),"review_required")
