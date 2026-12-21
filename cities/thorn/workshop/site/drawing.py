"""Survey drawing in the frame used for the reference. All plotted geometry comes from source data."""
from pathlib import Path
from math import cos, sin, pi
import json
from PIL import Image,ImageDraw,ImageFont
import shapely as sh
from shapely.geometry import shape

HERE=Path(__file__).resolve().parents[2]
def plot(file,scale=5):
    p=json.loads((HERE/'plan.json').read_text())
    coast=shape(json.loads((HERE/'terrain/coast.json').read_text())['land'])
    source=json.loads((HERE/'terrain/source.json').read_text())
    plane=Image.new('RGB',(400*scale,320*scale),'#335e68')
    d=ImageDraw.Draw(plane)
    ink='#263a37'
    def xy(x,y):return round((x+240)*scale), round((80-y)*scale)
    def draw(shape,c,edge=None):
        for poly in sh.get_parts(shape):
            if poly.geom_type!='Polygon':continue
            d.polygon([xy(*v) for v in poly.exterior.coords],c,edge,width=2)
            for hole in poly.interiors:d.polygon([xy(*v) for v in hole.coords],'#335e68')
    def line(pts,c,w):d.line([xy(*pt)for pt in pts],c,round(w*scale),joint='curve')
    def rect(x,y,w,h,c):draw(sh.box(x-w/2,y-h/2,x+w/2,y+h/2),c,ink)
    for r,c in [(7,'#497983'),(3,'#74a0a0'),(0,'#c6bc94'),(-3,'#a2a47c')]:
        draw(coast.buffer(r),c)
    for x,y in p['paddies']:
        rect(x,y,24,16,'#ced4a0')
        for j in range(5):rect(x+1,y+j*2.8-5.6,20,2.2,'#75894f')
    draw(sh.Point(*p['hist']).buffer(8),'#345b41',ink)
    for _,(width,pts) in {**p['roads'],'Coldbrine':(3,source['road335'][3:])}.items():
        line(pts,'#92856a',width+2.76)
        line(pts,'#e9d5ae',width)
    x,y=p['fort']['x'],p['fort']['y']
    r=p['fort']['side']/2
    for i in [-1,1]:
        rect(x+i*r,y+(r+3.3)/2,1.8,r-3.3,'#909696')
        rect(x+i*r,y-(r+3.3)/2,1.8,r-3.3,'#909696')
        rect(x+i*(r+2)/2,y+r,r-2,1.8,'#909696')
        for j in [-1,1]:rect(x+i*r,y+j*r,4.5,4.5,'#737b80')
    rect(x,y-r,r*2,1.8,'#909696')
    rect(x,y+28.5,3.1,18,'#896441')
    rect(x,y+39.6,8,2.7,'#422f26')
    x,y=p['quay']
    rect(x-2.4,y,4.8,62.4,'#d7c8a9')
    for j,size in [(12,19),(-12,12)]:
        line([(x,y+j),(x+18,y+j)],'#805636',2.4)
        draw(sh.Point(x+22,y+j).buffer(size/2).intersection(sh.box(x+18,y+j-size,x+26,y+j+size)),'#5c3b2b',ink)
    rect(16,-76,48,6.4,'#ede1c9')
    line(p['curtain']+[p['curtain'][0]],ink,3.3)
    line(p['curtain']+[p['curtain'][0]],'#eaddc0',2.5)
    for i,(x,y) in enumerate(p['curtain']):
        rect(x,y,5.8,5.8,'#f9ecd5' if i in p['gates'].values() else '#867768')
    colours={'imperial':'#a34e39','reed':'#c39958','dres':'#515767','palace':'#373c52','temple':'#624259'}
    for b in p['buildings']:
        w,h=b['w']*1.6,b['d']*1.6
        c,s=cos(b['a']),sin(b['a'])
        def at(x,y):return (b['x']+x*c-y*s,b['y']+x*s+y*c)
        draw(sh.Polygon([at(u,v) for u,v in [(-w,-h),(w,-h),(w,h),(-w,h)]]),colours[b['style']],ink)
        line([at(-w,0),at(w,0)],ink,.4)
        line([at(-1,-h),at(1,-h)],'#fff4d4',1.2)
    for x,y,a in p['stations'].values():rect(x,y,2.8,1.8,'#a54a32')
    plane.save(file)

if __name__=='__main__':plot(HERE/'study.png')
