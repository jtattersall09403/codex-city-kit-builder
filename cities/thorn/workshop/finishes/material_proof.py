"""Read-only physical stock diagnostics for an already built Thorn atlas.

Run python cities/thorn/workshop/finishes/material_proof.py work/Thorn --out /path/to/new/result
The production compressor writes into a private temporary folder. No shipped
DDS, NIF or runtime result is implied by these coupon trials.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import chdir
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

EXAMPLES = dict(wood='oak', stone='ashlar', hearth='smoked', glass='quarry',
                fibre='wicker', forged='iron')


def save(path, doc):
    path.write_text(json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + '\n')


def coupons(root, out):
    import bc3_audit, finish
    with TemporaryDirectory() as stage, chdir(stage):
        Path('materials').symlink_to(root/'materials', target_is_directory=True)
        import dds  # creates Data when imported, confined to the temporary folder
        samples = {}
        sheet = Image.new('RGB', (1060, 6*178+48), '#191e21')
        draw = ImageDraw.Draw(sheet)
        for j,title in enumerate(['BC1 colour', 'Source normal', 'BC3 normal', 'BC3 specular', 'BC1 mip 3']):
            draw.text((155+j*181,15), title, fill='#eeeeec', font_size=15)
        for i,(family,key) in enumerate(EXAMPLES.items()):
            for normal in (False, True):
                dds.emit(key, normal)
            d = bc3_audit.material(Path('materials'), dds.out, key, finish.profiles[key], 12)
            colour = dds.out/(key+'.dds')
            sha = d['sha256']
            sha[colour.name] = bc3_audit.digest(colour)
            sha[key+'.png'] = bc3_audit.digest(Path('materials')/(key+'.png'))
            mips = [{k:r[k] for k in ('level','width','overall','expectedMeanAmplitude',
                                       'decodedMeanAmplitude','motion')} for r in d['mips']]
            samples[key] = dict(family=family,sha256=sha,profile=d['profile'],mips=mips)
            source = Image.open('materials/'+key+'_n.png').convert('RGB')
            colour_mips = list(bc3_audit.unpack(colour, source.width, b'DXT1'))
            v = 45+i*178
            draw.text((12,v+54),family, fill='#99dddd',font_size=17)
            draw.text((12,v+80),key,fill='#eeeeec',font_size=17)
            draw.text((12,v+108),f"{mips[0]['overall']['p95']:.2f}° p95",fill='#c4c4ca',font_size=14)
            bc3 = Image.open(dds.out/(key+'_n.dds')).convert('RGBA')
            fields = [Image.fromarray(colour_mips[0]), source, bc3.convert('RGB'),
                      bc3.getchannel('A'), Image.fromarray(colour_mips[3])]
            for j,field in enumerate(fields):
                size = 160 if j<4 else 20
                left = (field.width-size)//2
                patch = field.crop((left,left,left+size,left+size)).resize((160,160),Image.Resampling.NEAREST)
                sheet.paste(patch,(155+181*j,v))
            print(key,mips[0]['overall'],flush=True)
        save(out/'compression.json',samples)
        sheet.save(out/'coupons.png')


def check_uv(v, key, mat, scale):
    from uvpack import area2, pack_uv
    uv = v[:,6:].copy().reshape(-1,3,2)
    uv[:,:,1] = 1 - uv[:,:,1]
    before = area2(uv)
    naive = area2(uv.astype('f2'))
    areas = np.cross(*np.diff(v[:,:3].astype(float).reshape(-1,3,3)*scale,axis=1).transpose(1,0,2))
    physical = np.linalg.norm(areas,axis=1)
    bad = int(np.count_nonzero(before*naive<=0))
    try:
        pack_uv(uv,key,atlas=mat=='leafcards')
    except ValueError as err:
        return dict(rawLoss=bad,failed=len(before),error=str(err)[:140])
    packed = area2(uv.astype('f2'))
    return dict(rawLoss=bad,failed=int(np.count_nonzero(before*packed<=0)),
                areaM2=float(physical.sum()/2),uvArea=float(np.abs(packed).sum()/2),
                uvFlat=int(np.count_nonzero(before==0)))


def geometry(root, out):
    import grain, relief, finish, material_review
    atlas = root/'atlas'
    meta = json.loads((root/'materials/index.json').read_bytes())
    response = json.loads((atlas/'response.json').read_bytes())
    profiles = {k:v._asdict() for k,v in finish.profiles.items()}
    families, textures, evidence, failures, witnesses = {}, {}, {}, [], {}
    for level in (0,1):
        rows,sources = grain.measure(level,atlas,atlas/'rooms',False,())
        for scope,info in sources.items():
            path = Path(info['atlas'])
            file = path/f'city{level}.bin'
            if grain.load(path/'city.json').keys() < {'pieces','layout'}:
                raise ValueError(scope)
            geometry = np.memmap(file,mode='r',dtype='<f4').reshape(-1,8)
            if hashlib.sha256(geometry).hexdigest()!=info['streamSHA256']:
                raise RuntimeError('Rebuild during measurement')
            blobs = (path/'city.json').read_bytes()
            if hashlib.sha256(blobs).hexdigest()!=info['layoutSHA256']:
                raise RuntimeError('Layout changed during measurement')
            evidence.setdefault(scope,{})[str(level)] = [info['layoutSHA256'],info['streamSHA256']]
            city = json.loads(blobs)
            groups = {(k,m):geometry[offset//32:offset//32+n]
                      for k,piece in city['pieces'].items() for m,offset,n in piece[str(level)]}
            for r in rows:
                if r['scope']!=scope:continue
                k,m = r['piece'],r['material']
                family = relief.lookup.get(m,'unknown')
                name = finish.substrate(m)
                if name not in textures:
                    if name not in meta:raise ValueError(name)
                    stock = material_review.stock_surface(root/'materials',name,'finish',profiles)
                    width = stock['files'][name+'.png']['size'][0]
                    matches = all(response.get(name,{}).get(field)==x for field,x in profiles[name].items())
                    textures[name]=dict(family=family,repeatM=meta[name][0],heightStdMM=meta[name][2],
                          files=stock['files'],missing=stock['missing'],response=profiles[name],
                          responseMatches=matches,nominalPxM=round(width/meta[name][0],1))
                band = ('fort interiors' if scope.startswith('HomeThorn_Moth') else 'city interiors') if scope!='Exterior' else (
                    'fort exterior' if k.startswith(('Moth','TmFort','TmMoth','TmGaol','Watch')) else 'city or shared exterior')
                label = ' / '.join([band,('near','far')[level],family])
                item = families.setdefault(label,Counter())
                uv = check_uv(groups[k,m],k,m,[r['sx'],r['sy'],r['sz']])
                for field in ('features','faces','nonManifoldEdges','degenerateFaces','straightRuns','flatDiscs'):
                    item[field]+=r[field]
                for field in ('rawLoss','failed','uvFlat'):
                    item[field]+=uv.get(field,0)
                if uv['failed']:failures.append(dict(scope=scope,key=k,material=m,level=level,**uv))
                item['areaM2']+=uv.get('areaM2',0.)
                item['chartAreaM2']+=uv.get('uvArea',0.)*meta[name][0]**2
                for length in grain.BANDS:
                    for prefix in ('profile','quiet','sumSagMM'):
                        field=prefix+str(length)
                        item[field]+=r[field]
                if r['longestRun']>item['longestRun']:
                    item['longestRun']=r['longestRun']
                    witnesses[label]=dict(piece=k,scope=scope,material=m,
                        start=[r['runA'+a] for a in 'xyz'],end=[r['runB'+a] for a in 'xyz'])
    save(out/'surfaces.json',textures)
    save(out/'measured.json',dict(families=families,scopes=evidence,failedGroups=failures,longRuns=witnesses))


def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    root,out=args.site.resolve(),args.out.resolve()
    sys.path.insert(0,str(root/'src'))
    sys.dont_write_bytecode=True
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as td:
        os.environ['KIT_BINARY_CACHE']=td
        geometry(root,out)
        coupons(root,out)
        summarize(out)


def summarize(out):
    load=lambda name: json.loads((out/name).read_text())
    geometry=load('measured.json')
    surfaces=load('surfaces.json')
    fields=load('compression.json')
    rows=geometry['families']
    total=sum((Counter(row) for row in rows.values()),Counter())
    missing=[k for k,r in surfaces.items() if r['missing'] or not r['responseMatches']]
    report=[
        '# L1-03 · Thorn and Fort Thornmoth material audit',
        '',
        '**Diagnostic only.** Retain the atlas and source digests with the figures. Re-run on changed geometry or finish inputs.',
        '',
        f"Read {len(geometry['scopes'])-1} room atlases and the exterior at two cuts. Inspected {total['faces']:,} triangles counting each scaled stock variant once per scope and cut. The geometry includes hidden faces and terrain. City exterior includes shared stock. Fort exterior groups Moth, TmFort, TmMoth, TmGaol and Watch prefixes. Other shared items such as imperial roofs remain in the common group.",
        '',
        f"Of {len(surfaces)} physical substrates, {len(missing)} have missing source maps or a response mismatch ({', '.join(missing) or 'none'}). Logical redcedar inherits cedar. See [surfaces.json](surfaces.json) for hashes, repeat widths, nominal texels per metre, baked source height standard deviation in mm and response profiles. This height statistic comes from surface_core.out. It describes the normal-map source. The measured mesh profiles below include deliberate curvature.",
        '',
        f"After the game V flip, direct half conversion loses or reverses {total['rawLoss']:,} UV triangles. The exporter’s uvpack.pack_uv leaves {total['failed']:,} triangles in failed groups. Geometry diagnostics report {total['degenerateFaces']:,} degenerate faces and {total['nonManifoldEdges']:,} non-manifold edge incidences. Review shared edges, hard cuts and closed overlapping solids before treating an incidence as a hole.",
        '',
        '## Profiles by family',
        '',
        'grain.measure tests continuation along feature edges. A quiet sample has less than 0.05 mm sag at the centre of an 82 mm chord test. A zero sample count leaves relief unmeasured at this span. Area ratio is packed UV area times repeat area divided by mesh area. A ratio near one cannot establish grain direction or local stretch. Longest feature witnesses include straight single edges. [Measured data](measured.json) includes the other three spans, witness coordinates, layout and binary hashes and any UV failures.',
        '',
        '| Region / cut / family | Faces | UV losses before / after | Area ratio | Profiles / quiet | Longest m | Witness |',
        '| --- | ---: | ---: | ---: | ---: | ---: | --- |'
    ]
    for k,r in sorted(rows.items()):
        ratio=r['chartAreaM2']/max(1e-20,r['areaM2'])
        witness=geometry['longRuns'].get(k,{}).get('piece','—')
        report.append(f"| {k} | {r['faces']:,} | {r['rawLoss']} / {r['failed']} | {ratio:.3f} | {r['profile82']} / {r['quiet82']} | {r['longestRun']:.3f} | {witness} |")
    report += [
        '',
        '## Production compression on isolated coupons',
        '',
        'Each selected substrate uses dds.emit in a temporary directory. bc3_audit decodes every mip including the 1 px tail. BC3 normal angular error and amplitude byte error compare with the gain-adjusted, V-flipped and gloss-filtered source. See [all mip measurements](compression.json) for both 25-point motion sweeps, sampled over at most 12 × 12 blocks per level. BC1 colour is decoded for visual comparison only. The raw source and game normal images deliberately have opposite green conventions.',
        '',
        '| Family | Sample | Mips | Top p95 ° | Mip 3 p95 ° | Top mask RMS / 255 |',
        '| --- | --- | ---: | ---: | ---: | ---: |'
    ]
    for k,v in sorted(fields.items()):
        m=v['mips']
        report.append(f"| {v['family']} | {k} | {len(m)} | {m[0]['overall']['p95']:.3f} | {m[3]['overall']['p95']:.3f} | {m[0]['overall']['maskRMS']:.3f} |")
    report += [
        '',
        '![Central 160 texel patches. Last column uses the same footprint at mip 3 enlarged eightfold.](coupons.png)',
        '',
        '## Reproduce',
        '',
        'From the checkout root run `python cities/thorn/workshop/finishes/material_proof.py work/Thorn --out /tmp/thorn-material-trial` with a fresh path. Requires the prepared kit sources, C++17 compiler, full atlas, room index, response.json and original material PNGs. The prepared site remains read-only.',
        '',
        'The audit covers no live shader, Skyrim mesh readback, two-sided leaf test, visibility proof, master comparison, signed relief attribution or completed appearance judgement. Review cutouts if introduced. Validate every other substrate in the final DDS build and retain a matched grazing, underside, grey and finished review on the installed pieces.'
    ]
    (out/'report.md').write_text('\n'.join(report)+'\n')


if __name__ == '__main__':
    run()
