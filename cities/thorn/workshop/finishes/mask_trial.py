"""Compare leafcard silhouettes before and after production BC3 compression.

Run python src/mask_trial.py OUT from the staged opaque game site. Isolated
card trials use the opaque stock's names and datums. No installation writes.
"""
import argparse
from contextlib import chdir
from functools import partial
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw


def count(mask):
    return int(np.count_nonzero(mask))


def decisions(source,decoded):
    if source.shape!=decoded.shape or source.ndim!=2:
        raise ValueError('Mismatched cutout masks')
    a,b = source>127,decoded>127
    return dict(texels=source.size,accepted=count(a),lost=count(a&~b),gained=count(b&~a))


def difference(source,decoded):
    # 0 sky, 1 opaque branch, 2 two-sided card. A switch from leaf to
    # leaf may also change visible depth without changing the silhouette.
    a,x = source
    b,y = decoded
    overlap = (a>0)&(b>0)
    return dict(covered=count(a),cards=count(a==2),decodedCards=count(b==2),
                lost=count((a>0)&(b==0)),gained=count((b>0)&(a==0)),
                changedDepth=count(overlap&(np.abs(x-y)>.001)))


def encode():
    import bc3_audit, dds, leafsheet, stock_lens
    from leaf_audit import sha
    leafsheet.bake(Path.cwd())
    original,mask = stock_lens._mask(Path('materials'))
    src = []
    clip = dds.clip_indices
    def observe(image,encoded):
        src.append(np.array(image.getchannel('A')))
        return clip(image,encoded)
    with patch.object(dds,'clip_indices',observe):
        dds.emit('leafcards',False)
    file = dds.out/'leafcards.dds'
    bc = [a[:,:,3].copy() for a in bc3_audit.unpack(file,len(original))]
    if len(src)!=len(original).bit_length() or not np.array_equal(src[0],original[:,:,0]):
        raise ValueError('Encoder source mismatch')
    checks = []
    for a,b in zip(src,bc,strict=True):
        q = decisions(a,b)
        checks.append(dict(width=len(a),**q))
        if q['lost'] or q['gained']:
            raise ValueError(('Alpha threshold changed',len(a),q))
    return src,bc,dict(alpha=mask,dds=sha(file),encoder=sha(dds.__file__),
                       sheet=sha(leafsheet.__file__),decisions=checks)


def trace(carrier,pose,width,alpha):
    import stock_lens as lens
    rays = lens.camera(*pose,width,width*3//4)
    origins = np.tile(np.asarray(pose[0],dtype='f'),(len(rays),1))
    hit = lens._through(carrier.scene,origins,rays,carrier.data,carrier.d,
                        carrier.marked,alpha[:,:,None],{})
    ok = hit['geomID']>=0
    mask = np.zeros(len(ok),np.uint8)
    mask[ok] = 1+carrier.marked[hit['primID'][ok]].astype('u1')
    return mask,np.where(ok,hit['tfar'],0.)


def sheet_row(sheet,row,key,width,frames):
    palette = np.array([[190,209,216],[77,53,39],[50,84,46]],np.uint8)
    h = width*3//4
    for j,(label,frame) in enumerate(frames):
        x,y = j*width,row*(h+22)
        image = Image.fromarray(palette[frame[0]].reshape(h,width,3))
        sheet.paste(image,(x,y+22))
        ImageDraw.Draw(sheet).text((x+4,y+4),key+' / '+label)


def run(site,out,width=160):
    from fabric import Fabric
    import leaf_transfer, marsh_tree, thorn_water, stock_sight, stock_lens
    from leaf_audit import sha
    index = site/'atlas/city.json'
    model = json.loads(index.read_bytes())
    if leaf_transfer.enabled(model):
        raise ValueError('Expected an opaque control')
    jobs = {'ThornSaltrice':thorn_water._rice,'ThornHist':thorn_water._hist}
    for i,(h,r) in enumerate(marsh_tree.STOCK):
        jobs['MarshCrown'+str(i)] = partial(marsh_tree._tree,h=h,r=r)
    meta = {**model['surfaces'],'leafcards':[1.]}
    out.mkdir(parents=True,exist_ok=False)
    pics = Image.new('RGB',(5*width*2,6*(width*2*3//4+22)),'#172224')
    with TemporaryDirectory() as temp,chdir(temp),leaf_transfer.bindings(True):
        raw,bc,report = encode()
        report.update(index=sha(index),script=sha(Path(__file__).resolve()),
                      lens=sha(stock_lens.__file__),width=width,cases={})
        for key,build in jobs.items():
            poses = None
            for cut in (0,1):
                f = Fabric(key,cut,profile='game')
                build(f)
                parts = f.pack(meta)
                info = model['pieces'][key]
                if f.sockets!=info['sockets'] or not np.allclose(f.hulls,info['hulls']):
                    raise ValueError(('New collision or socket',key))
                batches = {k:(v,np.zeros(len(v)//3,int)) for k,v in parts.items() if len(v)}
                carrier = stock_sight.Carrier(batches,1,raw[0])
                if carrier.marked is None:
                    raise ValueError(('Missing cards',key))
                if poses is None:
                    poses = list(stock_sight.cameras(carrier.data,8,width))
                name = key+(' near' if not cut else ' far')
                result = report['cases'][name] = dict(
                    mesh=hashlib.sha256(carrier.data.tobytes()+carrier.marked.tobytes()).hexdigest(),
                    triangles=count(carrier.marked),views={})
                for j in (0,1,6,7):
                    pose = poses[j]
                    comparisons = []
                    native = None
                    for a,b in zip(raw,bc):
                        first = trace(carrier,pose,width,a)
                        second = trace(carrier,pose,width,b)
                        if native is None:
                            native = first
                        comparisons.append([*difference(first,second).values(),
                                            count((native[0]>0)&(second[0]==0)),
                                            count((native[0]==0)&(second[0]>0))])
                    result['views'][j] = dict(pose=pose,levels=comparisons)
                if key in ('ThornSaltrice','ThornHist','MarshCrown1'):
                    row = ('ThornSaltrice','ThornHist','MarshCrown1').index(key)*2+cut
                    fields = [('native',raw[0]),('source 5',raw[5]),('BC3 5',bc[5]),
                              ('BC3 7',bc[7]),('BC3 9',bc[9])]
                    sheet_row(pics,row,name,width*2,
                              [(label,trace(carrier,poses[0],width*2,field)) for label,field in fields])
                print(name,flush=True)
    report['channels'] = list(difference((np.array([0]),np.array([0.])),
                                        (np.array([0]),np.array([0.]))))+['lostFromNative','gainedFromNative']
    report['sheetWidthPerPose'] = width*2
    pics.save(out/'mask.jpg',quality=94,subsampling=0)
    report['image'] = sha(out/'mask.jpg')
    (out/'mask.json').write_text(json.dumps(report,sort_keys=True)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    run(Path.cwd(),parser.parse_args().out.resolve())
