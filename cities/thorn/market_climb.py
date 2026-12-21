"""Sight and walking trial. First riser and landings at the four relief datums.

In sample coordinates -X climbs north. ENH = (-61+y,-110.5-x,2.4+z).
Only the stair is registered. Facades and the upper gate pair are test loads.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import pi
from functools import partial
import os
import json
import roomkit, roomcheck, thorn_lens
import settled_flags, processional
from market_sample import section, MATS, HERE, OUT


def terrace(f):
    # A retaining test load at the upper landing. It continues through both portals.
    f.box('ochre',0,4,-1.68,17.2,8,3.03,0,True)
    # Split paving at the built-in sills of the 4.8 m deep gates.
    for x,y,w,d in [(0,.675,17.2,1.35),(0,7.075,17.2,1.85),
                    (0,3.75,6.22,4.8),(-7.465,3.75,2.27,4.8),(7.465,3.75,2.27,4.8)]:
        with f.at(x,y):
            settled_flags.floor(f,w,d,.18,joined=True,pitch=(1.32,.97),stone='patina')
    for side in (-1,1):
        for lift,width in ((-.51,3.7),(-1.07,3.54),(-1.63,3.52)):
            f.box('oldstone',side*6.7,-.08,lift,width,.32,.53,.022)


def cheek(f, *, height):
    """Proof section of the rising bank. Upper shell and occupied rooms are separate."""
    # One 9.4m run. A 1.6 m return at the landing and a high battered toe
    # under the next parapet. Stop flush at the inside face of the stair kerb.
    h=height
    f.hit(0,4.7,-2.075,6.4,9.4,4.45)
    f.box('oldstone',0,4.7,-2.12,6.4,9.4,4.48)
    f.box('patina',0,4.7,.115,6.4,9.4,.16,.013)
    for z,width in [(-3.87,6.47),(-3.56,6.429),(-.52,6.462),(-.165,6.53)]:
        f.box('basalt',0,.018,z,width,.36,.219,.022)
    # A recessed blind face, with pierced light slits represented by dark reveals.
    f.loft('ochre',[[(-w,y,z),(w,y,z),(w,9.4,z),(-w,9.4,z)]
                     for z,y,w in [(.17,0,3.18),(h,.076*h,3.02)]])
    f.hit(0,4.7+.035*h,h/2,6.14,9.4-.07*h,h)
    for x in (-2.25,-1.6,-.95,.95,1.6,2.25):
        f.slab('shadow',[(x-.145,h-1.21),(x+.145,h-1.21),(x,h-.688)],
               .076*(h-1.21),.083)
    for z,m,w in [(h-.32,'madder',6.14),(h-.14,'bronze',6.15),(h+.029,'oldstone',6.26)]:
        d=9.48-.076*h
        f.box(m,0,9.4-d/2,z,w,d,.176,.012)
    for side in (-1,1):
        f.beam('patina',(2.9*side,-.119,-.09),(2.89*side,.076*h-.089,h-.46),.326,.277,.019)


def ascent():
    import civic_stair, dres_crown
    lib,rows=section()
    lib.update(CivicFlight=civic_stair.flight,CivicLanding=civic_stair.landing,
               DresCrown=dres_crown.crown, UpperApron=terrace, Beacon=processional.beacon)
    def add(name,x,y,z):
        rows.append([name,-12-y,x,z,pi/2,'Dres palace stair',1,1,1])
    for i in range(4):
        add('CivicFlight',0,9.4*i,4.2*i)
        if i<3:
            add('CivicLanding',0,9.4*i+7.8,4.2*(i+1))
    # Different heights on the two sides of the same landing; these sections
    # test the retaining profile, not the occupancy or final parcel boundaries.
    for key,height in [('LowCheek',2.64),('HighCheek',4.56)]:
        lib[key]=partial(cheek,height=height)
    for i in range(4):
        for side in (-1,1):
            key='HighCheek' if (i+int(side>0))%3==0 else 'LowCheek'
            add(key,side*7.94,i*9.4-1.6,4.2*(i+1))
    add('UpperApron',0,36,16.8)
    for side in (-1,1):
        add('DresCrown',side*4.72,37.35,16.8)
        add('Beacon',side*2.49,-.79,0)
    return lib,rows


def validate(atlas,model,tmp):
    token,build=roomcheck.recast(tmp)
    driver=build
    stations={'arrival':[8,0,0], 'hall':[0,-7.5,0], 'stall':[6.4,-2.55,0],
              'shop':[0,2.32,0], 'summit':[-49,0,16.8]}
    line=[[8,0,0]]
    for i in range(4):
        foot=-12-9.4*i
        line.extend([[foot,0,4.2*i],[foot-7.8,0,4.2*(i+1)]])
    line.append(stations['summit'])
    lines={'climb':line,'hall':[[0,2.32,0],[0,-7.5,0]]}
    for sign in (-1,1):
        target=[-55,4.72*sign,16.8]
        stations['portal'+str(sign)]=target
        lines['portal'+str(sign)]=[[-48.7,4.72*sign,16.8],target]
    checks={'recast':token,'stations':stations,'lines':lines}
    for mode in ('render','collision'):
        tri=roomcheck.geometry(atlas,model,mode)
        r=roomcheck.validate(tri,driver,4,stations,lines,'MarketClimb')
        print(mode,r['spans'],r['issues'],flush=True)
        checks[mode]=r
        # Preserve the original coarser test as a regression witness.
        first=roomcheck.validate(tri,driver,3,stations,lines,'MarketClimb')
        checks[mode+'Scale3']={k:first[k] for k in ('ok','issues','corridors','direct')}
        print('scale 3',first['issues'],flush=True)
    return checks


def main():
    os.environ['SOIL_PLAN']=str(HERE/'soil.json')
    os.environ['KIT_PROFILE']='game'
    OUT.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        temp=Path(tmp)
        lib,rows=ascent()
        model,counts=roomkit.bake(temp,lib,rows,json.loads((MATS/'index.json').read_text()),interior=False)
        atlas=temp/'atlas'
        receipt=dict(layout=rows,triangles=counts,walk=validate(atlas,model,temp))
        reports=OUT/'ascent.json'
        reports.write_text(json.dumps(receipt,indent=1)+'\n')
        if not all(receipt['walk'][s]['ok'] for s in ('render','collision','renderScale3','collisionScale3')):
            raise ValueError('Investigate failed sweeps in ascent.json')
        for name,view,lod in [('rise',[[4.16,-.21,1.65],[-16,.16,6.42],21],0),
                              ('rise-grey',[[4.16,-.21,1.65],[-16,.16,6.42],21],0),
                              ('return',[[-48.8,.1,18.45],[-16,0,1],26],1)]:
            pic,r=thorn_lens.render(atlas,view,1040,lod,name.endswith("grey"),MATS,4,14.,
                        soiled=True,sun_direction=(.68,.18,.74))
            if r['missing']: raise ValueError(r['missing'])
            path=OUT/(name+'.jpg')
            pic.save(path,quality=95,subsampling=0)
            r['image']=thorn_lens.digest(path)
            receipt[path.name]=r
            print(path.name,flush=True)
        reports.write_text(json.dumps(receipt,indent=1)+'\n')


if __name__=='__main__':
    main()
