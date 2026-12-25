"""Make an independent game-profile compose viewer under an existing web atlas.

Example from a prepared checkout
python -B tools/compose_preview.py examples/court-market.json --output work/Gideon/atlas/market
The output directory must be fresh. Serve the parent atlas, then open /market/.
"""
from pathlib import Path
import argparse, json, math, os, re, shutil, sys
from tempfile import TemporaryDirectory
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import standalone
read,require=standalone.read,standalone.require


def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=1)+'\n',encoding='utf8')


def default_cameras(scene,folder):
    """Frame actual transformed stock even for a single small coupon."""
    raw=np.memmap(folder/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
    boxes={}
    for key,piece in scene['pieces'].items():
        blocks=[raw[offset//32:offset//32+n,:3] for _,offset,n in piece['0']]
        lo=np.min([p.min(0)for p in blocks],0)
        hi=np.max([p.max(0)for p in blocks],0)
        from itertools import product
        boxes[key]=np.asarray(list(product(*zip(lo,hi))))
    lo=np.full(3,np.inf);hi=-lo
    for key,x,y,z,yaw,_,a,b,c in scene['layout']:
        u,v=math.cos(yaw),math.sin(yaw)
        p=(boxes[key]*[a,b,c])@np.array([[u,v,0],[-v,u,0],[0,0,1]])+[x,y,z]
        lo=np.minimum(lo,p.min(0));hi=np.maximum(hi,p.max(0))
    centre=(lo+hi)/2
    radius=max(.25,float(np.linalg.norm(hi-lo))/2)
    def pose(direction):
        return [(centre+np.asarray(direction)*radius).tolist(),centre.tolist(),26]
    return dict(Approach=pose([.62,-2.12,.54]),Across=pose([-1.54,-1.35,.84]),
                Return=pose([-.52,2.1,.59]),Overview=pose([.68,-.87,1.96]))


def select_assets(scene,materials,assets):
    table=read(assets/'response.json')
    profiles={}
    files=['three.module.min.js','three.core.min.js','OrbitControls.js','RGBELoader.js','sky.hdr']
    for m in materials:
        surface=scene['surfaces'][m]
        base=surface[3].get('substrate',m) if len(surface)>3 and isinstance(surface[3],dict) else m
        if base in ('leafcards','ricecards') and base not in table and 'leaf' in table:
            table[base]={**table['leaf'],'mapSizes':{}}
        require(isinstance(base,str) and re.fullmatch(r'[A-Za-z0-9_-]+',base) and base in table,
                'Missing response profile for '+m)
        profiles[base]=table[base]
    for base in profiles:
        files.extend(base+ending+'.webp' for ending in ('','_n','_r'))
    for name in files:
        p=assets/name
        require(p.is_file() and p.stat().st_size,'Missing shared resource '+name)
    return profiles,files


def preview_sheet(assets,profiles,folder):
    """Temporary colour only. Final maps still load from the shared atlas."""
    from PIL import Image
    size=128
    columns=math.ceil(math.sqrt(len(profiles)))
    sheet=Image.new('RGBA',(columns*size,math.ceil(len(profiles)/columns)*size))
    for i,key in enumerate(profiles):
        with Image.open(assets/(key+'.webp')) as image:
            if key in ('leafcards','ricecards'):
                require('A' in image.getbands() and image.getchannel('A').getextrema()==(0,255),
                        'Expected masked leaf colour')
            tile=image.resize((size,size),Image.Resampling.LANCZOS,reducing_gap=2.)
            sheet.paste(tile,(i%columns*size,i//columns*size))
    sheet.save(folder/'preview.webp',quality=86,method=3)
    return dict(names=list(profiles),columns=columns,size=size)


def stage(site,source,assets,base,views=None,name=None):
    require(re.fullmatch(r'(?:\.\./)+(?:[a-zA-Z0-9_-]+/)*',base),
            'Supply a relative resource root such as ../ or ../../atlas/')
    folder=site/'atlas'
    scene=read(folder/'city.json')
    if views is None:
        sidecar=source.with_suffix('.views.json')
        views=read(sidecar) if sidecar.is_file() else default_cameras(scene,folder)
    materials=standalone.validate(scene,views,folder)
    profiles,files=select_assets(scene,materials,assets)
    title=name or source.stem.replace('-',' ').replace('_',' ').title()
    survey=dict(name=title,sourceSHA256=standalone.sha(source))
    rows=[dict(kind=kind,id=k,accepted=False) for kind,keys in
          [('view',views),('piece',scene['pieces']),('material',materials),
           ('placement',range(len(scene['layout'])))] for k in keys]
    for directory in ('Review','survey'):
        (site/directory).mkdir()
    write(site/'Review/pending.json',rows)
    write(site/'survey/site.json',survey)
    write(site/'survey/views.json',views)
    write(folder/'views.json',views)
    standalone.review(site,folder,scene,survey,views,assets)
    info=dict(**survey,placements=len(scene['layout']),views=len(views),
              assembly=True,assetBase=base,profiles=profiles,clay=False,signature=standalone.signature(site))
    info['preview']=preview_sheet(assets,profiles,folder)
    write(folder/'site.json',info)
    viewer=ROOT/'viewer/standalone'
    for file in ('site.js','register.html','register.js'):
        shutil.copyfile(viewer/file,folder/file)
    for file in ('texture-stream.js','THREE-LICENSE.txt'):
        shutil.copyfile(ROOT/'viewer/web'/file,folder/file)
    imports={'three':base+'three.module.min.js'}
    for script in ('OrbitControls.js','RGBELoader.js'):
        imports['./'+script]=base+script
    index=(viewer/'index.html').read_text(encoding='utf8')
    index,n=re.subn(r'(<script type="importmap">).*?(</script>)',
                    lambda m:m[1]+json.dumps(dict(imports=imports))+m[2],index,flags=re.S)
    require(n==1,'Missing viewer import map')
    (folder/'index.html').write_text(index,encoding='utf8')
    return dict(name=title,placements=len(scene['layout']),pieces=len(scene['pieces']),
                materials=len(materials),resources=len(files),records=len(rows),cameras=list(views),
                triangles=[sum(n//3 for key,*_ in scene['layout'] for _,_,n in scene['pieces'][key][i])
                           for i in ('0','1')],signature=info['signature'])


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('plan',type=Path)
    cli.add_argument('--site',type=Path,default=ROOT/'work/Gideon',help='Prepared atlas and matching material scale table')
    cli.add_argument('--output',required=True,type=Path)
    cli.add_argument('--assets-url',default='../',help='Resource root relative to the published preview folder')
    cli.add_argument('--cameras',type=Path)
    cli.add_argument('--name')
    cli.add_argument('--leafcards',action='store_true',help='Use the masked game foliage when its three native web maps are installed')
    cli.add_argument('--fired-roofs', action='store_true',
                     help='Reuse near fired maps for supported distant game roofs')
    args=cli.parse_args()
    source=args.plan.resolve()
    site=args.site.resolve()
    out=args.output.absolute()
    if out.exists() or out.is_symlink():cli.error('Choose a fresh viewer output')
    os.environ.update(KIT_PROFILE='game',KIT_LEAFCARDS='1' if args.leafcards else '0')
    sys.path.insert(0,str(site/'src'))
    import roomkit, compose, settlement
    spec=read(source)
    layout=compose.compile_plan(spec)
    require(layout,'Empty composition')
    lib=settlement.registry(layout)
    if args.fired_roofs:
        import roofing
        lib=roofing.fired_distant(lib,roofing.fired_roof_keys(layout))
    missing=sorted({row[0] for row in layout}-lib.keys())
    require(not missing,'Unknown pieces '+', '.join(missing))
    views=read(args.cameras) if args.cameras else spec.get('views')
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        trial=Path(tmp)
        roomkit.bake(trial,lib,layout,read(site/'materials/index.json'),interior=False)
        result=stage(trial,source,site/'atlas',args.assets_url,views,args.name)
        if out.exists() or out.is_symlink():cli.error('Viewer output already exists')
        (trial/'atlas').rename(out)
    print(json.dumps(result,indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
