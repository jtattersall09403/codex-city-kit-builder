"""Compare published grain handoff with current trial including stale cache controls."""
from pathlib import Path
import copy,sys,hashlib,json,subprocess
import numpy as np
from tools.places import kit_surfaces as ks
def read(path):return json.loads(path.read_bytes())
def digest(obj):return hashlib.sha256(json.dumps(obj,allow_nan=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_hash(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def test(old,current,out):
    root=Path(ks.__file__).resolve().parents[2]
    git=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    result={'integrationCommit':git,'script':file_hash(Path(__file__)),'rooms':{}}
    both=[old,current/'adapter']
    def pair(name):return [read(d/(name+'.json')) for d in both]
    hand=pair('handoff')
    receipts=pair('stock-readback')
    atlas=pair('atlas-provenance')
    composed=pair('actual-supports')
    result['control']={k+'.json':file_hash(old/(k+'.json')) for k in ('actual-supports','handoff','stock-readback','atlas-provenance')}
    assert receipts[0]['allExportedSizeFiles']==receipts[1]['allExportedSizeFiles']
    result['nativeSizesEqual']=True
    for host in ('Riana','Ulvarys'):
        name='HomeThorn_'+host
        context=ks._room_context(current/'revised'/name)
        oldf,newf=(h[host] for h in hand)
        assert oldf['pose']==newf['pose']
        oldrows,newrows=[c['requests'][host]['compiled']['spaces'][name]['things'] for c in composed]
        record=result['rooms'][host]={'recordsSHA256':[digest(f) for f in (oldf,newf)],'boards':{},'adversarial':{}}
        for n,oldrow,newrow in zip(range(3),oldrows,newrows,strict=True):
            a,b=[h['surfaces'][n] for h in (oldf,newf)]
            sid=a['id']
            assert sid==b['id'] and a['supportZ']==b['supportZ']
            diff=np.array(b['polygons'])-a['polygons']
            assert np.allclose(abs(diff),[.018,0,0])
            disp=np.subtract(newrow['d'],oldrow['d'])*1000
            assert abs(np.linalg.norm(disp)-[2.52,2.52,3.6][n])<1.e-7
            record['boards'][sid]=dict(datumDeltaMM=disp.tolist(),clearHeightM=[a['clearHeightMetres'],b['clearHeightMetres']])
        fabricated=copy.deepcopy(context[0])
        fabricated['fixedFurnishings']=[oldf if f==newf else f for f in fabricated['fixedFurnishings']]
        for key,ctx,fixture,receipt in (
           ('staleHandoff',context,oldf,receipts[1]),
           ('staleReadback',context,newf,receipts[0]),
           ('fresh',context,newf,receipts[1]),
           ('simulatedBothMetadataStale',(fabricated,*context[1:]),oldf,receipts[1])):
            try:
                for s in fixture['surfaces']:ks._inspect(ctx,fixture,receipt,surface_id=s['id'])
                status='accepted'
            except ValueError as exc:status=str(exc)
            record['adversarial'][key]=status
        print(host,record,flush=True)
    out.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':test(*map(Path,sys.argv[1:]))
