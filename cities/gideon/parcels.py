"""Inspect actual footprints and entrance intervals at street scale."""
from district import *
import sys
site=json.load(open('survey/district.json'))
def plot(path):
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="932" viewBox="-95 -78 190 152"><rect x="-95" y="-78" width="190" height="152" fill="#142b35"/>']
 def pathline(p,fill,color,size=.11):
  def pt(x,y,*_):return '%g,%g'%(x,-y)
  s.append('<polyline points="'+' '.join(pt(*v) for v in p)+f'" fill="{fill}" stroke="{color}" stroke-width="{size}" stroke-linejoin="round"/>')
 pathline(wall+[wall[0]],'#344840','#919080',2.31)
 for i,(x,y) in enumerate(wall):pathline(list(sh.Point(x,y).buffer(3.8 if i not in gates else 6.6).exterior.coords),'#8f8779','#afa594')
 for k,line in site['roads'].items():
  pathline(line,'none','#617472',width(k)+1.99)
  pathline(line,'none','#b1ad9e',width(k))
 pathline(list(sh.Point(-43,-40).buffer(14.39).exterior.coords),'#8a6552','#b89c74')
 for w in json.load(open('survey/blocks.json'))['wings']:
  pts=w['footprint']
  pathline(pts+[pts[0]],'#4d9088' if w['passage'] else '#b48857','#ebc994',.131)
 for i,h in enumerate(site['homes']):
  if i>=42 and 'bays' not in h:continue
  x,y,z=h['centre'];n,d=h['bays'];a=h['yaw']
  if abs(x)>88 or abs(y)>71:continue
  p=rect(x,y,n*3.2,d*3.2,a)
  pathline(list(p.exterior.coords),'#986342' if i<12 else '#be7753' if i<42 else '#df9d4b','#e9ad77',.21)
  for X,Y,Z,b in h.get('doors',[]):pathline([(X,Y),point(X,Y,b,0,-1.56)],'none','#f4e388',.55)
  s.append(f'<text x="{x}" y="{-y+.71}" font-size="2.07" font-weight="bold" font-family="DejaVu Sans" text-anchor="middle" fill="white">{i}</text>')
 s.append('</svg>');Path(path).write_text(''.join(s))
if __name__=='__main__':plot(sys.argv[1])
