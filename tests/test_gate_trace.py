"""Preserve construction evidence after moving the civic stock into the kit."""
from pathlib import Path
import sys
import unittest

root=Path(__file__).resolve().parents[1]
for name in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(root/name))

from stock_trace import TracedFabric
import keep_parts


class GateTrace(unittest.TestCase):
    def test_gate_and_plinth(self):
        lib={}
        keep_parts.register_parts(lib)
        for key,op,identifier in (
            ('DucalGate','defaced escutcheon','137c770652e7992e4c56f6e2'),
            ('DucalBase','spoiled plinth face','d4eecbd4aa19151ff6b8217a')
        ):
            with self.subTest(key=key):
                f=TracedFabric(key,environment='exterior')
                f.profile='game'
                lib[key](f)
                records=f.finish()['rows']
                owned=[r for r in records if r['operator']==op]
                self.assertEqual([r['id'] for r in owned],[identifier])
                self.assertEqual(owned[0]['kind'],'surface')
                self.assertFalse(any(r['kind']=='facet' for r in records))


if __name__=='__main__': unittest.main()
