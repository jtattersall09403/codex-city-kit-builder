"""Moving sun on decoded SSE weathered stone with a fixed pair of matched cuts."""
import argparse
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
for folder in ('kits/core','kits/blackwood','kits/arnesian','kits/materials','review','tools','targets/skyrim-se'):
    sys.path.insert(0,str(ROOT/folder))
import bc3_audit as bc
from bc3_audit import digest,unit,rms,rounded
from colour_audit import LINEAR,srgb
from stock_lens import camera
import finish
from light_response import axes,balance,wash,register,Y


def verified(path,expected):
    if digest(path)!=expected:
        raise ValueError('Changed input '+str(path))
    return path


def maps(root,source):
    out = {}
    for key,entry in source['textures'].items():
        def chain(suffix,code):
            name = key+suffix+'.dds'
            return list(bc.unpack(verified(root/name,entry['sha256'][name]),2048,code))
        out[key] = (chain('',b'DXT1'),chain('_n',b'DXT5'))
    return out


def sample(image,uv,linear=False):
    """Repeat bilinear lookup. V and green are already exported in the game convention."""
    size = len(image)
    xy = uv*size-.5
    low = np.floor(xy).astype(int)
    sx,sy = (xy-low).astype('f').T[:,:,None]
    i,j = low.T
    def tex(x,y):
        value = image[y%size,x%size]
        return LINEAR[value[:,:3]] if linear else value.astype('f')/255.
    return ((1-sy)*((1-sx)*tex(i,j)+sx*tex(i+1,j))+
            sy*((1-sx)*tex(i,j+1)+sx*tex(i+1,j+1)))


def trilinear(pair,uv,level):
    lo = np.floor(level).astype(int)
    t = (level-lo).astype('f')[:,None]
    out = np.zeros((len(uv),7),'f')
    for k in range(int(lo.min()),min(len(pair[0]),int(lo.max())+2)):
        i = np.flatnonzero((lo==k)|((lo+1==k)&(t[:,0]>0)))
        if len(i):
            fields = np.column_stack([sample(pair[0][k],uv[i],True),sample(pair[1][k],uv[i])])
            out[i] += fields*np.where(lo[i,None]==k,1-t[i],t[i])
    return out


def light(angle):
    a,h = np.deg2rad([angle,18])
    return np.array([np.sin(a)*np.cos(h),-np.cos(a)*np.cos(h),np.sin(h)],'f')


WARM = (1.,1.28,1.13)


def prepare(parts,gains,front):
    # Each BSTriShape is already expanded to one vertex per triangle corner.
    chunks,report = [],{}
    for key,v in parts.items():
        xyz = v['xyz']/70
        uv = v['uv'].astype('f')
        n = v['normal'].astype('f')/127.5-1
        u = np.column_stack((v['bx'],v['by']/127.5-1,v['bz']/127.5-1))
        w = v['tangent']/127.5-1
        report[key] = axes(xyz,uv,u,w)
        rgb = v['rgba'][:,:3]
        chunks.append(np.column_stack([xyz,uv,n,u,w,rgb,wash(rgb,key,gains),
                                       wash(rgb,key,gains,oxide=1.28),
                                       wash(rgb,key,front,oxide=WARM)]))
    data = np.concatenate(chunks).astype('f').reshape(-1,3,26)
    labels = np.concatenate([np.full(len(v)//3,i) for i,v in enumerate(parts.values())])
    return (data,labels,list(parts)),report


class Surface:
    def __init__(self,model,lens):
        data,labels,self.keys = model
        eye,aim,focal = lens['view']
        w,h = self.size = lens['width'],lens['height']
        self.scene = EmbreeScene()
        self.hold = TriangleMesh(self.scene,np.ascontiguousarray(data[:,:,:3]))
        rays = camera(eye,aim,focal,w,h)
        hits = self.scene.run(np.tile(np.array(eye,'f'),(len(rays),1)),rays,output=1)
        self.pixels = i = np.flatnonzero(hits['geomID']>=0)
        self.depth = hits['tfar'][i]
        tri = hits['primID'][i]
        self.label = labels[tri]
        self.view = -rays[i]
        self.face = unit(hits['Ng'][i])
        if ((self.face*self.view).sum(1)<0).any():
            raise ValueError('Reverse surface')
        self.origin = np.ascontiguousarray(np.array(eye,'f')-self.view*self.depth[:,None]+.00029*self.face,'f')
        u,v = hits['u'][i],hits['v'][i]
        vertex = np.einsum('ij,ijk->ik',np.column_stack([1-u-v,u,v]),data[tri])
        self.uv = vertex[:,3:5]
        self.n,self.u,self.v = [unit(vertex[:,j:j+3]) for j in (5,8,11)]
        self.coats = vertex[:,14:].reshape(-1,4,3)/255
        a,b = (data[:,1:,:5]-data[:,:1,:5]).transpose(1,0,2)
        area = np.linalg.norm(np.cross(a[:,:3],b[:,:3]),axis=1)
        density = np.abs(a[:,3]*b[:,4]-a[:,4]*b[:,3])/np.maximum(area,1e-12)
        cosine = np.maximum(.08,(self.face*self.view).sum(1))
        footprint = self.depth*np.sqrt(density[tri]/cosine)*36/(w*focal)
        self.mip = np.clip(np.log2(np.maximum(1,2048*footprint)),0,11)
        # Same horizon and ambient radius as thorn_lens. One seed for both cuts.
        self.sky = np.zeros_like(self.depth)
        angle = np.random.default_rng(109).uniform(0,2*np.pi,(len(i),1)).astype('f')
        for j in range(7):
            r = (j+.5)/7
            probe = self.n*np.sqrt(1-r)+(self.u*np.cos(angle)+self.v*np.sin(angle))*np.sqrt(r)
            hit = self.scene.run(self.origin,np.ascontiguousarray(probe,'f'),output=1)
            self.sky += np.where(hit['geomID']<0,1.,np.clip(hit['tfar']/1.1,0,1))
            angle += 2.399963
        self.sky = (.25+.75*self.sky[:,None]/7)
        self.profile = np.array([finish.game(key) for key in self.keys],'f')[self.label]

    def lit(self,index,sun):
        visible = self.scene.run(self.origin[index],np.tile(sun,(len(index),1)))<0
        return visible & ((self.face[index]@sun)>0)

    def texture(self,index,palette,mip=None):
        fields = np.empty((len(index),7),'f')
        uv = self.uv[index]
        levels = self.mip[index] if mip is None else np.full(len(index),mip)
        for k,key in enumerate(self.keys):
            j = np.flatnonzero(self.label[index]==k)
            if len(j):
                fields[j] = trilinear(palette[finish.substrate(key)],uv[j],levels[j])
        x,y,z = np.split(fields[:,3:6]*2-1,3,axis=1)
        n = unit(x*self.u[index]+y*self.v[index]+z*self.n[index])
        return fields[:,:3],n,fields[:,6]

    def render(self,index,tex,sun,lit,coat=0):
        rgb,n,alpha = tex
        sky = (.5+.5*n[:,2:3])*[.26,.31,.37]+[.146,.132,.117]
        direct = np.maximum(n@sun,0)*lit
        gloss,strength = self.profile[index].T
        spec = np.clip((n*unit(sun+self.view[index])).sum(1),0,1)**gloss*alpha*strength*(direct>0)
        power = np.array([1.36,1.195,.988],'f')
        color = rgb*self.coats[index,coat]
        out = color*(sky*self.sky[index]+direct[:,None]*power)+spec[:,None]*power
        return out.astype('f'),spec


def pair(a,b):
    if a.size!=b.size or a.keys!=b.keys:
        raise ValueError('Changed part list or camera resolution')
    pixels,i,j = np.intersect1d(a.pixels,b.pixels,assume_unique=True,return_indices=True)
    same = a.label[i]==b.label[j]
    close = same & (np.abs(a.depth[i]-b.depth[j])<=.02)
    stats = dict(near=len(a.pixels),mid=len(b.pixels),union=len(a.pixels)+len(b.pixels)-len(i),
                 shared=len(pixels),sameMaterial=int(same.sum()),within20mm=int(close.sum()))
    # Uniform random sample without replacement across all matched pixels.
    take = np.random.default_rng(941).choice(np.flatnonzero(close),16384,replace=False)
    return (i[take],j[take]),stats


def flanks(near,mid,shifted):
    """Additional cameras outside the fit. Track repeat phase on both flanks and rear."""
    results = {}
    for name,eye in [('left',[-6,-1,1.7]),('right',[6,-1,1.7]),('back',[0,6,1.7])]:
        lens = dict(width=440,height=330,view=[eye,[0,0,1.72],41])
        a,b,c = [Surface(m,lens) for m in (near,mid,shifted)]
        (i,j),entry = pair(a,b)
        for key in ('patina','malachite'):
            same = a.label[i]==a.keys.index(key)
            def distance(s):
                delta = a.uv[i[same]]-s.uv[j[same]]
                return np.linalg.norm(delta-np.rint(delta),axis=1)*2048
            if same.any():
                entry[key] = dict(rays=int(same.sum()),meanTexels=[rounded(distance(s).mean()) for s in (b,c)])
        results[name] = dict(lens=lens,metrics=entry)
    return results


def drift(surfaces,samples):
    """Correlate a changed texel with jumps at a matched position on both cuts."""
    a,b = surfaces
    i,j = samples
    delta = a.uv[i]-b.uv[j]
    span = np.linalg.norm(delta-np.rint(delta),axis=1)*2048
    normal = np.rad2deg(np.arccos(np.clip((a.n[i]*b.n[j]).sum(1),-1,1)))
    tone = (b.coats[j,0]-a.coats[i,0])@Y*255
    out = {}
    for k,key in enumerate(a.keys):
        mask = a.label[i]==k
        out[key] = dict(texelP50P95=np.percentile(span[mask],[50,95]).round(2).tolist(),
                        normalDegreesP50P95=np.percentile(normal[mask],[50,95]).round(2).tolist(),
                        vertexSignedMean=rounded(tone[mask].mean()))
    return out


ANGLES = tuple(range(-75,76,15))
EV = [-1,0,1]


def motion(s,index,palettes,suns,lit):
    result = {}
    for name,maps in palettes.items():
        stats = []
        for k in range(12):
            tex = s.texture(index,maps,k)
            spec = np.stack([s.render(index,tex,sun,mask)[1] for sun,mask in zip(suns,lit)])
            # Separate a moving lobe from a hard cast shadow crossing the ray.
            both = (spec[1:]>0)&(spec[:-1]>0)
            step = np.diff(spec,axis=0)[both]
            stats.append([k,rms(spec),int(both.sum()),rms(step),
                          rounded(np.percentile(np.abs(step),95)),
                          rounded(np.mean(tex[0]@Y)),rounded(np.std(tex[0]@Y)),
                          rounded(np.mean(tex[2]))])
        result[name] = stats
    return result


def expose(frames,labels,keys):
    rows = []
    for ev in EV:
        rgb = frames*2**ev
        # Display lightness proxy in 8-bit sRGB code units.
        value = srgb(np.clip(rgb,0,1))@Y
        red = np.median(value[:,labels==keys.index('ironred')],axis=1)
        green = np.median(value[:,labels==keys.index('malachite')],axis=1)
        pale = np.median(value[:,labels==keys.index('patina')],axis=1)
        rows.append([ev,rounded((np.max(rgb,axis=-1)>1).mean()),
                     rounded(pale.mean()),rounded(red.mean()),rounded(green.mean()),
                     rounded((red-green).min()),rounded((red-green).mean())])
    return rows


def compare(surfaces,samples,maps,mode,suns,masks):
    a,b = surfaces
    result,values = {},[]
    for s,index,coat,lit,label in zip(surfaces,samples,mode,masks,('near','mid')):
        tex = s.texture(index,maps)
        frames = np.stack([s.render(index,tex,sun,mask,coat)[0] for sun,mask in zip(suns,lit)])
        result[label] = expose(frames,s.label[index],s.keys)
        values.append(srgb(np.clip(frames,0,1))@Y)
    delta = values[1]-values[0]
    result['switch'] = {}
    for k,key in enumerate(a.keys):
        subset = delta[:,a.label[samples[0]]==k]
        result['switch'][key] = [subset.shape[1],rounded(subset.mean()),rounded(np.abs(subset).mean()),
                                 rounded(np.percentile(np.abs(subset),95))]
    return result


def save(s,sun,label,coat,source,root,palette,angle):
    index = np.arange(len(s.pixels))
    tex = s.texture(index,palette)
    out = np.empty((np.prod(s.size),3),'f')
    out[:] = [.49,.621,.706]
    out[s.pixels] = s.render(index,tex,sun,s.lit(index,sun),coat)[0]
    rgb = np.rint(srgb(np.clip(out,0,1))).astype('u1').reshape(s.size[1],s.size[0],3)
    path = root/(label+'.jpg')
    Image.fromarray(rgb).save(path,quality=85,subsampling=1,optimize=True)
    return dict(image=digest(path),renderer=digest(Path(__file__)),view=source['view'],
                width=s.size[0],height=s.size[1],level=source['level'],covered=len(s.pixels),
                triangles=source['triangles'],sunDirection=sun.tolist(),azimuth=angle,
                elevation=18,ambientSamples=7,exposure=0,coat=coat,grey=False,
                palette='weathered',variant='registered' if coat else 'packed',
                sourceMesh=source['mesh'],sourceAtlas=source['atlas'])


def run(data,control,out):
    from packcheck import decode
    if not __debug__:
        raise ValueError('Enable NIF validation')
    src = HERE.parent/'patina/report.json'
    records = json.loads(src.read_bytes())
    base = HERE.parent/'budget'
    weather = json.loads((base/'weathered.json').read_bytes())
    original = json.loads((base/'audit.json').read_bytes())
    out.mkdir(exist_ok=False,parents=True)
    palettes = dict(weathered=maps(data/'textures/Argonia/Gideon',weather),original=maps(control,original))
    parts,inputs = [],{}
    for k,label in enumerate(('near','mid')):
        path = data/'meshes/Argonia/Gideon'/(records['SSE']['damp'][k]['stem']+'.nif')
        inputs[label] = weather['cuts'][label]['sha256']
        parts.append(decode(verified(path,inputs[label]))[0])
    colours = [{m:(v['xyz'],v['rgba'][:,:3]) for m,v in p.items()} for p in parts]
    gains = balance(*colours)
    front = balance(*colours,front=True)
    near,u0 = prepare(parts[0],{},{})
    mid,u1 = prepare(parts[1],gains,front)
    model = (near,mid)
    aligned = {key:v.copy() for key,v in parts[1].items()}
    charts = {}
    for key in ('patina','malachite'):
        v = aligned[key]
        v['uv'],charts[key] = register(*[(p[key]['xyz']/70,p[key]['uv']) for p in parts],front=key=='patina')
    shifted,_ = prepare(aligned,gains,front)
    textures = {name:{m:d for v in record['textures'].values()
                      for m,d in v['sha256'].items() if m.endswith('.dds')}
                for name,record in [('original',original),('weathered',weather)]}
    result = dict(nif=inputs,register=charts,dds=textures,sources={str(p.relative_to(ROOT)):digest(p) for p in
                  (src,base/'weathered.json',base/'audit.json',Path(__file__).resolve(),
                   ROOT/'kits/arnesian/light_response.py',ROOT/'kits/materials/finish.py',
                   ROOT/'tools/bc3_audit.py',ROOT/'tools/colour_audit.py',
                   ROOT/'review/stock_lens.py',ROOT/'targets/skyrim-se/packcheck.py')},
                  cosineP05MedianSplitUTangentV=[u0,u1],midGains=gains,
                  profiles={m:finish.game(m) for m in parts[0]},oxide=1.28,warm=WARM,frontMidGains=front,
                  azimuth=ANGLES,elevation=18,
                  motionColumns='level specRms steadyCount stepRms absoluteStepP95 preCoatLinearYMean preCoatLinearYStd alphaMean',
                  exposureColumns='EV clippedFraction patina oxide green minimumRedMinusGreen meanRedMinusGreen',
                  switchColumns='rays meanSigned meanAbsolute p95Absolute',
                  cameras={},renders={})
    suns = [light(angle) for angle in ANGLES]
    for key in ('detail','front','underside'):
        reference = {}
        for k in ('near','grey','mid'):
            name = key+'-'+k
            record = records['renders'][name]
            verified(src.parent/(name+'.jpg'),record['image'])
            if k!='near' and any(record[f]!=reference['near'][f] for f in ('view','width','height','sunDirection')):
                raise ValueError('Unmatched '+name)
            reference[k] = record
        surfaces = [Surface(m,reference['near']) for m in model]
        samples,entry = pair(*surfaces)
        entry.update(view=reference['near']['view'],baseline={k:v['image'] for k,v in reference.items()})
        entry['drift'] = drift(surfaces,samples)
        masks = []
        for label,s,index in zip(('near','mid'),surfaces,samples):
            if reference[label]['covered']!=len(s.pixels):
                raise ValueError('Changed camera coverage')
            entry[label+'MipP05MedianP95'] = np.percentile(s.mip,[5,50,95]).round(4).tolist()
            masks.append([s.lit(index,sun) for sun in suns])
            if key=='detail':
                entry[label+'Mips'] = motion(s,index,palettes,suns,masks[-1])
        for name,mode in [('packed',(0,0)),('balanced',(0,1)),('oxide',(2,2)),('warm',(3,3))]:
            entry[name] = compare(surfaces,samples,palettes['weathered'],mode,suns,masks)
        test = Surface(shifted,reference['mid'])
        if not np.array_equal(test.pixels,surfaces[1].pixels) or not np.array_equal(test.depth,surfaces[1].depth):
            raise ValueError('Changed trial geometry')
        variant = [surfaces[0],test]
        entry['registeredDrift'] = drift(variant,samples)
        entry['registered'] = compare(variant,samples,palettes['weathered'],(3,3),suns,masks)
        result['cameras'][key] = entry
        if key=='detail':
            for name,d,coat,angle in [('west',0,0,-75),('east',0,0,75),('mid',1,0,-75),('test',1,3,-75)]:
                source = reference['mid' if d else 'near']
                result['renders'][name] = save(test if coat else surfaces[d],light(angle),name,coat,source,out,palettes['weathered'],angle)
        del surfaces,test,variant,s
    result['flanks'] = flanks(near,mid,shifted)
    (out/'report.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path,help='Weathered Data root')
    parser.add_argument('control',type=Path,help='Original DDS folder')
    parser.add_argument('out',type=Path,help='New output folder')
    args = parser.parse_args()
    run(args.data,args.control,args.out)
