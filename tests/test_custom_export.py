"""Exercise the example's optional export contract without an SDK or native maps."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.append(str(Path(__file__).resolve().parents[1]/'review'))
import custom_stock as demo


class CustomExport(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
        self.site=self.root/'Site'
        self.site.mkdir()
        self.writer=self.root/'write'
        self.writer.write_bytes(b'fixture writer')
        self.game=self.root/'Sill'
        self.out=self.root/'review'
        self.views=[dict(profile='game',lod=i,mesh=str(i),triangles=n,hulls=[1,2])
                    for i,n in enumerate((760,200))]

    def generate(self,site,keys,game,*,registry,writer,leafcards):
        self.assertEqual((site,keys,game),(self.site,[demo.KEY],self.game))
        self.assertEqual((registry,writer,leafcards),({demo.KEY:demo.sill},self.writer,False))
        game.mkdir()
        (game/'stock.json').write_text('{}')
        models,meshes,totals,maps={},{},{},{}
        for row,level in zip(self.views,('near','far')):
            path=game/(level+'.nif')
            path.write_bytes(level.encode())
            n=row['triangles']
            totals[level]=dict(shapes=1,triangles=n,fileBytes=len(level),
                               collisionTriangles=24 if level=='near' else 0)
            meshes[level]=dict(path=path.name,sha256=demo.digest(path),
                               parts=[dict(triangles=n)],**totals[level])
            models[level]=dict(carrier=row['mesh'])
        for name in ['freestone.dds','freestone_n.dds']:
            (game/name).write_bytes(name.encode())
            maps[name]=dict(sha256=demo.digest(game/name))
        return dict(writerSHA256=demo.digest(writer),game={demo.KEY:models},
                    meshes={demo.KEY:meshes},totals=totals,
                    textures=dict(directory='.',materials={'freestone':dict(maps=maps)}))

    def test_targets_bound(self):
        proof=demo.export_game(self,self.site,self.writer,self.game,self.views)
        self.assertEqual(len(proof['targets']),5)
        self.assertEqual(proof['scale'],[1,1,1])
        for name in proof['targets']:
            p=self.game/name
            original=p.read_bytes()
            p.write_bytes(b'tampered')
            with self.assertRaisesRegex(ValueError,'Game target differs'):
                demo.check_targets(self.game,proof['targets'])
            p.write_bytes(original)

    def test_bad_readback(self):
        original=self.generate
        def bad(*args,**kwargs):
            report=original(*args,**kwargs)
            report['meshes'][demo.KEY]['far']['collisionTriangles']=24
            return report
        with patch.object(self,'generate',bad),self.assertRaisesRegex(ValueError,'far readback'):
            demo.export_game(self,self.site,self.writer,self.game,self.views)

    def test_requires_site_and_separate_folders(self):
        cmd=['custom_stock.py','--out',str(self.out)]
        args=['--game-out',str(self.game),'--writer',str(self.writer)]
        site=['--site',str(self.site)]
        for extra in [args,args[:2]+site,args[2:]+site,args+site+['--bake'],
                      args+site+['--game-out',str(self.site/'nested')],
                      args+site+['--game-out',str(self.out)]]:
            with patch.object(sys,'argv',cmd+extra),contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
                demo.main()
        self.assertFalse(self.out.exists())
        self.assertFalse(self.game.exists())


if __name__=='__main__':
    unittest.main()
