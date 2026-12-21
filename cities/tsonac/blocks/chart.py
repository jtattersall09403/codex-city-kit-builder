"""Render concept diagrams from the measured allocation. Requires Matplotlib."""
import json
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import shape, box
from district import public_floor

ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'district.json').read_text())
ink='#1d3736'; paper='#fbf8ee'; green='#346456'; muted='#6f7a68'; red='#9e482e'
fig=plt.figure(figsize=(16,11.6),facecolor=paper)
ax=fig.add_axes([.025,.1,.705,.787],aspect='equal')
ax.set(xlim=(-61,62),ylim=(-50,53))
ax.set_facecolor('#d8e0c9')
ax.set_xticks(range(-50,60,10));ax.set_yticks(range(-40,50,10))
ax.tick_params(labelsize=8,colors=muted,length=0,pad=6)
for a in ax.spines.values():a.set_visible(False)
for x in range(-50,60,10):ax.axvline(x,lw=.3,color=muted,alpha=.4)
for y in range(-40,50,10):ax.axhline(y,lw=.3,color=muted,alpha=.4)
def label(x,y,msg,color=ink,size=8,angle=0,w='bold'):
    ax.text(x,y,msg,color=color,fontsize=size,weight=w,rotation=angle,va='center',ha='center',zorder=8)
def fill(g,c,edge='none',width=.5,**kw):
    ax.fill(*g.exterior.xy,fc=c,edgecolor=edge,lw=width,**kw)
    for h in g.interiors:ax.fill(*h.xy,fc=paper,ec=edge,lw=width)
ax.fill([35,50,50,38,21,17,64,64],[23,23,-22,-35,-44,-50,-50,38],fc='#89b9b5',ec='none')
for k,v in D['outer_reserves'].items():
    g=shape(v);fill(g,'#bde0d6',ink,.75,ls='--')
    label(g.centroid.x,g.centroid.y,'RAFT' if 'Raft' in k else 'STONE',ink,7,90)
label(59,0,'I N L E T    T O    T H O R N',ink,8,90)
fill(shape(D['city']),paper,ink,1)
spaces={k:shape(v['footprint']) for k,v in D['spaces'].items()}
for k,v in spaces.items():
    fill(v,'#dae2c3' if k in ('RainGarden','BankApron') else '#f6eddc','#c1b89f',.45)
core=public_floor(spaces).buffer(-1)
fill(core,'#fcf9ed')
for k,v in D['plots'].items():
    fill(shape(v['footprint']),['#b95536','#54786e','#427986','#427986','#54786e',
         '#ae7435','#ae7435','#ae7435','#54786e'][v['block']-1],ink,1.05)
for j in range(1,6):
    fill(box(-49+2*j,-29+2*j,-17-2*j,3-2*j),'none','#f4c9a2',.75)
for y in [-24,-7]:
    fill(box(-27,y,-17,y+5),'#c3764e','#f4c9a2',.5)
    for x in range(-26,-17):ax.plot([x,x],[y,y+5],c='#efc4a0',lw=.5)
for k,v in D['links'].items():
    fill(shape(v['footprint']),'#e7d9ae',ink,.9,hatch='////')
for x,y,r in D['rings'].values():
    for i in [0,.6,1.2]:
        ax.add_patch(plt.Circle((x,y),r-i,ec=ink,fc=('#4e7754' if not x else '#856046') if i>1 else '#e1d5b8',lw=.6))
label(0,0,'HIST',paper,9);label(34,0,'ROOT',paper,7)
loc={1:(-34,-13),2:(-43,4.5),5:(-34.5,27),7:(-25,13),9:(-5,16),10:(12,16.5),13:(-19,41),
     16:(27,34),17:(40,29),18:(29.3,22),19:(35.3,21.6),20:(34,10),22:(24,9.7),24:(21,-18),25:(34,-22),
     26:(18,-28),27:(-37,-35),28:(-22,-36)}
for i,(k,v) in enumerate(D['plots'].items(),1):
    g=shape(v['footprint'])
    x,y=loc.get(i,g.representative_point().coords[0])
    assert g.covers(__import__('shapely').Point(x,y)),(i,k)
    if 'door' in v:
        u,t=v['door']['xy'];a,b=v['door']['normal']
        ax.plot([u,u+a*1.35],[t,t+b*1.35],lw=1.1,color=ink,zorder=6)
        ax.scatter([u],[t],facecolor=paper,edgecolor=ink,s=17,zorder=7)
    label(x,y,f'{i:02}',paper,9)
for x,y,t,a in [(-39,8,'Council walk',0),(-39,19,'Petitions',0),(-7.5,23,'Stone',0),(-9,33.5,'Roof walk',7),
                 (-29,16,'',0),(2.5,-27.95,'Pass',0),(-5,-28,'Dreams',0),(26,-25.6,'Resin',0),
                 (-2,-9,'Hist Square',0),(9,-21,'Thorn',90),(21,-5.3,'Market stair',0),(45,11,'Cargo',90),
                 (45,-4,'Raft quay',90),(38,-26,'Bank walk',51),(22,14.4,'Water stair',18),
                 (-51,-10,'Temple back',90),(-21,19,'West Way',51),(13,22,'Hearth',0)]:
    label(x,y,t,ink,7.5,a)
label(-31,50.4,'TSELAN   ↓',green,9);label(12,-47,'↑   THORN',green,9)
label(-56,44,'N',ink,11)
ax.annotate('',xy=(-56,41),xytext=(-56,32),arrowprops=dict(arrowstyle='-|>',color=ink,lw=1.6))
ax.plot([-57,-37],[-45,-45],color=ink,lw=2)
for x in [-57,-47,-37]:ax.plot([x,x],[-45.6,-44.4],c=ink,lw=1)
label(-47,-42.5,'20 m',size=9)
def text(x,y,t,size=10,c=ink,w='normal'):
    fig.text(x,y,t,fontsize=size,color=c,weight=w,va='center')
text(.048,.95,'Tsonac',29,ink,'bold')
text(.19,.948,'STONE-SLEEPERS     /     ARNESIAN JUNGLE     /     4E 201',12,red,'bold')
text(.048,.909,'Proposed street and terrace allocation     •     East and north in metres     •     Origin at the sleeping Hist',12)
text(.745,.865,'JOINED FRONTAGES',14,ink,'bold')
labels=['Xanmeer and summit','Pyramid skirt','Listening room','Tree-Minders’ Hall','High watch','West elder','East elder',
        'Quarrymen’s house','West mason','Gam-Meesh’s forge','East mason','Gam-Meesh’s home','Quarry bunks','Hearth row',
        'Hunters’ house','Smokehouse','Raft store','Cart store','Wheelwright','Carvers’ yard','Quay House','Caravan House',
        'Sap-seller','Lower market','Apothecary stores','Fruit arcade return','Carvers’ homes','Dream lodgings','Market homes','Low watch']
for i,name in enumerate(labels,1):
    y=.827-(i-1)*.0237
    text(.745,y,f'{i:02}',9,red,'bold');text(.775,y,name,10.6)
text(.048,.049,'○   Door and landing',10,ink,'bold');text(.205,.049,'////   Upper link',10,ink,'bold')
text(.326,.049,'Pale routes reserve a 2 m passage. Heights, shore fit and in-game travel await testing.',10)
fig.savefig(ROOT/'district.png',dpi=125)
