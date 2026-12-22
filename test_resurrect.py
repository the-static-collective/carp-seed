import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from resurrect import create,replay,seed_hashes

class Resurrection(unittest.TestCase):
    def test_crossing(self):
        root=Path(__file__).resolve().parent
        cc=os.environ.get("CARP_CC","cc")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for name in ("sender","receiver"):
                (p/name).mkdir()
                for f in ("germinate.c","inhabit.c"):
                    shutil.copy2(root/f,p/name/f)
            trusted=seed_hashes(p/"receiver")
            packet=p/"packet.json"
            create(p/"sender",{"ops":["mul"],"operation":"mul","left":"a","right":-3},packet,cc)
            shutil.rmtree(p/"sender")
            receipt=replay(p/"receiver",packet,p/"descendant",trusted,cc)
            self.assertEqual(receipt["status"],"matched")
            record=json.loads(packet.read_text())
            record["expected"]["child"]="0"*64
            packet.write_text(json.dumps(record))
            with self.assertRaises(ValueError):
                replay(p/"receiver",packet,p/"rejected",trusted,cc)
            self.assertFalse((p/"rejected").exists())
