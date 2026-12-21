"""Draw corrected city and regional blueprints directly from measured plan."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.plotting import plot_polygon
from district import *


def draw(regional=False):
    d=review()
    fig=plt.figure(figsize=(16,10),facecolor='#18292c')
    ax=fig.add_axes([.02,.12,.96,.75])
    ax.set_facecolor('#254852')
    def fill(p,c,edge='#263534',lw=.6,**kwargs):
        plot_polygon(p,ax=ax,add_points=False,facecolor=c,edgecolor=edge,linewidth=lw,**kwargs)
    def route(points,c,w=1,**kwargs):
        ax.plot(*zip(*points),color=c,lw=w,solid_capstyle='round',**kwargs)
    def label(x,y,text,sz=9,c='#fff3d4',back='#1a2b2e'):
        ax.text(x,y,text,ha='center',va='center',size=sz,color=c,weight='medium',
            bbox=dict(fc=back,ec='none',pad=2.1,alpha=.91))
    fill(COAST,'#63725c','#a5a079',1.2)
    fields=json.loads((ROOT.parent/'fields/network.json').read_text())
    for p in fields['plots']:
        fill(box(*p['bounds']),'#8b8d57','#b7b378')
    for p in fields['paths']:
        route(p['xy'],'#c2b58c',1.35)
    for w in fields['water']:
        route([p[:2] for p in w['xyz']],'#4e9590',.65)
    fort=d['composition']['fort']
    route(fort['tollRoad'],'#e3ca9b',3.6)
    fill(shape(fort['plateau']),'#79755b','#bbac8b')
    fill(shape(fort['footprint']),'#887773','#e4d6b8',1.8)
    # Measured 40m footprint; individual fort compounds remain under own review.
    for x in (-265,-225):
        for y in (-55,-15):
            fill(box(x-1.8,y-1.8,x+1.8,y+1.8),'#d3c6a9','#736052',.8)
    for k in ('east','west'):
        fill(Point(*fort[k]).buffer(2.2,quad_segs=2),'#633c37')
    route([(-225,-22),(-199,-22)],'#dcc7a2',2)
    colors=dict(civic='#b77755',dres='#c89c75',tile='#a6614b',timber='#925e4c',reed='#a59b64',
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
    water=d['waterfront']
    fill(shape(water['walk']),'#be9a68','#e4d3aa',.65)
    for row in water['dwellings'].values():fill(shape(row['footprint']),colors['reed'],'#3a2d29',.65)
    for x,y in list(CITY.exterior.coords)[:-1]:fill(Point(x,y).buffer(1.85,quad_segs=2),'#e7d0a1')
    for k,(x,y) in GATES.items():fill(Point(x,y).buffer(2.7,quad_segs=2),'#502932','#f9dab0',1.1)
    for y in d['ClaimsStair']['flight_start_north']:
        for i in range(24):route([(-65,y+i*.325),(-57,y+i*.325)],'#675044',.45)
    for i in [7.,5.6,3.2]:fill(Point(*HIST).buffer(i),'#405440','#a1b77a')
    for x,y,r in [(-102,-113,3.1),(-33,-55,5.9)]:fill(Point(x,y).buffer(r),'#477674','#fcdfaa',1.3)
    fill(shape(d['composition']['marketStele']['footprint']),'#684039','#e79577')
    fill(shape(d['CardruhnStall']['reserve']),'#813d3b')
    route([(-135,-97),(-120,-102),(-109,-108),(-104,-112)],'#386464',1.2)
    p=d['composition']['palace']
    for i,row in enumerate(p['tiers'][1:],1):fill(shape(row['footprint']),['#bc8865','#d4ae83','#efd4a8'][i],'#554037',.7)
    for row in p['pylons']:fill(shape(row['footprint']),'#f1e2b8','#78442d',.8)
    for row in d['composition']['shrine']['crowns']:fill(shape(row['footprint']),'#c59346' if row['cap']=='gold dome' else '#466c9b','#e8d3aa',.7)
    h=d['composition']['waterfrontHall']
    fill(shape(h['parcelCourt']),'#d0b58d','#b49d73',.4)
    fill(shape(h['occupiedAnnex']),'#955f4c','#e4b98d',.7)
    fill(shape(h['footprint']),'#755447','#e9c59d',1)
    fill(shape(h['approach']),'none','#8ebeb0',.55,hatch='..')
    for p in h['courtFittings'].values():fill(shape(p),'#826d4e','#e4be83',.6)
    fill(shape(h['balanceApproach']),'none','#8ebeb0',.55,hatch='..')

    # Show the actual measured sample separately from final occupied plots.
    trial=d['composition']['merchantTrial']
    fill(shape(trial['footprint']),'none','#9e5290',.7,hatch='//',alpha=.75)
    fill(Point(*trial['eye']).buffer(.68),'#f2d5a2','#59284f',.65)
    route([trial['eye'],[-61,-98.5]],'#e2a8d7',1,linestyle='--')
    route([trial['eye'],[-66,-52]],'#e2a8d7',1,linestyle=':')
    if regional:
        label(-245,-64,'FORT THORNMOTH • +10.286 m',10)
        label(-213,-50,'Toll road',8)
        label(-196,-18,'Jetty approach',8)
        label(-73,-164,'Coldbrine road',9)
        label(-116,-199,'Saltrice fields & bunds',9)
        label(-179,-105,'Hist',9)
        label(-73,-46,'Palace terraces',9)
        label(-31,-64,'Velothi',8)
        label(-113,-72,'Old keep',8)
        label(-70,-116,'Market',8)
        label(-23,-76,'Waterward hall',8)
        label(50,-54,'Ulvarys',8)
        label(12,-101,'Bridge',8)
        label(-279,13,'↑ N',12)
        route([(5,-183),(55,-183)],'#f5e8c6',1.65)
        label(30,-190,'50 metres',8)
        ax.set(xlim=(-284,87),ylim=(-223,17),aspect='equal',xticks=[],yticks=[])
        title='THORN + FORT THORNMOTH / REGIONAL PLAN'
        subtitle='Measured dry shore • 69.84 m exterior toll road • 20 fields • independent hill fort • north up'
    else:
        labels={'ThornPalace':'Palace','OldKeepReturn1':'Old keep','Nine':'Nine','SaintRorisReturn1':'Blue crowns',
              'SaintRoris':'Gold dome','MerchantHall':'Merchant hall*','StoneMarket':'Stone hall','ResinShop':'Apothecary','Ulvarys':'Ulvarys',
              'HideStore':'Hides','DockTavern':'Tavern','Vicecanons':'Vicecanons','Riana':'Riana','WestForge':'Forge','Cardruhn':'Cardruhn'}
        for k,t in labels.items():
            q=shape(d['plots'][k]['footprint']);x,y=q.representative_point().coords[0]
            if k=='ThornPalace':y-=2.2
            if k=='StoneMarket':x,y=-21.6,-76
            if k=='ResinShop':x,y=-47,-137
            label(x,y,t,8.5)
        for x,y,t in [(-61,-56,'Hearing'),(-57.5,-117.5,'Flowering stele'),(-103,-118,'Cistern'),(-31,-60,'Ritual pool'),
                      (-28,-95,'Weigh yard'),(12,-94,'Bridge'),(-181,-105,'Hist'),(-168,-51,'West gate'),
                      (-174,-42,'↖ Thornmoth'),(-74,-159,'Coldbrine ↓'),(12,-65,'INLET'),(70,-40,'Quest berth'),
                      (70,-102,'Boatman'),(-2,-74,'Reed row'),(-91,-105,'Trial*')]:label(x,y,t,8.4)
        label(-186,-22,'↑ N',12)
        route([(2,-148),(42,-148)],'#f5e8c6',1.65)
        label(22,-154,'40 metres',8)
        ax.set(xlim=(-196,86),ylim=(-166,-12),aspect='equal',xticks=[],yticks=[])
        title='THORN / THE TERRACED BORDER CITY'
        subtitle='Owner-selected overview • 155 m mainland width • 16.8 m ascent • 45 blocks • 255 m² waterfront annex'
    fig.text(.057,.94,title,size=22,color='#fff0cb')
    fig.text(.057,.906,subtitle,size=11.5,color='#c1d1c0')
    fig.text(.057,.083,'* Hatched purple: tested merchant court envelope; exact parcel and grade reconciliation remains open.',size=9,color='#eab9da')
    for i,(name,c) in enumerate(colors.items()):
        fig.text(.06+.131*i,.043,'  '+name.capitalize()+'  ',color='white',fontsize=11,bbox=dict(facecolor=c,edgecolor='none'))
    fig.savefig(ROOT/('plan.png' if regional else 'district.png'),dpi=114)
    plt.close(fig)

if __name__=='__main__':
    draw()
    draw(True)
