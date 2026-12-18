"""Read-only cross-check of native textures, packed survey and rolling receipts.

Run with SITE and an optional --reports folder made by surface_survey.py.
Optional --normals and --colour accept earlier bc3_audit JSON and per-key
colour comparisons. Only identical source and payload hashes inherit metrics.
Use --require-current to fail if any proposed pair is missing or stale.
"""
import argparse,contextlib,hashlib,json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_survey import read,sha,paths,configure

def score(normals,colour):
    n=sum(v['overall']['texels'] for v in normals)
    if n!=sum(x['width']**2 for x in colour):raise ValueError('Colour and normal count differs')
    def rms(rows):
        data=list(rows)
        return math.sqrt(sum(w*y*y for w,y in data)/sum(w for w,y in data))
    p={'texels':n,'levels':len(normals)}
    for k in ('angleRMS','maskRMS'):
        p[k]=rms((v['overall']['texels'],v['overall'][k]) for v in normals)
    for k in ('rgbRMS','linearRMS'):
        p[k]=rms((v['width']**2,v[k]) for v in colour)
    p['motionTexels']=sum(v['motion']['texels'] for v in normals)
    for k in ('differenceRMS','stepDifferenceRMS'):
        p[k]=rms((v['motion']['texels'],v['motion'][d][k])for v in normals for d in ('alongX','alongY'))
    return p

def combine(rows):
    rows=list(rows)
    if not rows:return {}
    out={'materials':len(rows)}
    for k in rows[0]:
        if k.endswith('RMS'):
            w='motionTexels' if k in ('differenceRMS','stepDifferenceRMS')else 'texels'
            out[k]=math.sqrt(sum(d[w]*d[k]**2 for d in rows)/sum(d[w] for d in rows))
        else:out[k]=sum(d[k] for d in rows)
    return out

def check(key,source,folder,proposed,normal,colour,bake,finish,versions,audit):
    inputs=bake._inputs(key)
    actual=paths(folder,key)
    base=key+'.dds';tex=key+'_n.dds'
    width=inputs[key+'.png']['width']
    profile=finish.profiles[key]
    item=dict(width=width,installedHashes=actual,native={k:v['sha256']for k,v in inputs.items()})
    receipt=source/'survey/surface-bake'/(key+'.json')
    item['installedRecordSHA256']=sha(receipt) if receipt.is_file() else None
    reason=bake._verify_one(key,finish,versions,folder,())
    item['installedGate']=reason or 'verified'
    item['structure']={}
    for name in (base,tex):
        if name not in actual:continue
        cut=name==base and key==bake.CUTOUT
        code='DXT5' if name==tex or cut else 'DXT1'
        shape=bake._chain(folder/name,width,code,cut,key)
        item['structure'][name]=[shape['format'],shape['mipBytes'],shape['levels']]
    bundle=read(proposed) if proposed and proposed.is_file() else None
    continuous=bundle and bundle['spec'].get('continuous')
    item['reference']='floating' if continuous else 'rounded'
    if continuous:
        import colour_audit
        if continuous!=sha(Path(colour_audit.__file__)):raise ValueError('Changed colour auditor')
    if base in actual and tex in actual:
        expected={tex:actual[tex],**{n:v['sha256']for n,v in inputs.items() if n in (key+'_n.png',key+'_r.png')}}
        if normal and normal['sha256']==expected and normal['profile']==profile._asdict():
            item['priorNormalMeasured']=True
            if not continuous and colour and colour.get('previous')==actual[base] and colour.get('native')==inputs[key+'.png']['sha256']:
                item['priorColourMeasured']=True
                old=[dict(width=m['width'],rgbRMS=m['before']['rgb'],linearRMS=m['before']['linear'])for m in colour['mips']]
                item['installedScores']=score(normal['mips'],old)
    if bundle is not None:
        spec=bundle['spec'];body=bundle['report']
        if bundle['sha256']!=bake._hash(body):raise ValueError('Rolling report checksum')
        if (spec['inputs']!=inputs or spec['audit']!=audit or spec['material']!=key or
            spec['versions']!=versions or spec['bake']!=sha(Path(bake.__file__)) or
            spec['profile']!=profile._asdict()):raise ValueError('Outdated rolling recipe')
        current=body['current']
        wrapper=current['record'];record=wrapper['item']
        if wrapper['schema']!=bake.SCHEMA or wrapper['sha256']!=bake._hash(record):raise ValueError('Bake record integrity')
        if record['inputs']!=inputs or record['profile']!=profile._asdict():raise ValueError('Baked inputs mismatch')
        if current['gate']!={'verified':1,'dds':2}:raise ValueError('No verify confirmation')
        for is_normal in (False,True):
            name,_,_,stamp=bake._stamp(key,is_normal,inputs,profile,record['polishSHA256'],versions)
            m=record['maps'][name]
            if m['fingerprint']!=stamp or m['sha256']!=current['hashes'][name]:raise ValueError(name+' wrong bake recipe')
            if m['levels']!=width.bit_length():raise ValueError('Missing mip')
        measured=record['audit']
        if measured['fingerprint']!=bake._hash([stamp,m['sha256'],profile._asdict(),audit,32]):raise ValueError('Audit not bound to current bytes')
        item['currentScores']=score(measured['mips'],current['colour'])
        item['newHashes']=current['hashes']
        item['mipBytes']=record['mipBytes']
        item['recordSHA256']=wrapper['sha256']
        item['changed']=[n for n,v in current['hashes'].items() if actual.get(n)!=v]
        if key==bake.CUTOUT:
            item['coverage']={k:record['maps'][base][k] for k in
                ('coveredTexels','alphaThreshold','nativeCoveredTexels','changedAlphaTestTexels')}
            levels=current['colour']
            if 'alphaTestChanged' in levels[0]:
                item['coverage']['allMipChangesFromEncoderTargets']=sum(z['alphaTestChanged']for z in levels)
            else:
                item['coverage']['lostFromBoxFilter']=sum(z['lost']for z in levels)
                item['coverage']['gainedOverBoxFilter']=sum(z['gained']for z in levels)
        if spec['prior']==actual and len(actual)==2 and body['prior'].get('mips'):
            observed=score(body['prior']['mips'],body['prior']['colour'])
            if 'installedScores'in item and observed!=item['installedScores']:raise ValueError('Prior metric disagreement')
            item['installedScores']=observed
        if colour:item['matchesPriorColourBake']=colour['sha256']==current['hashes'][base]
    return item

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=Path,help='Alternate trusted prepared src folder')
    p.add_argument('site',type=Path);p.add_argument('--reports',type=Path)
    p.add_argument('--colour',type=Path);p.add_argument('--normals',type=Path)
    p.add_argument('--only',nargs='+');p.add_argument('--require-current',action='store_true')
    p.add_argument('--require-installed',action='store_true',help='Require every historical DDS to match current receipts')
    opt=p.parse_args()
    site=opt.site.resolve(strict=True)
    out=opt.reports.resolve() if opt.reports else None
    colour=opt.colour.resolve() if opt.colour else None
    baseline=read(opt.normals)['materials'] if opt.normals else {}
    bake,leaf_transfer=configure(site,opt.src)
    import bc3_audit
    finish,versions=bake._read_tools()
    audit=sha(Path(bc3_audit.__file__))
    summary=dict(version=versions,audit=audit,rows={},errors={})
    with contextlib.chdir(site):
        keys=set(opt.only or read(Path('materials/index.json')))
        if not opt.only and leaf_transfer.installed():keys.add('leafcards')
        keys.discard('silt')
        import re
        if not keys or any(not re.fullmatch('[A-Za-z0-9_-]+',k) for k in keys):raise ValueError('Invalid keys')
        for k in sorted(keys):
            f=colour/(k+'.json') if colour else None
            try:
                summary['rows'][k]=check(k,site,site/'Data/textures/Argonia/Gideon',out/(k+'.json.gz')if out else None,
                    baseline.get(k),read(f)if f and f.is_file()else None,bake,finish,versions,audit)
            except (ValueError,TypeError,KeyError,OSError) as exc:
                summary['errors'][k]=str(exc)
    rows=summary['rows']
    if len({row['reference'] for row in rows.values()if 'installedScores'in row or 'currentScores'in row})>1:
        raise ValueError('Cannot pool rounded and floating sRGB references')
    summary['verifiedInstalled']=sum(x['installedGate']=='verified' for x in rows.values())
    summary['prior']=combine(x['installedScores']for x in rows.values() if 'installedScores'in x)
    summary['pairedPrior']=combine(x['installedScores']for x in rows.values() if 'installedScores'in x and 'currentScores'in x)
    summary['pairedCurrent']=combine(x['currentScores']for x in rows.values() if 'installedScores'in x and 'currentScores'in x)
    summary['pending']=sorted(k for k,x in rows.items()if 'currentScores'not in x)
    summary['note']='RMS over all mip texels in degrees for normals, byte codes for specular and diffuse, unit linear colour, native motion sample weights for highlights and steps. Rolling records refer to temporary verified pairs, never to installed game assets.'
    print(json.dumps(summary,indent=1,allow_nan=False))
    if (summary['errors'] or (opt.require_current and summary['pending']) or
        (opt.require_installed and summary['verifiedInstalled']!=len(keys))):sys.exit(1)
if __name__=='__main__':main()
