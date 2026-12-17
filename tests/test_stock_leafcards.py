"""The optional game foliage branch is local to one trace."""
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stderr
import io
import sys
import unittest

for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))

import civic,finish,kit,leafsheet,relief,soiling,twyllbek
import stock_inventory as inv
from stock_trace import TracedFabric


class FoliageStock(unittest.TestCase):
    def test_cards_and_exceptions_restore_settings(self):
        tables=finish.profiles,relief.lookup,soiling.MATERIALS
        before=[t.copy() for t in tables]
        recipes={}
        def check(args):
            self.assertEqual(leafsheet.enabled(),args.leafcards)
            self.assertTrue(all(('leafcards' in t)==args.leafcards for t in tables))
            stamp=inv.recipe(Path.cwd())
            self.assertEqual(recipes.setdefault(args.leafcards,stamp),stamp)
            if args.fail:
                raise ValueError('interrupted trace')
        with patch.object(inv,'run',check):
            inv.with_foliage(Namespace(leafcards=False,fail=False))
            inv.with_foliage(Namespace(leafcards=True,fail=False))
            self.assertNotEqual(recipes[True],recipes[False])
            self.assertEqual(before,list(tables))
            inv.with_foliage(Namespace(leafcards=False,fail=False))
            with self.assertRaises(ValueError):
                inv.with_foliage(Namespace(leafcards=True,fail=True))
            self.assertEqual(before,list(tables))
            with patch.dict(tables[0]),patch.dict(tables[1]),patch.dict(tables[2]):
                leafsheet.enable()
                inv.with_foliage(Namespace(leafcards=False,fail=False))
                self.assertTrue(leafsheet.enabled())
        self.assertEqual(before,list(tables))

    def test_distinct_card_cuts_and_fern_composite(self):
        def check(args):
            plants=[('Ivy',civic.planted,18,1),('Creeper',kit.garland,10,3),
                    ('Brake',lambda f:twyllbek.brake(f,0.,0.,0.,234),0,None)]
            for key,fn,count,tile in plants:
                for mode in ('game','source'):
                    f=TracedFabric(key)
                    f.profile=mode
                    fn(f)
                    doc=f.finish()
                    self.assertFalse(any(r['kind']=='facet' for r in doc['rows']))
                    self.assertEqual(sum(sum(r['polygons'].values()) for r in doc['rows']),
                                     doc['polygons'])
                    sprigs=[s for s in doc['rows'] if s['operator']=='creased leaf sprig']
                    self.assertEqual(bool(sprigs),args.leafcards and mode=='game' and bool(count))
                    if sprigs:
                        self.assertEqual({s['profile']['tile'] for s in sprigs},{tile})
                        self.assertEqual(sum(s['occurrences']*(4 if s['profile']['paired'] else 2)
                                             for s in sprigs),len(f.faces['leafcards']))
                    vines=sum(s['occurrences'] for s in doc['rows'] if s['operator']=='creeper')
                    self.assertEqual(vines,count)
                    if key=='Brake':
                        self.assertEqual(sum(s['occurrences'] for s in doc['rows']
                                             if s['operator']=='fern clump'),1)
                        self.assertEqual('leafcards' in f.faces,args.leafcards and mode=='game')
        with patch.object(inv,'run',check):
            for state in (True,False):
                inv.with_foliage(Namespace(leafcards=state))

    def test_flag_rejects_source(self):
        with patch.object(sys,'argv',['stock_inventory','ignore.db','--leafcards']),redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as exc:
                inv.main()
            self.assertEqual(exc.exception.code,2)


if __name__=='__main__':
    unittest.main()
