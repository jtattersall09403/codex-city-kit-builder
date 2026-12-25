from pathlib import Path
import json,sys
from PIL import Image,ImageOps,ImageDraw
root=Path(__file__).resolve().parents[1]
city=root.parents[1]/'city'
sys.path.insert(0,str(city/'review'))
import correspondence as c
ref=city/'cities/thorn/research/Physical/L1-01/Indoor/DresLedgerShelf/study.jpg'
# Native crops chosen against the actual compact shelf and actual neighbouring room.
spec={
 'A1':('Window and upper masonry reveal','LedgerShelf',(0,0,360,365),'Diamond glazing and heavy rectangular timber still retain a shared Gideon convention.'),
 'B1':('Left crown, plank ends and pier capital','ShelfCrown',(175,120,620,517),'Stepped teal band and stepped bearing capital match the motif; the reference has more defined bronze trim, worn profile and peg heads.'),
 'C1':('Right crown and upper board closure','ShelfCrown',(520,100,1035,515),'Wood and inlay present; reference has deeper projected head and denser end fastening.'),
 'D1':('Right capital and adjoining wall surface','ShelfCrown',(775,30,1120,440),'Capital and weathered plaster present; reference finish has irregular spalls and clearer material edges.'),
 'A2':('Left reveal, glazing and corbel','ShelfJoints',(0,0,315,500),'Shared diamond timber glazing remains. Stone visibly bears the sill; inlay low contrast.'),
 'B2':('Left shelf end, corbel and upright','ShelfJoints',(210,5,640,440),'Three stepped corbel layers and real 60mm board; narrower usable span and fewer pegs than study.'),
 'C2':('Middle board, backing and shelf edge','ShelfJoints',(420,180,850,650),'Three-dimensional wood, distinct shelf and backing; visible repeating grain and shallow edge profile.'),
 'D2':('Right pier inlay and neighbouring plaster','ShelfJoints',(770,90,1120,540),'Bronze and teal stepped treatment; a large right-edge field is the adjacent wall, not absent geometry. Upper copper ornament is subdued.'),
 'A3':('Lower window reveal, sill and floor','LedgerShelf',(0,400,360,840),'Actual connected sill/corbel and floor; common square clay floor visual needs dedicated regional replacement.'),
 'B3':('Left lower board, bracket and base','ShelfBase',(100,190,535,685),'Stepped support and continuous masonry foot; reference much broader shelf/foot.'),
 'C3':('Middle base, masonry and stepped bronze line','ShelfBase',(330,205,835,710),'Low water-stained base plus real band; dark stains overly uniform and abrupt versus the reference.'),
 'D3':('Right base, plinth termination and floor','ShelfBase',(740,240,1120,825),'Real floor contact and visible junction; smaller base mass and less subtle wear than study.')
}
for tone in ('finish','grey'):
 d=root/'compare'/tone
 d.mkdir(exist_ok=True)
 matches={}
 for cell,(feature,view,box,note) in spec.items():
  img=root/'diagnostic'/('Ulvarys-'+view+('-grey' if tone=='grey' else '')+'.jpg')
  l,t,r,b=box
  matches[cell]=dict(feature=feature,note=note,missing=False,unavailable=False,defects=[note],image=str(img),rect=[l/1120,t/840,(r-l)/1120,(b-t)/840])
 (d/'input.json').write_text(json.dumps(matches,indent=2))
 c.build(ref,d/'input.json',d)
 for cell in c.CELLS:
  a=Image.open(d/'reference'/f'{cell}.png').convert('RGB')
  b=Image.open(d/'actual'/f'{cell}.png').convert('RGB')
  # Preserve both native crops at >= their own pixel size: display at matching height.
  h=max(a.height,b.height);a=a.resize((round(a.width*h/a.height),h));b=b.resize((round(b.width*h/b.height),h))
  panel=Image.new('RGB',(a.width+b.width+16,h+28),'#172323')
  panel.paste(a,(0,28));panel.paste(b,(a.width+16,28))
  draw=ImageDraw.Draw(panel);draw.text((5,7),cell+' STUDY',fill='white');draw.text((a.width+21,7),tone.upper()+' ACTUAL',fill='white')
  (d/'native-pairs').mkdir(exist_ok=True);panel.save(d/'native-pairs'/f'{cell}.jpg',quality=95,subsampling=0)
