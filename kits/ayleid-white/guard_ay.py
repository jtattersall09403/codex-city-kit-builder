"""Armoury bays. A fitted press and a fall of fluted limestone over the drain."""
import numpy as np

import bays
import bloom_ay as bloom
import processional_ay as nave
import roots_ay as roots
import works_ay as W
from stock import BRONZE, WHITE, TRIM, slab
from lite.mesh import Mesh


def column(high=7.5,r=.34,broken=0):
    """Same bearing and collision as the standing or sheared free shaft."""
    m = Mesh()
    if broken:
        m = nave.stump(r,broken,11)
    else:
        # Turn flutes, rolls and scotia from one profile. A separate circular
        # roll can break into disconnected wedges between the raised ribs.
        z,k,depth,tone = np.array([
            (0,1.56,0,.47),(.114,1.56,0,.82),(.156,1.39,0,.91),
            (.18,1.35,0,.62),(.203,1.41,0,.82),(.24,1.42,0,.97),
            (.268,1.25,0,.63),(.356,1.08,0,.92),(.386,1.16,0,.99),
            (.421,1.07,0,.62),(.46,.954,.05,.69),(.531,.91,.12,.97),
            (.84,.891,.12,1.),(1.21,.88,.12,.94),(1.301,.91,.09,.83),
            (1.34,1.01,0,.53),(1.366,1.138,0,.99),(1.401,1.137,0,.82),
            (1.419,1.065,0,.63),(1.48,1.08,0,.81),(1.507,1.16,0,.97),
            (1.542,1.126,0,.8),(1.562,1.018,0,.61),(1.61,.907,.111,.93),
            (2.93,.884,.12,.91),(high-2.,1.02,.12,.96),
            (high-.88,1.18,.11,.83),(high-.75,1.28,0,.61)]).T[:,:,None]
        a = np.linspace(0,2*np.pi,67)[None,:]
        flute = (.5+.5*np.cos(a*11))**1.67
        radius = r*(k+flute*depth)
        p = np.stack(np.broadcast_arrays(radius*np.cos(a),radius*np.sin(a),z),2)
        # Two intermediate stations along each of the capital's chords.
        for i in (1,2):
            p[-1,i::3] = (p[-1,:-1:3]*(3-i)+p[-1,3::3]*i)/3
        uv = np.stack(np.broadcast_arrays(a*r/4,z/4),2)
        shade = tone*(1.-2.58*depth*(1.-flute))
        wet = np.clip(.54+.32*np.sin(13*a+z*3)+.29*np.cos(7*a-z*4)-z*.56,0,1)
        tint = shade[...,None]*(1.-wet[...,None]*[.53,.43,.62])
        nave._pitted(m,WHITE,p,uv,tint,bays.rng("guard feet"),52,.025,True)
        bays.spun(m,(0,0,0),bays.shaft(high,r)[-6:],22)
        bays.capital(m,high,r,22,seed=3)
    m.boxes = W.column(high,r,broken,3).boxes
    return m


def drums(r=.34,seed=2):
    """Follow the rolls and lengths of the free drums. Spalls settle at each break."""
    boxes = W.drums(4,r,seed).boxes
    layout = [(x,y,t,length) for x,y,z,length,w,h,t in boxes]
    m = nave.drums(r,9,seed,layout=layout)
    m.boxes = boxes
    return m


def fittings(w=1.8,h=2.1,d=.52,hand=1):
    """Pinned-on noses and lock drawers. Preserve the first board's entire goods outline."""
    m = Mesh()
    out = (0,1,0)
    for i in (1,2,3):
        z = .16+(h-.36)*i/4
        slab(m,TRIM,-w/2+.13,d-.066,w/2-.13,d+.013,z-.096,z-.003,.014,
             under=True,row=bays.band("knots"))
        for q in (-1,1):
            x = q*(w/2-.07)
            slab(m,WHITE,x-.086,d-.06,x+.086,d+.035,z-.115,z+.025,.016,under=True)
            for t in (-1,1):
                bloom.folio(m,(x,d+.022,z-.105),(x+.055*t,d+.024,z+.018),
                            out,.031,.026,.009,BRONZE.mat,n=5)
        if i==1:
            continue
        # Built-in drawers on the upper boards, with empty sockets opposite.
        for j in (-1,0,1):
            x = hand*j*(w-.32)/3
            half = (w-.32)/6-.012
            rise = (h-.36)/4
            if (j==1 and i==2) or (j==-1 and i==3) or (hand<0 and i==3 and j==0):
                arc = bloom.outline(.178,half-.035,z+rise-.25,.049,n=9)
                bloom.bead(m,arc+[x,0,0],.026,WHITE)
                continue
            top = z+rise*(.54 if j==0 else .72)
            slab(m,TRIM,x-half,.036,x+half,d-.075,z,top,.012,row=bays.band("flutes"))
            slab(m,WHITE,x-half-.008,.04,x+half+.008,d-.047,top,top+.032,.008)
            for q in (-1,1):
                bloom.folio(m,(x,d-.073,z+.054),(x+q*.128,d-.076,top-.024),
                            out,.048,.035,.014,BRONZE.mat,n=6)
            bloom.bead(m,[(x-.06,d-.08,z+.11),(x-.05,d-.012,z+.093),
                          (x+.05,d-.012,z+.093),(x+.06,d-.08,z+.11)],
                       .015,BRONZE.mat,normal=(0,0,1))
    return m


def breach(seed=2):
    """The wall's torn arris and an old root wedged between the beds."""
    m = bays.wall("broken",seed)
    g = bays.rng(f"jammed-{seed}")
    cover = bays.m_cover(m)
    # The original aperture is already cut out. Split off corners of its lip,
    # anchored directly to the vertices at the front of the gallery.
    p = m.merged()[WHITE][0].reshape(-1,3)
    lip = np.unique(p[(p[:,1]==0)&(abs(p[:,0])<1.49)&(p[:,2]>.40)&(p[:,2]<3.4)],axis=0)
    for at in lip:
        s = g.uniform(.067,.174)
        nave._chips(m,g,at-[0,.018,.042],(s,.134,s*1.53),g.uniform(.71,.98),5)
    for j,points in enumerate([
            [(-.19,-.37,2.69),(-.26,.09,2.45),(-.05,.248,2.13),(.28,.19,1.99),
             (.53,.067,1.56),(.52,.188,1.19),(.37,.208,.81),(.48,-.11,.63)],
            [(-.17,-.39,2.53),(-.18,.18,2.33),(-.54,.174,2.1),(-.77,.033,1.87),
             (-.81,.187,1.56),(-.56,.20,1.26),(-.68,.036,.82)]]):
        line = roots._curve(np.asarray(points),34)
        roots._root(cover,line,np.linspace(.134-.038*j,.013,len(line)),9,j,1.54)
        for k in (7,11,16,22):
            t = np.linspace(0,1,13)
            side = line[k]+np.stack([(-1)**(k+j)*.25*t+.055*np.sin(8*t),
                            .14*np.sin(3*t),-.63*t+.024*np.sin(10*t)],1)
            roots._bark(cover,side,.035*(1.-.953*t),5,k,1.44)
            roots._rosette(cover,g,line[k]+[0,.065,0],g.uniform(.16,.32))
    return m


def splinters(r=.34,seed=2):
    m = Mesh()
    g = bays.rng(f"spalled-{seed}")
    for x,y,z,length,w,h,t in W.drums(4,r,seed).boxes:
        for i in range(19):
            s = g.uniform(.064,.127) if i<4 else g.uniform(.013,.064)
            at = [x+length*.5+g.uniform(-.25,.21),y+g.uniform(-.48,.25),0.]
            nave._chips(m,g,at,(s,s*.78,s*.84),g.uniform(.62,.93),5)
    return m


def stair_door():
    """Carry the two jambs down to the steps beneath the projecting moulding."""
    m = bays.wall("door")
    for q in (-1,1):
        a,b = sorted((q*.812,q*1.42))
        slab(m,WHITE,a,-.639,b,-.297,-.317,.002,.012,.79)
    return m
