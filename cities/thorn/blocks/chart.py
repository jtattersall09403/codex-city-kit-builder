"""Draw the measured plan. Render from the same geometry as the oblique study."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.plotting import plot_polygon
from district import *
def draw():
    d=review()
    fig=plt.figure(figsize=(16,10),facecolor='#14282c')
    ax=fig.add_axes([.02,.095,.96,.776])
    ax.set_facecolor('#254852')
    def fill(p,c,edge='#263534',lw=.6):
        plot_polygon(p,ax=ax,add_points=False,facecolor=c,edgecolor=edge,linewidth=lw)
    def route(points,c,w=1):
        ax.plot(*zip(*points),color=c,lw=w,solid_capstyle='round')
    def label(x,y,text,sz=9,c='#fff3d4',back='#1a2b2e'):
        ax.text(x,y,text,ha='center',va='center',size=sz,color=c,weight='medium',
                bbox=dict(fc=back,ec='none',pad=2.5,alpha=.88))
    fill(COAST,'#5f715d','#a5a079',1.3)
    fields=json.loads((ROOT.parent/'fields/network.json').read_text())
    for p in fields['plots']:
        fill(box(*p['bounds']),'#8b8d57','#b7b378')
    for p in fields['paths']:
        route(p['xy'],'#c2b58c',1.6)
    route([(-225,-35),(-220,-35),(-209,-46),(-176,-53),GATES['West']],'#e3ca9b',3.6)
    colors=dict(civic='#b77755',dres='#cd9e70',tile='#ac6040',timber='#915d49',reed='#a2975a',
                imperial='#857874',velothi='#539390')
    fill(shape(d['wall']),'#ead9ae','#372d28',.95)
    for name,v in d['spaces'].items():
        fill(shape(v['footprint']),'#e1cca4' if name in ('Market','Hearing','Cistern','WeighYard','ShrineCourt') else '#bdad91','#94826a',.2)
    for name,v in d['plots'].items():
        g=shape(v['footprint'])
        fill(g,colors[v['style']])
        inside=g.buffer(-.7)
        if not inside.is_empty:fill(inside,colors[v['style']],'#533f35',.36)
    for p in d['outer_reserves'].values():fill(shape(p),'#bf9163')
    for x,y in list(CITY.exterior.coords)[:-1]:fill(Point(x,y).buffer(2.17,quad_segs=2),'#e7d0a1')
    for k,(x,y) in GATES.items():
        fill(Point(x,y).buffer(3,quad_segs=2),'#502932','#f9dab0',1.4)
    for y in d['ClaimsStair']['flight_start_north']:
        for i in range(24):route([(-65,y+i*.325),(-57,y+i*.325)],'#675044',.49)
    for i in [7.6,5.6,3.2]:fill(Point(*HIST).buffer(i),'#405440','#a1b77a')
    for x,y,r in [(-102,-113,3.1),(-33,-55,5.9)]:fill(Point(x,y).buffer(r),'#477674','#fcdfaa',1.7)
    fill(Point(-67,-113).buffer(2.65),'#684039','#e79577')
    fill(shape(d['CardruhnStall']['reserve']),'#813d3b')
    route([(-135,-97),(-120,-102),(-109,-108),(-104,-112)],'#386464',1.3)
    for x,y,n in [(-61,-46,'Palace'),(-61,-56,'Hearings'),(-123,-68,'Old keep'),(-98,-68,'Nine'),
                   (-31,-32,'St Roris'),(-135,-98,'Forge'),(-103,-119,'Cistern'),(-84,-119,'Merchants'),
                   (-64,-106,'Grain market'),(-76,-96,'Stone hall'),(-52,-95,'Cardruhn'),
                   (-32,-64,'Pool'),(-28,-95,'Weigh'),(45,-45,'Ulvarys'),(45,-63,'Hides'),
                   (48,-80,'Tavern'),(12,-94,'Bridge'),(-51,-65,'Riana'),(-73,-65,'Vicecanons'),
                   (-181,-104,'Hist'),(-168,-51,'West gate'),(-178,-42,'↖  Thornmoth'),
                   (-73,-161,'Coldbrine  ↙'),(12,-61,'INLET'),(71,-40,'Quest berth'),(70,-102,'Boatman')]:
        label(x,y,n,8.6)
    label(-185,-22,'↑  N',12)
    route([(2,-145),(42,-145)],'#f5e8c6',1.7)
    for x in (2,22,42):route([(x,-146.3),(x,-143.7)],'#f5e8c6',1.3)
    label(22,-151,'40 metres',9)
    ax.set(aspect='equal',xlim=(-196,84),ylim=(-166,-12),xticks=[],yticks=[])
    fig.text(.058,.934,'THORN     /     THE STEPPED CITY',size=23,color='#fff0cb')
    fig.text(.058,.898,'WORKING PLAN     •     155 m across the mainland    /    16.8 m ascent    /    45 blocks    /    51 named public spaces',size=12,color='#c1d1c0')
    for i,(name,c) in enumerate(colors.items()):
        fig.text(.06+.131*i,.045,'  '+name.capitalize()+'  ',color='white',fontsize=12,bbox=dict(facecolor=c,edgecolor='none'))
    fig.savefig(ROOT/'district.png',dpi=110)
    plt.close(fig)
if __name__=='__main__':draw()
