"""Re-encode full-size browser textures and audit the actual output headers."""
import argparse,json,tempfile,os
from pathlib import Path
from PIL import Image
def check(encode=False,game=False):
 rows={}
 for name,(scale,*_) in json.loads(Path('materials/index.json').read_text()).items():
  for suffix in ('','_n','_r'):
   k=name+suffix
   target=Path('atlas')/(k+'.webp')
   with Image.open('materials/'+k+'.png') as im:
    if im.width!=im.height or im.width not in (2048,4096):raise ValueError((k,im.size))
    if encode:
     with tempfile.NamedTemporaryFile(dir='atlas',delete=False) as tmp:
      im.save(tmp,format='WEBP',**(dict(lossless=True,method=1) if suffix else dict(quality=97,method=2)))
     os.chmod(tmp.name,0o644);os.replace(tmp.name,target)
    if Image.open(target).size!=im.size:raise ValueError((target,im.size))
    gamefile=Path('Data/textures/Argonia/Gideon')/(k+'.dds')
    if game and name!='silt' and suffix!='_r' and Image.open(gamefile).size!=im.size:raise ValueError((gamefile,im.size))
    rows[k]=dict(size=im.width,pixelsPerMetre=round(im.width/(scale if name!='silt' or not suffix else 600/245),2))
 print(len(rows),'source and web texture pairs verified')
 Path('Review/native-maps.json').write_text(json.dumps(rows,indent=1))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--encode',action='store_true');ap.add_argument('--game',action='store_true')
 check(**vars(ap.parse_args()))
