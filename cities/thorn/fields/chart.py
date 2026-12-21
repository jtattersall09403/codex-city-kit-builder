"""Draw the source network in measured Thorn coordinates."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shapely import box, get_parts
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blocks.district import CITY, GATES
from fields.network import HERE, draw_up, measure, survey, GATE


def plot():
    d=measure(draw_up())
    _,land=survey()
    paper='#202327'
    chalk='#ede7d7'
    scale=2
    image=Image.new('RGB',(1200*scale,976*scale),paper)
    pen=ImageDraw.Draw(image)
    def loc(x,y,*rest):
        return (int((x+248)*5*scale), int((-y-83)*5*scale))
    def title(x,y,words,sz=18,fill=chalk,anchor='la'):
        pen.text((x*scale,y*scale),words,font=ImageFont.truetype('DejaVuSans.ttf',sz*scale),
                 fill=fill,anchor=anchor)
    def note(x,y,text,sz=16,fill=chalk):
        a,b=loc(x,y)
        title(a/scale,b/scale,text,sz,fill,'mm')
    def line(points,fill,width):
        pen.line([loc(*p) for p in points],fill,width=int(width*scale),joint='curve')
    def dot(point,r,colour):
        x,y=loc(*point)
        r=r*scale
        pen.ellipse((x-r,y-r,x+r,y+r),fill=colour)
    pen.rectangle((0,90*scale,1200*scale,895*scale),fill='#213e4c')
    for polygon in get_parts(land.intersection(box(-248,-262,-8,-101))):
        pen.polygon([loc(*p) for p in polygon.exterior.coords],fill='#373d34')
    title(34,13,'THORN    /    The saltrice commons',30)
    title(36,56,f"Proposed irrigation and farm access     •     {len(d['plots'])} basins     •     {d['area']:,.0f} m² planted     •     north up",18)
    if tuple(GATES['Coldbrine']) != GATE:
        raise ValueError('Mismatched Coldbrine gate')
    visible = box(-248,-262,-8,-101)
    for piece in get_parts(CITY.intersection(visible)):
        pen.polygon([loc(*p) for p in piece.exterior.coords],fill='#534940')
    for stretch in get_parts(CITY.boundary.intersection(visible)):
        line(stretch.coords,'#91887b',6)
    note(-63,-115,'THORN',24)
    gx,gy = GATE
    note(gx,gy+15,'South gate',16)
    line([(gx,gy+11),(gx,gy+2.4)],chalk,1.4)
    note(-123,-253,'To Coldbrine')
    note(-219,-129,'Intake')
    note(-192,-112,'Western lift  /  5.44 m',17)
    for p in d['plots']:
        x0,y0,x1,y1=p['bounds']
        pen.rectangle((*loc(x0,y1),*loc(x1,y0)),fill='#626737' if p['id'][0] in 'WE' else '#77713c')
        for i in range(y0+1,y1,2):
            line([(x0+.6,i),(x1-.6,i)],'#838251',1)
        note((x0+x1)/2,y0+8,p['id'],18)
        if 'harvest' in p:
            dot(p['harvest'],6,'#ffd075')
    for p in d['paths']:
        line(p['xy'],'#cdbca1',p['width']*5)
    dot(GATE,7,'#cdbca1')
    for e in d['water']:
        if e['kind']!='pond':
            line(e['xyz'],'#78cbd1',e['width']*5)
    for c in d['crossings']:
        dot(c['xy'],3.2,'#202327')
    dot((-203,-140),7,'#c97453')
    dot((-136,-140),7,'#c97453')
    note(-221,-194,'West sill')
    note(-25,-205,'East sill')
    line([(-236,-251),(-216,-251)],chalk,3)
    for x in [-236,-216]:
        line([(x,-250),(x,-252)],chalk,2)
    note(-226,-247,'20 m')
    for x,name,colour in [(36,'Farm route','#cdbca1'),(240,'Water','#78cbd1'),
                          (400,'Lift / header','#c97453'),(621,'Harvest','#ffd075'),(808,'Crossing','#111111')]:
        pen.rectangle((x*scale,925*scale,(x+18)*scale,943*scale),fill=colour)
        title(x+28,923,name)
    title(1170,935,'DRAFT  02',16,'#cabfb0','rm')
    image.resize((1200,976),Image.Resampling.LANCZOS).save(HERE/'network.png')


if __name__=='__main__':
    plot()
