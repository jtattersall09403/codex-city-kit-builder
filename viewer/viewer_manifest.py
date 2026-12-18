from pathlib import Path
import json
def write():
 root=Path('atlas')
 studies=[]
 for name in sorted((root/'studies').glob('*')):
  if (name/'pair.jpg').exists() and all((name/f'grid/{x}_{y}.jpg').is_file() for x in range(4) for y in range(3)):studies.append(name.name)
 from heraldry import boards,groups
 # A page without its index is not a gallery. Offer the link only when both exist.
 data=dict(roomReviews=(root/'room-reviews.json').is_file(),rooms=(root/'rooms/index.json').is_file(),gallery=(root/'stills.html').is_file() and (root/'stills/catalogue.js').is_file(),boards=boards,emblems={**groups,"Topal":"Topal Bay Company"},stills=[p.stem for p in sorted(root.glob('*.jpg'))],studies=studies,
           paths=all((root/f'nav-{k}.json').is_file() for k in ['collision','render']),register=(root/'scrutiny.json').exists())
 (root/'available.js').write_text('window.available='+json.dumps(data)+';\n')
if __name__=='__main__':write()
