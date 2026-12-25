"""Re-encode full-size browser textures and audit the actual output headers."""
import argparse,json,tempfile,os,hashlib
from pathlib import Path
from PIL import Image

# These finishes deliberately share an underlying physical substrate.
# New materials must supply their own relief or declare their common origin.
SAME_CUT={
 frozenset(('silt','earth')):'Terrain tint uses the local soil bed.',
 frozenset(('endgrain','greycross')):'Exposure grade changes timber colour at the same cut.',
 frozenset(('fired','smoked')):'Surface darkens during firing on a common clay body.',
 frozenset(('splash','oldstone')):'Same bond and mortar through the tidal line.'}

def check_shared_relief(fingerprints):
 groups={}
 for key,stamp in fingerprints.items():
  groups.setdefault(stamp,set()).add(key)
 results=[]
 for stamp,names in groups.items():
  if len(names)<2:continue
  reason=SAME_CUT.get(frozenset(names))
  if not reason:raise ValueError('Unrelated materials share an identical normal field '+str(sorted(names)))
  results.append(dict(keys=sorted(names),reason=reason,sha256=stamp))
 return results

def check(encode=False,game=False):
 import finish
 fingerprints={}
 index=json.loads(Path('materials/index.json').read_text())
 import leaf_transfer
 index.update({k:[1.] for k in leaf_transfer.installed_keys()})
 for card in sorted(set(index)&set(finish.CUTOUTS)):
  if game:leaf_transfer.validate_dds(Path('Data/textures/Argonia/Gideon'),card)
  else:leaf_transfer.mask(card)
 # Fail before replacing any browser map. Old receipts remain bound to
 # the last successful set, even after a failed candidate preflight.
 for name in index:
  finish.check_roughness(name)
  for suffix in ('','_n','_r'):
   k=name+suffix
   with Image.open('materials/'+k+'.png') as im:
    if im.width!=im.height or im.width not in (2048,4096):raise ValueError((k,im.size))
    if suffix=='_n':fingerprints[name]=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
    if game and name!='silt' and suffix!='_r':
     gamefile=Path('Data/textures/Argonia/Gideon')/(k+'.dds')
     with Image.open(gamefile) as decoded:
      if decoded.size!=im.size:raise ValueError((gamefile,im.size))
 shared=check_shared_relief(fingerprints)
 rows=web(index,encode)
 cards=set(index)&set(finish.CUTOUTS)
 if cards:
  target=Path('atlas/response.json')
  if target.exists():
   response=json.loads(target.read_bytes())
   with leaf_transfer.bindings(cards):
    for card in sorted(cards):response[card]=finish.response(card)
   target.write_text(json.dumps(response,indent=1))
 Path('Review/normal-sources.json').write_text(json.dumps(dict(normalSHA256=fingerprints,shared=shared),indent=1))
 print(len(rows),'source and web texture pairs verified')
 Path('Review/native-maps.json').write_text(json.dumps(rows,indent=1))

def web(index,encode):
 rows={}
 for name,(scale,*_) in index.items():
  for suffix in ('','_n','_r'):
   k=name+suffix
   target=Path('atlas')/(k+'.webp')
   with Image.open('materials/'+k+'.png') as im:
    cutout=k in ('leafcards','ricecards')
    if cutout:
     import leaf_transfer
     alpha=leaf_transfer.mask(k)
     if im.size!=alpha.size:raise ValueError('Leaf alpha dimensions')
     im=im.convert('RGBA')
     im.putalpha(alpha)
    if encode:
     with tempfile.NamedTemporaryFile(dir='atlas',delete=False) as tmp:
      im.save(tmp,format='WEBP',**(dict(lossless=True,exact=True,method=1) if suffix or cutout else dict(quality=97,method=2)))
     os.chmod(tmp.name,0o644);os.replace(tmp.name,target)
    with Image.open(target) as preview:
     if preview.size!=im.size:raise ValueError((target,im.size))
     if cutout and ('A' not in preview.getbands() or preview.getchannel('A').tobytes()!=alpha.tobytes()):
      raise ValueError('Browser leaf opacity changed')
    rows[k]=dict(size=im.width,pixelsPerMetre=round(im.width/(scale if name!='silt' or not suffix else 600/245),2))
 return rows
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--encode',action='store_true');ap.add_argument('--game',action='store_true')
 check(**vars(ap.parse_args()))
