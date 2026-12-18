"""Dimensioned layout diagram for the Saffron Hook test. Draw only the original survey inputs."""
import json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path

def draw():
    if any(Path.cwd().iterdir()):raise FileExistsError("Choose an empty controls directory")
    im=Image.new('RGB',(960,960),'#faf5e8')
    d=ImageDraw.Draw(im)
    def xy(x,y):return (round((x+24)*20),round((36-y)*20))
    def mark(t,x,y,c='#273440',size=19):
     d.text(xy(x,y),t,c,font=ImageFont.load_default(size=size),anchor='mm')
    def rect(x,y,X,Y,c):
     d.rectangle([xy(x,Y),xy(X,y)],c,outline='#48494f',width=2)
    for x in range(-23,24):
     d.line((xy(x,-12),xy(x,36)),fill='#ebe4d8')
    for y in range(-11,36):
     d.line((xy(-24,y),xy(24,y)),fill='#ebe4d8')
    mark('SAFFRON HOOK',-10.5,31,size=35)
    mark('Street axes and occupied corner',-10.5,29)
    mark('Datum  +2.125 m',-10.5,27)
    d.line([xy(20,33),xy(20,35)],fill='#273440',width=3)
    mark('N',20,32.2)
    for i in range(5):rect(-19+2*i,22,-17+2*i,22.4,'#273440' if i%2==0 else '#ffffff')
    mark('0',-19,21.2);mark('10 m',-9,21.2)
    def box(x,y,X,Y,t,m):rect(x,y,X,Y,m);mark(t,(x+X)/2,(y+Y)/2)
    box(-16.9,-2.42,-7.3,3.98,'Dyer','#dbac76')
    box(-7.3,-2.42,2.3,3.98,'Ledger','#c09474')
    box(8.02,9.7,14.42,19.3,'Keeper','#ced5cc')
    box(8.02,19.3,14.42,28.9,'Loom','#c09474')
    d.polygon([xy(*p)for p in [(2.3,-2.42),(14.42,9.7),(8.02,9.7),(2.3,3.98)]],fill='#ffe39d',outline='#273440',width=2)
    d.line([xy(11.6,.4),xy(4.7,7.3)],fill='#865731',width=4)
    mark('Dye Pass',3.1,8.2)
    rect(-18,-10.2,22.2,-3.8,'#c5d6da');rect(15.8,-10.2,22.2,30,'#c5d6da')
    d.line([xy(-18,-7),xy(19,-7),xy(19,30)],fill='#436979',width=3)
    mark('Market   37 m',-4,-5.63);mark('Mill',19,31)
    for x,y in [(-18,-7),(19,-7),(19,30)]:
     a,b=xy(x,y);d.ellipse((a-5,b-5,a+5,b+5),'#7b4228')
    im.save('layout.png')
    def baseline(a,b,holdout=False):return dict(a=xy(*a),b=xy(*b),metres=37,holdout=holdout)
    row=dict(id='Survey',path='layout.png',kind='map',authority='Authored street and frontage control diagram. Schematic plan using the same measured inputs as the authored layout. No reference to build geometry.',northUp=True,controls=[baseline((-18,-7),(19,-7)),baseline((19,-7),(19,30),True)],anchors=[dict(id=k,pixel=xy(*p),metres=p,holdout=k!='West') for k,p in [('West',(-18,-7)),('Corner',(19,-7)),('North',(19,30))]],panels=[dict(id='Passage',rect=[440,478,364,348])])
    Path('references.json').write_text(json.dumps(dict(name='SaffronHook',brief=Path(__file__).resolve().parents[1].joinpath('examples/saffron-hook.md').read_text(),sources=[row]),indent=2)+'\n')

if __name__=='__main__':draw()
