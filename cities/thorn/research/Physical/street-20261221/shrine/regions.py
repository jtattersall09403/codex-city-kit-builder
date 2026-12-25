from pathlib import Path
from hashlib import sha256
import sys,json
from PIL import Image
def digest(path):return sha256(path.read_bytes()).hexdigest()
def inspect(root,target):
    target.mkdir(exist_ok=True)
    records={}
    for variant in ('Standard','Narrow34'):
        folder=root/variant
        for name,box in [('Line-0',[610,205,1024,617]),('Line-1',[610,205,1024,617]),('Back-0',[0,130,515,612]),('Portal'+variant.replace('34','')+'-0',[0,0,896,672])]:
            assert (folder/(name+'.jpg')).exists()
            receipts=[]
            for suffix in ('-grey',''):
                stem=name+suffix
                path=folder/(stem+'.jpg')
                r=json.loads(path.with_suffix('.json').read_text())
                assert not r['missing'] and digest(path)==r['image']
                verify=dict(atlas=digest(folder/'atlas/city.json'),mesh=digest(folder/f"atlas/city{r['level']}.bin"))
                assert all(r[k]==v for k,v in verify.items())
                dest=target/(variant+'-'+stem+'.png')
                im=Image.open(path)
                assert im.size==(r['width'],r['height'])
                im.crop(box).save(dest)
                receipts.append({k:r[k] for k in ['view','level','mesh','atlas','covered','width','height']})
                records[dest.name]=dict(image=r['image'],receipt=digest(path.with_suffix('.json')),sha256=digest(dest),box=box,**receipts[-1])
            assert receipts[0]==receipts[1]
    (target/'receipts.json').write_text(json.dumps(records,indent=1)+'\n')
    print(len(records))
if __name__=='__main__':inspect(Path(sys.argv[1]),Path(sys.argv[2]))
