"""Independently package both generated skills after checking the full brief."""
from pathlib import Path
import zipfile,hashlib,json
from tempfile import NamedTemporaryFile
from study_prompt import START,DETAIL
keys=['work.record','stock_build.py','--protected-stair','niAlphaproperty'.lower(),'surface_bake.py','development.panels','fracture.drum','settled_flags.floor','forgeskin.recipe','soil-sources.json','soil-fields.json','soiling.py','soil-beds.json','ground_dress.place','dressed_stock.course','weatheredoakwithends','work at three levels','physical materials and pieces','flexible modular kits','site authorship','parallel agents','ground dressing','--banners','banner_register','ducalbase','records.writs','streets.fluted_order','marktopal','aproncheck.py','lanes.apron','screenray.py','signpaint.fields','fittings.links','heraldry.factor_design','signfit.py','cover_between','motifs.json','votive.tablet','watch-akatosh','patron','roomset.seat','roofing.fitted','fittings.wicket','polish.cut_profile','dependency receipt','--interiors','src/clearance.py','surface_detail=edge','new-site','tools/reference.py','madderbank','previously unseen','2048','4096',START.lower(),DETAIL.lower(),'study_prompt.py','correspondence.py','gameplay screenshot','inspect_city','grain.py','budget.py','survey','socket','mip','patrol','emblem','board','fence','arena','isolated','roof valleys','retaining face','multiscale surface irregularity','finial','party wall','footway','gutter','interior','grey','texture','mooring','collision','reference','dungeon','container','strongly connected','variation','skill','clearance','placement','overhead','12','profile','grid-pairs','height','aerial','tread','retest','party','traversal','unassigned ground','grassless','outward normal','abutment','open-space record','terrain','repository']
out=Path('Release');out.mkdir(exist_ok=True)
report={}
for name in ['build-with-gideon','derive-architecture-kit']:
 p=Path('skills')/name/'SKILL.md'
 txt=p.read_text();parts=txt.split('---\n',2)
 assert not parts[0] and len(parts)==3 and parts[1].startswith('name: '+name+'\ndescription: ')
 assert not [w for w in keys if w not in txt.lower()],[w for w in keys if w not in txt.lower()]
 assert txt.count('\n# ')==1 and txt.count('~~~')%2==0
 script=p.parent/'scripts/grid-pairs.sh'
 assert script.read_bytes()==Path('src/grid-pairs.sh').read_bytes()
 if name=='build-with-gideon':
  assert json.load(open('plans/trades.json')) in [json.loads(block.split('~~~')[0]) for block in txt.split('~~~json\n')[1:]]
 dst=out/(name+'.zip')
 with NamedTemporaryFile(dir=out,delete=False) as f:
  with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
   z.write(p,name+'/SKILL.md')
   prompt=script.parent/'study_prompt.py'
   assert prompt.read_bytes()==Path('src/study_prompt.py').read_bytes()
   z.write(prompt,name+'/scripts/study_prompt.py')
   helper=script.parent/'correspondence.py'
   assert helper.read_bytes()==Path('src/correspondence.py').read_bytes()
   z.write(helper,name+'/scripts/correspondence.py')
   z.write(script,name+'/scripts/grid-pairs.sh')
 with zipfile.ZipFile(f.name) as z:assert z.read(name+'/SKILL.md')==p.read_bytes() and z.read(name+'/scripts/grid-pairs.sh')==script.read_bytes() and z.testzip() is None
 Path(f.name).replace(dst)
 report[name]=dict(words=len(txt.split()),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
Path('Review/recipe-check.json').write_text(json.dumps(report,indent=2))
print(report)
