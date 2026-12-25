"""Draw the registered contact survey. Provide the blocks folder and survey output directory."""
import json,sys,hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import shapely as sh
from shapely.geometry import shape

root,out=map(Path,sys.argv[1:])
r=json.loads((out/'measure.json').read_text())
assert hashlib.sha256((root/'district.json').read_bytes()).hexdigest()==r['inputs']['district.json']
d=json.loads((root/'district.json').read_text())
p={k:shape(v['footprint']) for k,v in d['plots'].items()}
p.update({'Deck'+k[5:]:shape(v['footprint']) for k,v in d['waterfront']['dwellings'].items()})
bg='#f7f4ed'; ink='#172f38'; muted='#47616a'; water='#dce7e8'; paper='#fffdfa'
colors={'flush':'#006862','taper':'#b43b29','setback':'#744699'}
S=2
im=Image.new('RGB',(1920*S,1210*S),bg)
draw=ImageDraw.Draw(im)
def txt(x,y,s,size=19,color=ink,bold=False,anchor='lm'):
    name='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    draw.text((x*S,y*S),str(s),fill=color,font=ImageFont.truetype(name,size*S),anchor=anchor)
def line(a,b,c,w):
    draw.line([(int(x*S),int(y*S)) for x,y in (a,b)],fill=c,width=round(w*S))
def transform(pt):
    x,y=pt
    return (52+6.15*(x+168),185-6.15*(y+20))
def fill(g,c,border=None):
    for poly in sh.get_parts(g):
        for i,ring in enumerate([poly.exterior,*poly.interiors]):
            xy=[tuple(round(v*S) for v in transform(t)) for t in ring.coords]
            draw.polygon(xy,fill=paper if i else c,outline=border,width=2)
txt(32,43,'THORN     /     DISTRICT SURVEY                                      01     PARTY WALLS & STREET LEVELS',18,muted,True)
txt(30,101,'Where the occupied blocks meet',46,ink,True)
txt(1888,102,'64 plots    +    4 deck annexes     /     51 public spaces    +    deck walk',22,ink,False,'rm')
draw.rectangle((25*S,150*S,1480*S,1060*S),water)
fill(shape(d['wall']),'#627982')
for row in d['spaces'].values():fill(shape(row['footprint']),paper)
fill(shape(d['waterfront']['walk']),paper)
for key,poly in p.items():
    fill(poly, '#b9d1ce' if r['plots'][key]['levelFrontageM'] else '#eed0ae','#827f74')
for x in d['composition']['merchantTrial']['setbackRectangles'].values():
    fill(shape(x['lowerFootprint']),'#e0c9ee','#765187')
for k in r['publicJunctions']:
    if k['dz'] is not None and abs(k['dz'])>.01:line(*map(transform,k['line']),'#233c8b',3.8)
for row in r['parties']:
    a,b=map(transform,row['line'])
    line(a,b,paper,10)
    line(a,b,colors[row['kind']],6)
for key,poly in p.items():
    dot=sh.maximum_inscribed_circle(poly,tolerance=.12).coords[0]
    x,y=transform(dot)
    n=r['plots'][key]['block']
    txt(x,y,n if n!='deck' else key[4:],15 if n!='deck' else 13,ink,True,'mm')
txt(50,196,'N',20,ink,True,'mm')
line((50,218),(50,287),ink,3)
line((50,218),(43,239),ink,3)
line((50,218),(57,239),ink,3)
for i in range(4):line((1140+i*61.5,1000),(1140+(i+1)*61.5,1000),ink if not i%2 else paper,8)
for x in [0,20,40]:txt(1140+x*6.15,1030,str(x)+(' m' if x==40 else ''),18,ink,False,'mm')
txt(1515,189,'Shared wall lines',26,ink,True)
for i,(k,s) in enumerate([('flush','Flush'),('taper','Tapered'),('setback','Recessed')]):
    y=249+i*53
    rows=[q for q in r['parties'] if q['kind']==k]
    line((1515,y),(1572,y),colors[k],7)
    txt(1593,y,s,19,ink,True)
    txt(1884,y,f"{sum(q['m'] for q in rows):.2f} m",20,ink,False,'rm')
txt(1515,406,'Floor against street',26,ink,True)
for i,(c,s) in enumerate([('#b9d1ce','Some level frontage'),('#eed0ae','No level frontage found'),(paper,'Public ground'),('#627982','Curtain wall')]):
    y=465+i*46
    draw.rectangle((1515*S,(y-11)*S,1567*S,(y+11)*S),c,outline=muted,width=S)
    txt(1586,y,s,19)
line((1515,652),(1567,652),'#233c8b',4)
txt(1586,652,'Public grade break',19)
txt(1515,720,'First full runs',26,ink,True)
for i,(label,caption) in enumerate([('14    WestRim','Three Dres plots, two joints'),('17 / 18 / 23 / 16    Deck','Four reed bays, three joints'),('05    Merchant bend','Resolve the withdrawn wall')]):
    y=777+i*92
    txt(1515,y,label,20,ink,True)
    txt(1515,y+34,caption,19,muted)
txt(31,1107,'Numbers identify blocks. The narrow eastern deck uses the four household numbers. Lilac shows lower setback footprints.',20,ink)
txt(31,1148,'Plan and proxy wall bodies only. Level means a shared datum on any measured edge. Neither entry nor navigation is certified.',20,muted)
im.resize((1920,1210),Image.Resampling.LANCZOS).save(out/'district-edges.png')
