"""Rolling texture tests on 8-pixel maps. No prepared game assets needed."""
import contextlib,gzip,io,json,os,struct,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/d)for d in ('tools','targets/skyrim-se','kits/materials')]
import surface_bake as bake
import surface_survey as survey
import survey_check as check

def emit(dds,stage,key,normal):
    code='DXT5' if normal else 'DXT1'
    b=io.BytesIO()
    Image.new('RGBA',(8,8),(125,127,244,127)).save(b,'DDS',pixel_format=code)
    data=b.getvalue()
    h=bytearray(data[:128]);stride=16 if normal else 8
    for off,x in ((8,0xa1007),(20,stride*4),(28,4),(108,0x401008)):struct.pack_into('<I',h,off,x)
    (stage/(key+('_n'if normal else '')+'.dds')).write_bytes(h+data[128:128+stride]*7)

class Rolling(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(contextlib.chdir(folder.name))
        self.enterContext(patch.object(bake,'NATIVE',(8,)))
        self.emit=self.enterContext(patch.object(bake,'_emit',side_effect=emit))
        self.enterContext(patch.object(sys,'path',sys.path.copy()))
        self.site=Path.cwd()/'site';m=self.site/'materials'
        m.mkdir(parents=True)
        for name,mode,v in (('','RGB',(125,127,244)),('_n','RGB',(126,130,255)),('_r','L',162)):
            Image.new(mode,(8,8),v).save(m/('oak'+name+'.png'))
        self.src=Path(bake.__file__).parent
        self.args=SimpleNamespace(site=self.site,output=Path('reports'),only=['oak'],src=self.src,continuous=False,baseline=None)
        self.record=Path('reports/oak.json.gz')
    def test_private_and_resume(self):
        survey.run(self.args)
        self.assertFalse((self.site/'Data').exists())
        self.assertFalse((self.site/'survey').exists())
        self.assertEqual(list(Path('reports').iterdir()),[self.record])
        first=self.record.stat().st_mtime_ns
        self.emit.reset_mock()
        survey.run(self.args)
        self.assertEqual(first,self.record.stat().st_mtime_ns)
        self.emit.assert_not_called()
        Image.new('L',(8,8),181).save(self.site/'materials/oak_r.png')
        with self.assertRaisesRegex(ValueError,'Changed inputs'):survey.run(self.args)
    def test_tampering(self):
        survey.run(self.args)
        entry=survey.read(self.record)
        entry['report']['current']['colour'][0]['rgbRMS']=65535
        with gzip.open(self.record,'wt')as output:json.dump(entry,output)
        with self.assertRaisesRegex(ValueError,'Changed inputs'):survey.run(self.args)
    def test_read_only_reuse(self):
        with contextlib.chdir(self.site):bake.ensure('oak')
        snapshot=lambda:{str(p):(survey.sha(p),p.stat().st_mtime_ns)for p in self.site.rglob('*')if p.is_file()}
        before=snapshot()
        self.emit.reset_mock()
        self.args.continuous=True
        survey.run(self.args)
        self.emit.assert_not_called()
        self.assertEqual(snapshot(),before)
        report=survey.read(self.record)['report']
        self.assertEqual(report['current']['hashes'],report['prior']['hashes'])
        self.assertEqual(report['current']['colour'],report['prior']['colour'])
        self.assertEqual(report['current']['record']['item']['audit']['mips'],report['prior']['mips'])
    def test_output_and_key_safety(self):
        self.args.output=self.site/'reports'
        with self.assertRaisesRegex(ValueError,'outside'):survey.run(self.args)
        self.assertFalse(self.args.output.exists())
        self.args.output=Path('reports')
        self.args.only=['../oak']
        with self.assertRaisesRegex(ValueError,'Material name'):survey.run(self.args)
        self.assertFalse(self.args.output.exists())

    def test_alignment_and_corrupted_proposal(self):
        survey.run(self.args)
        argv=['survey_check.py',str(self.site),'--only','oak','--reports','reports',
              '--src',str(self.src),'--require-current']
        def invoke():
            stream=io.StringIO()
            with patch.object(sys,'argv',argv),contextlib.redirect_stdout(stream):
                check.main()
            return json.loads(stream.getvalue())
        d=invoke()
        self.assertFalse(d['pending'])
        self.assertEqual(d['rows']['oak']['currentScores']['levels'],4)
        self.assertEqual(d['verifiedInstalled'],0)
        argv.append('--require-installed')
        with self.assertRaises(SystemExit):invoke()
        argv.pop()
        data=survey.read(self.record)
        data['report']['current']['record']['item']['maps']['oak.dds']['sha256']='damaged'
        data['sha256']=bake._hash(data['report'])
        with gzip.open(self.record,'wt')as f:json.dump(data,f)
        with self.assertRaises(SystemExit):invoke()
    def test_weighting(self):
        score=check.combine([dict(texels=3,levels=1,angleRMS=1),dict(texels=1,levels=1,angleRMS=3)])
        self.assertAlmostEqual(score['angleRMS'],3**.5)
        self.assertEqual((score['levels'],score['texels']),(2,4))

if __name__=='__main__':unittest.main()
