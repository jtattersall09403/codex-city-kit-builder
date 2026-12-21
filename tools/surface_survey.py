"""Rebuild and measure one private DDS pair at a time. Preserve the source site.

python surface_survey.py SITE OUT [--only oak iron] [--baseline prior.json.gz]
Optional --baseline is a bc3_audit report usable when all three hashes and the profile match.
Output stores measurement receipts, never installation credentials. The default
matches earlier sRGB byte-code comparisons. Select --continuous for colour_audit
against unrounded mip targets. Use --src for a detached kit with prepared sources.
"""
import argparse,contextlib,gzip,hashlib,json,math,os,re,shutil,sys,tempfile,time
from pathlib import Path
import numpy as np
from PIL import Image

def read(path):
    with (gzip.open if path.suffix=='.gz' else open)(path,'rb') as stream:
        return json.load(stream)

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def diffuse(colour,source,bc,dds,key,continuous):
    if continuous is None:return decode(colour,source,bc,dds,key)
    audited=continuous.material(source,colour.parent,key)
    return [dict(**r,rgbRMS=r['overall']['srgbRMS'],linearRMS=r['overall']['linearRMS'])
            for r in audited['mips']]


def decode(colour,source,bc,dds,key):
    # Compare with earlier colour receipts at the quantized 8-bit encoder input.
    # Only the exchange error is rounded. Keep linear targets in float32.
    card=key in ('leafcards','ricecards')
    with Image.open(source/(key+'.png')) as im:
        w=im.width
        native=np.asarray(im.convert('RGB'))
    target=dds.linear[native]
    if card:
        with Image.open(source/(key+'_a.png')) as im:alpha=np.asarray(im.convert('L'),'f')
        coverage=(alpha.reshape(2,w//2,2,w//2)>=128).mean(axis=(1,3)).ravel()
        paths=None
    levels=[]
    for i,pix in enumerate(bc.unpack(colour,w,b'DXT5' if card else b'DXT1')):
        size=len(pix)
        ref=native if not i else np.rint(255*np.where(target<=.0031308,target*12.92,1.055*target**(1/2.4)-.055)).clip(0,255).astype('u1')
        squared=linear=mean=0.
        for first in range(0,size,128):
            rows=slice(first,first+128)
            rgb=pix[rows,:,:3]
            squared+=np.square(rgb.astype('f')-ref[rows]).sum(dtype='d')
            lit=dds.linear[rgb]
            mean+=lit.sum(dtype='d')
            linear+=np.square(lit-target[rows]).sum(dtype='d')
        n=size*size*3
        row=dict(width=size,rgbRMS=math.sqrt(squared/n),linearRMS=math.sqrt(linear/n),linearMean=mean/n,nativeLinearMean=float(target.mean(dtype='d')))
        if card:
            if size==256:paths=dds.stalk_paths(alpha) if key=='leafcards' else dds.stalk_paths(alpha,tiles=(0,1,2,3))
            tar=dds.cutout_mip(alpha,coverage,paths) if i else alpha
            a=np.rint(tar).clip(0,255)
            row.update(coverage=int((pix[:,:,3]>=128).sum()),alphaTestChanged=int(((pix[:,:,3]>=128)!=(a>=128)).sum()),
                       alphaRMS=float(np.sqrt(np.square(pix[:,:,3]-a).mean(dtype='d'))))
            if size>1:alpha=dds.reduce2(alpha)
        elif pix[:,:,3].min()!=255:raise ValueError('Transparent pixel in opaque '+key)
        levels.append(row)
        if size>1:target=dds.reduce2(target)
    return levels

def paths(folder,key):
    return {p.name:sha(p)for p in [folder/(key+'.dds'),folder/(key+'_n.dds')] if p.is_file()}

def configure(site,src=None):
    """Support a prepared src folder or a builder checkout with split modules."""
    here=(src or site/'src').resolve(strict=True)
    sys.path.insert(0,str(here))
    if not (here/'leaf_transfer.py').is_file():
        sys.path[:0]=[str(here.parents[1]/d) for d in ('kits/materials','tools')]
    import surface_bake,leaf_transfer
    if Path(surface_bake.__file__).resolve()!=(here/'surface_bake.py').resolve():
        raise RuntimeError('Use a fresh process when changing the recipe directory')
    return surface_bake,leaf_transfer


def run(args):
    site=args.site.resolve(strict=True)
    out=args.output.resolve()
    if out.is_relative_to(site):raise ValueError('Choose a report folder outside the prepared site')
    mats=site/'materials';prior=site/'Data/textures/Argonia/Gideon'
    bake,leaf_transfer=configure(site,args.src)
    if args.continuous:import colour_audit as continuous
    else:continuous=None
    with contextlib.chdir(site):
        keys=set(args.only or read(mats/'index.json'))
        if not args.only:keys.update(leaf_transfer.installed_keys())
    keys.discard('silt')
    if not keys or any(not re.fullmatch('[A-Za-z0-9_-]+',k) for k in keys):raise ValueError('Material name')
    old=read(args.baseline)['materials'] if args.baseline else {}
    out.mkdir(parents=True,exist_ok=True)
    started=time.monotonic()
    with tempfile.TemporaryDirectory(dir=out) as tmp,contextlib.chdir(tmp):
        Path('materials').symlink_to(mats,target_is_directory=True)
        dds,bc,versions=bake._tools(True)
        for k,v in dds.finish.optional_profiles().items():dds.finish.profiles.setdefault(k,v)
        for k in sorted(keys):
            file=out/(k+'.json.gz')
            earlier=paths(prior,k)
            before=site/'survey/surface-bake'/(k+'.json')
            spec=dict(material=k,prior=earlier,priorRecord=sha(before)if before.exists() else None,versions=versions,
                      audit=bc.source_sha256,bake=sha(Path(bake.__file__)),inputs=bake._inputs(k),profile=dds.finish.profiles[k]._asdict())
            if continuous:spec['continuous']=sha(Path(continuous.__file__))
            if file.exists():
                row=read(file)
                if row['spec']!=spec or row['sha256']!=bake._hash(row['report']):raise ValueError('Changed inputs or report. Choose a fresh destination for '+k)
                print('reused',k,flush=True);continue
            with tempfile.TemporaryDirectory(dir=tmp) as temp,contextlib.chdir(temp):
                Path('materials').symlink_to(mats,target_is_directory=True)
                dds.out.mkdir(parents=True)
                # Reuse a valid installed pair through private links. A refresh
                # replaces only those links and never writes into the source site.
                if before.is_file() and len(earlier)==2:
                    bake.CACHE.mkdir(parents=True)
                    shutil.copyfile(before,bake.CACHE/before.name)
                    for name in earlier:(dds.out/name).symlink_to(prior/name)
                result=bake._one(k,dds,bc,versions)
                new=paths(dds.out,k)
                if result['inputs']!=spec['inputs']:raise RuntimeError('Source changed')
                gate=bake.verify(k,directory=dds.out)
                current=dict(hashes=new,gate=gate,record=read(bake.CACHE/(k+'.json')))
                current['colour']=diffuse(dds.out/(k+'.dds'),mats,bc,dds,k,continuous)
                legacy=dict(hashes=earlier)
                if len(earlier)==2:
                    legacy['colour']=diffuse(prior/(k+'.dds'),mats,bc,dds,k,continuous)
                    fingerprint={k+'_n.dds':earlier[k+'_n.dds'],**{n:v['sha256']for n,v in spec['inputs'].items()if n in (k+'_n.png',k+'_r.png')}}
                    cached=old.get(k,{})
                    if cached.get('sha256')==fingerprint and cached.get('profile')==spec['profile']:
                        legacy['mips']=cached['mips'];legacy['source']='matched baseline'
                    else:
                        legacy['mips']=bc.material(mats,prior,k,dds.finish.profiles[k],32)['mips']
                        legacy['source']='measured'
                    if paths(prior,k)!=earlier:raise RuntimeError('Previous files changed')
                if before.is_file():
                    rec=bake._cached(before)
                    legacy['recordMapMatch']=bool(rec) and all(rec.get('maps',{}).get(n,{}).get('sha256')==v for n,v in earlier.items()) and len(earlier)==2
                if not len(current['colour'])==len(result['audit']['mips']):raise ValueError('Short mip chain')
                if spec['inputs']!=bake._inputs(k):raise RuntimeError('Sources changed during comparison')
                body=dict(current=current,prior=legacy)
                raw=bake._encode(dict(spec=spec,report=body,sha256=bake._hash(body)))
                with gzip.open('current.json.gz','wb') as spool:spool.write(raw)
                os.link('current.json.gz',file)
            print('verified',k,round(time.monotonic()-started,2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('site',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--only',nargs='+');p.add_argument('--baseline',type=Path)
    p.add_argument('--continuous',action='store_true',help='Use unrounded colour_audit mip targets')
    p.add_argument('--src',type=Path,help='Alternate trusted prepared src folder')
    run(p.parse_args())
