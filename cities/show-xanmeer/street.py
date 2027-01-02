"""The stair street: a hamlet of the Stone-Sleepers on the steps of a hill above a river. Each roof is the street of the row above, and one spring falls through all of it."""
import math

import numpy as np

import relics
import carved
import fittings
import inside
import outside
import ruins
import paint
from lite import wares, works, water
from place import U, Place, ground, jungle, look, seam
from stones import noise

S = 2*U                                 # a storey: one street over another
Q = 1.25                                # the quay's height over the river
Y1, Y2, Y3 = -8., .8, 9.6               # the fronts of the first and second rows, and of the shrine's court
RIVER = -17.
W = 11*U
WF = (3.2*U, 4.8*U)                      # the slot the water falls through


def land(x, y):
    k = np.interp(y, [RIVER-26, RIVER-1.2, RIVER+.6, Y1-1, Y1+2, Y2-1, Y2+2, Y3+4, Y3+22, Y3+40], [-4.4, -3., .55, .9, 2.2, 3.4, 5.6, 8.0, 11.5, 15.]); P = np.stack([x, y, 0*x], -1); n = .35*noise(P, .4).reshape(np.shape(x))+.06*noise(P, 1.6, 4.).reshape(np.shape(x))
    inn = np.clip((W+1.7-abs(x))/1.5, 0, 1)*np.clip((y-RIVER)/.5, 0, 1)*np.clip((Y3+13.9-y)/1.6, 0, 1); under = np.interp(y, [RIVER, Y1+3*U+.2, Y1+3*U+1.7, Y2+3*U+.2, Y2+3*U+1.7], [Q-.45, Q-.45, Q+S-.45, Q+S-.45, Q+2*S-.45])      # inside the walls the earth lies close under each street
    side = np.clip((abs(x)-W)/6, 0, 1); out = k+n*np.clip(side+.2, 0, 1)+side*np.interp(y, [RIVER, Y1, Y3], [0, .6, 1.2]); return out*(1-inn)+under*inn


def boat():
    m = works.boat(5.2, 1.45, .58, look.WOOD, 'lapped', look.REED, seed=2); return m


def shade(w=3.4, l=2.6, dye='red', seed=1):
    """An awning, its cloth seen from both sides: who sits under it looks up at it."""
    m = works.canopy(w, l, wares.dyes(paint.CLOTHS, 'XanCloth'), dye, look.WOOD, look.REED, 'pole', high=2.55, bury=.02, sag=.46, seed=seed)
    for rows in (m.parts.get('XanCloth', []),):                 # the wind is in it: it bellies between its ties and its edge ripples
        for i_, (P, UV, C, N) in enumerate(rows): P = np.array(P, float); edge = np.clip((np.abs(P[..., 1])-l*.44)/.05, 0, 1); ph = seed*1.7; P[..., 2] += .085*(1-edge)+.030*np.sin(2.9*P[..., 0]+ph)*np.cos(2.3*P[..., 1]+ph)+.022*np.sin(7.3*P[..., 0]+ph)*edge; P[..., 1] += edge*np.clip((2.52-P[..., 2])/.3, 0, 1)*.055*np.sin(9.*P[..., 0]+2*ph); rows[i_] = (P, UV, C*(1+.10*np.sin(9.*P[..., 0]+2*ph)*edge)[..., None] if np.ndim(C) == 3 else C, N)
    for P, UV, C, N in list(m.parts.get('XanCloth', [])): P, UV, C, N = (np.asarray(v).reshape(-1, 3, v.shape[-1])[:, ::-1] for v in (P, UV, C, N)); m.tris('XanCloth', P+N*-.006, UV, C*.72, -N)
    return m


def ladder(h=3.66): return works.ladder(h, look.WOOD, look.REED)


MATS = {'CookEdge': (('mat', -9.5*U, Y2-1.), ('mat-2', -6.1*U, Y2-1.)),
        'RoofEdge': (('mat', -9.1*U, Y1+5.6),)}


def outdoors():
    P = Place('StairStreet', water=0.); u = lambda n: round(n*U, 4); h1, h2 = outside.storey('wave'), outside.storey('eye')
    house = lambda x0, x1, y, z, h, crown, **k: P.put(outside.house, ((x0+x1)/2*U, y+1.5*U, z), 0., w=u(x1-x0), d=u(3), h=h, crown=crown, who='sleeper', **k)
    # the quay, its stair into the water, its paving
    for x, n in ((-11, 4), (-7, 4), (-3, 3), (2.4, 4), (6.4, 4), (10.4, .6)): P.put(outside.quay, (x*U, RIVER, Q), 0., L=u(n), h=3.4, seed=int(x) % 3)
    P.put(outside.flight, (1.2*U, RIVER+.2, 0-0.), 0., w=u(2.0), h=Q, cheeks=.40, who='sleeper', down=2.6)
    P.put(outside.paving,(0,RIVER+.21,Q-.005),0.,w=u(2.4),d=.43,seed=7)
    for i in range(6): P.put(outside.paving, ((-11+i*3.667)*U, RIVER+.6, Q), 0., w=round(3.667*U, 4), d=round(Y1-RIVER-.4, 4), seed=1+i % 4)
    for x, y, a, k in ((-9.6*U, RIVER+5.2, .1, dict(nx=2, ny=1, seed=4)), (-6.0*U+.2, RIVER+5.0, 1.5, dict(nx=2, ny=1, nz=1, seed=5)), (9.4*U, RIVER+5.4, .06, dict(nx=2, ny=2, nz=1, seed=6))): P.put(outside.blocks, (x, y, Q), a, **k)       # cut stone that waits for a boat
    P.put(relics.sledge, (-7.7*U, RIVER+6.6, Q), 1.2)
    for x in (-9.2, -5.6, 5.6, 9.4): P.put(outside.mooring, (x*U, RIVER+.62, Q), x)
    P.put(outside.crane, (-7.6*U, RIVER+2.9, Q), -math.pi/2)
    P.put(boat, (9.7*U, RIVER-1.5, -.10), .25, dry=True); P.put(boat, (-3.4*U, RIVER-1.7, -.10), .06, dry=True); P.put(boat, (7.4*U, RIVER-1.9, -.10), 3.0, dry=True)
    # the first row: the carver's shop, the lower stair, the sleepers' house, the water, the open store
    house(-11, -6, Y1, Q, h1, 'wave', doors=((0, .36),), windows=((0, .74, 1.05, 1.1, .95),), walls=(0, 1, 3), seed=1)
    P.put(outside.flight, (-4.7*U, Y1+5.45, Q), 0., w=u(1.7), h=S, cheeks=.42, who='sleeper'); P.door('carver', ((-11+.36*5)*U, Y1-.12, Q), 0., "into the carver's shop")
    house(-3.4, WF[0]/U, Y1, Q, h2, 'eye', doors=((0, .30),), windows=((0, .62), (0, .85)), walls=(0, 1, 3), seed=2); P.door('sleepers', ((-3.4+.30*(WF[0]/U+3.4))*U, Y1-.12, Q), 0., "into the sleepers' house")
    P.put(outside.loggia, (WF[1], Y1, Q), 0., L=round(W-WF[1], 4), d=u(3), crown='wave', bays=3, seed=3)
    # the street above it
    z = Q+S
    for x, width, seed in ((-11,2.15,5),(-8.85,2.87,11)):
        P.put(outside.flags,(x*U,Y1+3*U-.28,z),0.,w=u(width),
              d=round(Y2-Y1-3*U+.34,4),size=1.07,seed=seed+7,worn=1.31,joint=.014,earth=(.19,.21,.09))      # before the cooks, where everybody walks: laid stone by stone
    for x0, x1 in ((-3.42, WF[0]/U), (WF[1]/U, 11)): P.put(outside.paving, (x0*U, Y1+3*U-.28, z), 0., w=u(x1-x0), d=round(Y2-Y1-3*U+.34, 4), seed=2)
    P.put(outside.flags, (-5.98*U, Y1+5.22, z-.004), 0., w=u(2.56), d=round(Y2-Y1-5.17, 4), seed=3)
    for x in (-5.98, -3.42): P.put(outside.parapet, (x*U+(0 if x < -5 else .34), Y1+5.4, z), -math.pi/2, L=5.1, h=.62, w=.34, seed=4)
    # the second row: the cooks' open front, the elder's house beside the water, a garden step, the upper stair
    P.put(outside.loggia, (-11*U, Y2, z), 0., L=u(7.4), d=u(3), crown='wave', bays=4, seed=5)
    house(-3.6, WF[0]/U, Y2, z, h2, 'eye', doors=((0, .34),), windows=((0, .70), (1, .30, 1.15, .8, .9)), walls=(0, 1, 3), seed=4); P.door('elder', ((-3.6+.34*(WF[0]/U+3.6))*U, Y2-.12, z), 0., "into the elder's house")
    P.put(fittings.hearth, (-4.95*U, Y2+1.95, z+.02), 0., w=1.35, high=True, tag='CookRow'); P.put(fittings.board, (-7.1*U, Y2+2.55, z+.02), .03, L=2.3, w=.80, h=.80, tag='CookRow'); [P.put(fittings.low_table, (-7.1*U, Y2+2.55+g*.82, z+.02), .03, L=2.1, w=.34, h=.44, seed=4+g) for g in (-1, 1)]
    for x_, q_ in ((-8.25, 3), (-6.38, 5), (-4.52, 7)): P.put(fittings.drying_line, (x_*U, Y2+.50, z+2.70), 0., L=2.9, n=10, seed=q_)
    P.put(fittings.stock, (-8.75*U, Y2+1.05, z+.02), 0., kind='jars', n=3, seed=3); P.put(fittings.stock, (-5.9*U, Y2+.85, z+.02), .1, kind='baskets', n=2, seed=6); P.put(fittings.stock, (-4.05*U, Y2+4.1, z+.02), 0., kind='sacks', n=2, seed=4); P.put(fittings.stock, (-7.32*U, Y2+4.55, z+.02), 0., kind='wood', n=4, seed=2); P.put(fittings.hung_tools, (-4.5*U, Y2+4.98, z+2.05), 0., L=1.5, what=('maul', 'rope', 'hammer', 'rope', 'mallet'), seed=8); P.put(fittings.shelf, (-8.9*U, Y2+4.98, z+.02), 0., L=2.0, boards=3, seed=9); P.put(fittings.stock, (-10.45*U, Y2+1.1, z+.02), 0., kind='jars', n=2, seed=5)
    P.put(outside.tier, (8.0*U, Y2, z), 0., L=u(3), h=S, who='sleeper', band='wave'); P.put(outside.tier, (8.0*U, Y2+5.5, z), -math.pi/2, L=5.5, h=S, who='sleeper'); P.put(outside.tier, (W, Y2, z), math.pi/2, L=5.5, h=S, who='sleeper'); P.put(outside.paving, (8.0*U+.1, Y2+.1, z+S-.02), 0., w=u(2.9), d=5.4)
    P.put(outside.flight, (6.4*U, Y2+5.45, z), 0., w=u(1.7), h=S, cheeks=.42, who='sleeper', seed=2)
    z3 = z+S
    for x0, x1 in ((-11, WF[0]/U), (WF[1]/U, 5.13), (7.67, 11)): P.put(outside.paving, (x0*U, Y2+3*U-.28, z3), 0., w=u(x1-x0), d=round(Y3-Y2-3*U+.32, 4), seed=5)
    P.put(outside.paving, (5.13*U, Y2+5.22, z3-.004), 0., w=u(2.54), d=round(Y3-Y2-5.17, 4), seed=3); P.put(outside.tier, (5.18*U, Y2, z), math.pi/2, L=5.5, h=S, who='sleeper'); P.put(outside.tier, (WF[1], Y2, z), 0., L=round(5.18*U-WF[1], 4), h=S, who='sleeper')
    # Continue the upper walk across the bed of the channel cheek.
    P.put(outside.paving, (5.18*U-.91,Y2,z3-.018), 0.,w=.89,d=5.48,seed=4)
    for x in (5.13, 7.67): P.put(outside.parapet, (x*U+(0 if x < 6 else .34), Y2+5.4, z3), -math.pi/2, L=5.1, h=.62, w=.34, seed=4)
    # the third row: one more open front, the highest roof but the shrine's
    P.put(outside.loggia, (-11*U, Y3, z3), 0., L=u(6), d=u(3), crown='eye', bays=3, seed=7, free=True)
    # the shrine over the spring: two steps, four posts, an altar and a fire, a head whose mouth gives the water
    P.put(outside.paving, (-W, Y3, z3), 0., w=round(2*W, 4), d=12., seed=1); fx = (WF[0]+WF[1])/2; sx = fx-0.; o = Y3+6.2
    for t, (w, d) in enumerate(((7, 5), (5, 3))):
        for k in range(4):
            a = k*math.pi/2; c, s = math.cos(a), math.sin(a); n, half = (w, d/2) if k % 2 == 0 else (d, w/2); G = lambda x, y: (sx+(c*x-s*y)*U, o+(s*x+c*y)*U, z3+t*1.22); P.put(outside.tier, G(n/2-1, -half), a, L=u(1), h=1.22, corner='out', who='sleeper'); P.put(outside.tier, G(-n/2+1, -half), a, L=u(n-2), h=1.22, who='sleeper', seed=1+k % 2)
        P.put(outside.paving, (sx-(w/2-.18)*U, o-(d/2-.18)*U, z3+(t+1)*1.22-.02), 0., w=u(w-.36), d=u(d-.36), seed=2)
    P.put(outside.flight, (sx-1.7*U, o-1.5*U, z3), 0., w=u(1.3), h=2.44, cheeks=.40, who='sleeper'); top = z3+2.44
    for x, y in ((-1.9, -.9), (1.9, -.9), (-1.9, .9), (1.9, .9)): P.put(outside.pier, (sx+x*U, o+y*U, top), 0., h=3.0, w=.66, who='sleeper', panel='tree')
    P.put(outside.house, (sx, o, top+3.0-.30), 0., w=u(4.6), d=u(2.6), h=.30, crown='wave', parapet=.38, who='sleeper', doors=()); P.put(inside.ceiling, (sx-2.2*U, o-1.2*U, top+3.0), 0., w=u(4.4), d=u(2.4), kind='sleeper', beams=1); P.put(relics.altar, (sx, o+.2, top), 0., w=1.7, who='sleeper'); P.put(fittings.firebowl, (sx-1.15*U, o-.2, top), 0.); P.put(fittings.cold_brazier, (sx+1.15*U, o-.2, top), 0.)       # one burns, one is for water: two fires so near cost what one does not
    P.put(carved.head, (fx, o-2.5*U-.05, z3+.02), 0., L=1.7)
    # the water: out of the head, along the street, over three edges
    w0 = 1.0; P.put(outside.channel, (fx, o-2.5*U-1.75, z3), -math.pi/2, L=round(o-2.5*U-1.75-(Y2+.6), 4), w=w0, spout=True, mouth=.78);
    P.put(outside.channel, (fx, Y2-1.62, z), -math.pi/2, L=round(Y2-1.62-(Y1+.6), 4), w=w0, spout=True, mouth=.78); P.put(outside.channel, (fx, Y1-1.62, Q), -math.pi/2, L=round(Y1-1.62-(RIVER+.6), 4), w=w0, spout=True, mouth=1.02)
    for y, zz, d in ((Y1, Q, 5.5), (Y2, z, 5.5)):       # the back and the bed of the slot
        P.put(outside.paving, (WF[0]-.3, y-.35, zz-.015), 0., w=round(WF[1]-WF[0]+.6, 4), d=1.75, seed=5); P.put(outside.paving, (WF[0]-.45, y+1.0, zz+S-.035), 0., w=round(WF[1]-WF[0]+.9, 4), d=round(d+3.3-1.0, 4), seed=6)      # the slot's floor, and what shuts the joints of the street over it
        P.wall((WF[0], y+1.3), (WF[1], y+1.3), zz, S-.1, kind='sleeper', band=None, plinth=False); P.put(outside.paving, (WF[0], y+.9, zz+S), 0., w=round(WF[1]-WF[0], 4), d=round(d+3.3-.9, 4), seed=4); P.put(fittings.basin, (fx, y-.87, zz), 0., w=2.2, d=2.2, out=.9)
    # the falls are the game's own, picked and measured by lite.water, and the stone is cut to them; the rows go out with the export and to water.json
    W_ = P.waters; OUT_ = .23; bed_ = .20; pool_ = .42; lip_ = .20
    for n_, ya, yb, zz in (('upper', o-2.5*U-1.75, Y2+.6, z3), ('middle', Y2-1.62, Y1+.6, z), ('lower', Y1-1.62, RIVER+.6, Q)): W_.append(dict(kind='channel', top=[fx, ya, zz+bed_], foot=[fx, yb-.5, zz+bed_], wide=w0, deep=.08, why=f'the spring runs along the {n_} street in a cut channel'))
    for n_, y, zz, foot, deep, wide in (('upper', Y2, z3, z+pool_, .32, .8), ('middle', Y1, z, Q+pool_, .32, .8), ('last', RIVER, Q, 0., 1.4, .7)):
        f_ = water.fall(drop=round(zz+lip_-foot, 3), deep=deep, wide=wide); at_ = (fx, round(y-.32-OUT_, 3), zz+lip_); P.moving += f_.put(at_, 0., f'{n_}-fall'); P.falling.append((f_, at_))
        W_.append(dict(kind='fall', top=list(at_), foot=[fx, y-.32-OUT_-.55, foot], wide=wide, deep=deep, why=f'the {n_} fall: over a stone spout '+('into the river' if n_ == 'last' else 'into a basin that runs over into the next channel')))
    for n_, y, zz in (('upper', Y2, z), ('lower', Y1, Q)):
        W_.append(dict(kind='pool', top=[fx, y-.87, zz+pool_], foot=[fx, y-.87, zz+.10], wide=1.66, deep=.32, why=f'the {n_} basin that takes the fall')); W_.append(dict(kind='chute', top=[fx, y-1.95, zz+pool_-.01], foot=[fx, y-2.35, zz+bed_], wide=.8, deep=.05, why=f'the {n_} basin runs over its sill into the channel'))
    W_.append(dict(kind='spout', top=[fx, o-2.5*U-1.6, z3+.45], foot=[fx, o-2.5*U-1.75, z3+bed_], wide=.5, deep=.1, why='the spring comes out of the stone head\'s mouth'))
    # what is grown and kept on the roofs
    beds = [(-9.2, Y1+1.35, z, 3.4), (-7.2, Y1+3.6, z, 1.6), (-1.6, Y1+1.35, z, 3.0), (1.4, Y1+1.35, z, 2.4), (7.4, Y1+1.35, z, 3.6), (9.7, Y1+3.4, z, 1.8), (-9.2, Y2+1.35, z3, 3.2), (-5.6, Y2+1.35, z3, 2.8), (-1.8, Y2+1.35, z3, 2.6), (1.4, Y2+1.35, z3, 2.6), (9.5, Y2+1.4, z3, 2.2), (9.5, Y2+3.4, z3, 2.2), (-9.4, Y3+1.35, z3+S, 2.4), (-6.8, Y3+1.35, z3+S, 2.4), (8.6, Y3+4, z3, 3.4), (8.6, Y3+6.2, z3, 3.4), (8.6, Y3+8.4, z3, 3.4)]
    r = np.random.default_rng(4)
    for i, (x, y, zz, n) in enumerate(beds):
        P.put(outside.bed, (x*U, y, zz), 0., L=u(n), seed=1+i % 3); seam(P, ((x-n/2)*U, y-.56), ((x+n/2)*U, y-.56), zz, 3+i % 3, 40+i, (.45, .7))
        for k in range(int(n*3.1)): P.plants.append(dict(id=f'roof-plant-{len(P.plants)+1}', kind=('leafy', 'fern', 'leafy', 'shrub')[(i+k) % 4], at=[round(x*U+(k+.5-int(n*3.1)/2)*U/3.1, 2), round(y+r.uniform(-.12, .12), 2), round(zz+.36, 2)], tall=round(r.uniform(.66, 1.05), 2)))
    for i, (x, y, zz, n) in enumerate(beds):
        if zz != z: continue
        for g_ in (-1,): P.put(outside.wall_creeper, (x*U+g_*n/2*U, y+g_*(.475-.20), zz), 0. if g_ < 0 else math.pi, L=u(n*.7), h=.50, seed=i+3*(g_ > 0), full=.35)       # ivy over the rims
    for x, y, zz in ((-10.25, Y1+3.66, z), (.6, Y1+4.0, z), (-6.2, Y2+3.8, z3), (-.6, Y2+3.9, z3), (-8.0, Y3+3.7, z3+S)): P.put(outside.flue, (x*U, y, zz), .0)
    # Between the seed bed and the sunny coping a narrow trestle runs across
    # the roof so a cook can reach the whole sorting board from the west.
    P.put(fittings.board,(-15.46,Y1+3.39,z+.01),-math.pi/2,L=1.68,w=.78,h=.71,seed=45)
    for i,(x_,length) in enumerate(((-17.22,1.39),)):
        P.put(outside.bed,(x_,Y1+3.60,z),0.,L=length,w=1.35,h=.48-.08*i,seed=13+i)
        P.put(outside.weeds,(x_,Y1+3.6,z+.419-.08*i),0.,w=length-.58,d=.69,n=12,seed=59+i,broad=True)
        P.put(outside.wall_creeper,(x_+.49,Y1+4.25,z-.04),math.pi,L=.94,h=.57-.08*i,full=1.32,face=.08,seed=24+i)
        P.put(outside.wall_creeper,(x_+.25,Y1+4.08,z-.04),math.pi,L=.82,h=.58-.08*i,full=1.,face=.27,seed=14+i)
        P.plants.append(dict(id='sprouts-'+str(i),kind='fern',at=[x_-.24,Y1+3.41,z+.37-.08*i],tall=.60))
    for x, y, zz, w_, l_, dye, q in ((9.0, Y1+3.6, z, 3.4, 2.6, 'red', 1), (-3.6, Y2+3.4, z3, 3.4, 2.6, 'jade', 2), (-3.0, Y3+5.0, z3, 4.0, 3.0, 'straw', 3)): P.put(shade, (x*U, y, zz), .0, w=w_, l=l_, dye=dye, seed=q)
    P.put(outside.wall_creeper, (-10.4*U, Y3+3*U+.1, z3+.5), math.pi, L=3.2, h=S, seed=4, full=.8) if False else None; P.put(ladder, (-5.55*U, Y3-.25, z3), math.pi, h=S)
    # the flanks, where no house shows its side
    for s in (-1, 1):
        for y, zz, n in ((Y1+3*U, Q, 1.8), (Y2+3*U, z, 1.85)): P.put(outside.tier, (s*W, y if s > 0 else y+n*U, zz), s*math.pi/2, L=u(n), h=S, who='sleeper')
        P.put(outside.tier, (s*W, Y3-.05 if s > 0 else Y3+12, z3-2.44), s*math.pi/2, L=12., h=2.44, who='sleeper'); P.put(outside.tier, (s*W, RIVER+.4 if s > 0 else Y1, Q-1.22), s*math.pi/2, L=round(Y1-RIVER-.4, 4), h=1.22, who='sleeper')
        P.put(outside.newel, (s*(W-.4), RIVER+.7, Q), 0., who='sleeper'); P.put(outside.kerb, (s*W-(0 if s > 0 else 0), Y3 if s > 0 else Y3+12, z3), s*math.pi/2, L=12., h=.5, w=.42, seed=3)
    P.put(outside.tier, (W, Y3+12, z3-1.22), math.pi, L=round(2*W, 4), h=1.22, who='sleeper')
    for x, y, zz, L, q in ((-10.6, Y1, Q, 2.6, 1), (.6, Y1, Q, 2.0, 2), (9.0, Y1, Q, 3.0, 3), (-9.0, Y2, z, 3.4, 4), (.6, Y2, z, 2.2, 5), (8.4, Y2, z-.50, 3.2, 6), (-8.6, Y3, z3, 3.0, 7)): P.put(outside.wall_creeper, (x*U, y-.16, zz+.55), 0., L=L, h=S, seed=q, full=.95)
    for x, y, zz, L, q in ((-6.4, Y2, z, 2.8, 8), (-4.6, Y2, z, 2.2, 9), (-1.6, Y2, z, 2.4, 10), (-7.0, Y1, Q, 2.6, 11), (-2.4, Y1, Q, 2.4, 12), (5.2, Y1, Q, 2.8, 13), (-8.0, Y2, z, 2.8, 16), (-9.9, Y2, z, 2.6, 17), (1.9, Y1, Q, 2.2, 18)): P.put(outside.wall_creeper, (x*U, y-.16, zz+.55), 0., L=L, h=S, seed=q, full=1.0, long=q % 3 == 0)
    P.put(shade, (-3.55*U, Y2-1.9, z), .0, w=3.0, l=2.4, dye='red', seed=5)
    P.put(fittings.garments,(-3.55*U,Y2-3.09,z+2.13),math.pi,L=3.02,
          what=(('red',.93),('straw',.63),('jade',.8),('dun',.59),('red',.82)),seed=38)
    # A striped cloth under the low end rail above the stall stock.
    P.put(fittings.stock,(-7.32,Y2-2.69,z+.014),math.pi/2,kind='baskets',n=1,seed=43)
    P.put(fittings.stock,(-6.51,Y2-2.74,z+.014),.06,kind='jars',n=2,seed=28)
    P.put(fittings.garments,(-7.92,Y2-2.57,z+2.14),-math.pi/2,L=1.04,
          what=(('red',.72),('straw',.83)),seed=7)
    for x, y, zz, q in ((-10.4*U, RIVER+2.2, Q, 1), (-7.0*U, RIVER+2.0, Q, 3), (9.7*U, Y1-1.6, Q, 2)): P.put(outside.blocks, (x, y, zz), .15*q, nx=2, ny=1, nz=2, seed=q+4)
    for x, y, a_, q in ((-9.9*U, RIVER+4.9, .5, 1), (-8.3*U, RIVER+4.6, 1.2, 2)): P.put(relics.sledge, (x, y, Q), a_, load=q == 1, seed=q)
    for x, y, q in ((-8.6*U, RIVER+3.4, 1), (-6.0*U, RIVER+2.6, 2)): P.put(ruins.grit, (x, y, Q), q, w=3.4, d=2.2, n=60, seed=q)
    for x, y, zz in ((-18.5, Y1-.62, Q), (-6.0, RIVER+.62, Q), (4.95, Y1-.62, Q), (15.2, RIVER+.62, Q), (-19.55, Y1+7.1, z), (-1.9, Y1+5.75, z), (13.6, Y1+5.75, z), (14.9, Y3+.6, z3)):
        P.put(outside.lamp, (x, y, zz), 0.)
    P.open = [dict(id=i, name=t, use=k, **{'for': f}, holder='the hamlet', outline=[(a, b), (c, b), (c, d), (a, d)], ground=zz, ways_in=[{'at': (a+1, b, zz), 'from': 'the street', 'main': True}], ways=[dict(line=[(a+1, b-1.2, zz), (c-1, b-1.2, zz)], wide=1.6, **{'for': 'people'})], pitches=[], walls=[], edges=[], cover=[], seams=[], views=[dict(eye=(a, b-2, zz+1.6), target=((a+c)/2, d, zz+1.))]) for i, t, k, f, a, b, c, d, zz in (('BoatStore', 'The boat store', 'market', 'river fish, herbs and passage', WF[1]+.5, Y1+.65, W-.5, Y1+4.9, Q), ('CookRow', "The cooks' row", 'court', 'the hamlet cooks and eats here', -11*U+.5, Y2+.65, -3.6*U-.5, Y2+4.9, z), ('Quay', 'The quay', 'quay', 'boats and cut stone', -W, RIVER+.5, W, Y1-.4, Q), ('MiddleStreet', 'The middle street', 'street', 'the way between the rows', -W, Y1+5.5, W, Y2-.3, z), ('ShrineCourt', "The spring's court", 'shrine', 'the spring, and the fire over it', -W, Y3, W, Y3+12, z3))]
    P.put(outside.washing, (-.8*U, Y1+5.4, z), .03, L=3.4, dyes=('red', 'straw', 'jade'), seed=6); P.put(fittings.stock, (-3.15*U, Y2-.52, z+.01), 0., kind='crates', n=2, seed=71); P.put(fittings.stock, (-2.35*U, Y2-.50, z+.01), 0., kind='baskets', n=2, seed=72); P.put(fittings.stock, (.9*U, Y2-.55, z+.01), 0., kind='jars', n=3, seed=73)
    for i, (x, y, zz, w_, dye) in enumerate(((-8.3*U, Y1, Q, 1.3, 'jade'), (-7.2*U, Y1, Q, 1.1, 'red'), (-.2*U, Y1, Q, 1.2, 'straw'), (.7*U, Y1, Q, 1.0, 'red'), (8.6*U, Y1, Q, 1.3, 'jade'), (-6.8*U, Y2, z, 1.2, 'red'), (-5.9*U, Y2, z, 1.1, 'straw'), (.2*U, Y2, z, 1.2, 'jade'), (-8.4*U, Y3, z3, 1.3, 'red'))): P.put(outside.drape, (x, y, zz+S-.22), 0., w=w_, dye=dye, seed=1+i % 3, front=(.62, .8, .5)[i % 3])
    # the court behind the highest row: where the hamlet keeps what it will want later, and works out of the sun
    yb = Y3+3*U+.05; P.put(outside.kerb, (W, Y3+12.05, z3), math.pi, L=round(2*W, 4), h=.42, w=.46, seed=7)
    for x, k, n, q, dy in ((-10.3, 'wood', 5, 31, .42), (-9.3, 'jars', 3, 32, .45), (-8.2, 'baskets', 2, 33, .42), (-6.1, 'casks', 2, 34, .45), (-5.3, 'crates', 2, 35, .48)): P.put(fittings.stock, (x*U, yb+.10+dy, z3+.01), math.pi, kind=k, n=n, seed=q)
    for x, L, q in ((-9.8, 2.8, 41), (-7.4, 3.2, 42), (-5.6, 2.4, 43)): P.put(outside.wall_creeper, (x*U+L/2, yb+.14, z3+.5), math.pi, L=L, h=S, seed=q, full=.8, long=q == 42)
    P.put(fittings.hung_tools, (-6.9*U, yb+.16, z3+1.95), math.pi, L=1.6, what=('rope', 'pick', 'hammer', 'rope', 'maul'), seed=36); P.put(outside.rack, (-10.2*U, yb+2.7, z3), .1, seed=3); P.put(outside.washing, (-5.9*U, yb+3.6, z3), math.pi+.08, L=3.6, dyes=('red', 'jade', 'straw'), seed=9)
    P.put(fittings.board, (-8.1*U, yb+2.5, z3+.01), .04, L=2.0, w=.72, h=.78, seed=8); P.put(fittings.low_table, (-8.1*U, yb+3.3, z3+.01), .04, L=1.8, w=.34, h=.44, seed=9)
    for x, y, L, q in ((-5.4*U, Y3+11.2, 2.6, 2), (-8.4*U, Y3+11.2, 4.0, 3)): P.put(outside.bed, (x, y, z3), 0., L=L, seed=q); seam(P, (x-L/2+.3, y), (x+L/2-.3, y), z3+.30, 7, 60+q, (.5, 1.))
    seam(P, (-10.6*U, Y3+12.7), (5.*U, Y3+12.7), z3+.30, 26, 63, (.5, 1.3), ('fern', 'leafy', 'shrub', 'fern')); seam(P, (-10.6*U, Y3+14.0), (5.*U, Y3+14.0), z3+.55, 18, 64, (.8, 1.6), ('leafy', 'shrub', 'fern', 'shrub'))
    # the terrace before the shrine: seats, jars and green at its edge, where people wait
    for x, y, k, n, q in ((-2.6*U, Y3+1.3, 'jars', 3, 51), (.9*U, Y3+.9, 'baskets', 2, 52)): P.put(fittings.stock, (x, y, z3+.01), math.pi, kind=k, n=n, seed=q)
    P.put(fittings.reed_mat, (-1.0*U, Y3+2.0, z3+.006), .08, w=2.4, d=1.5, seed=53); P.put(fittings.low_table, (-1.0*U, Y3+2.9, z3+.01), .06, L=1.9, w=.36, h=.44, seed=54); P.put(outside.washing, (-4.6*U, Y3-1.1, z3), .04, L=3.2, dyes=('straw', 'red'), seed=12)
    for g_ in (-1, 1): xs = sx-1.7*U+g_*(.65*U+.72); seam(P, (xs, o-1.5*U-.35), (xs, o-1.5*U-3.0), z3, 7, 80+g_, (.45, .95))
    P.put(outside.blocks, (sx-1.7*U+.65*U+.42+.44, o-1.5*U-.42, z3), .06, nx=1, ny=1, nz=2, size=(.62, .60, .46), seed=15); P.put(outside.bed, (sx-1.7*U+.65*U+.42+.50, o-1.5*U-2.1, z3), math.pi/2, L=2.3, w=.72, h=.46, seed=6)
    for x, y, zz, L, q in ((-9.6, Y1, z, 2.6, 1), (-7.3, Y1, z, 2.2, 2), (-1.9, Y1, z, 2.6, 3), (1.3, Y1, z, 2.2, 4), (6.2, Y1, z, 2.4, 5), (9.2, Y1, z, 2.6, 6), (-9.0, Y2, z3, 2.4, 7), (-5.4, Y2, z3, 2.8, 8), (-1.2, Y2, z3, 2.2, 9)): P.put(outside.wall_creeper, (x*U+L, y+.44, zz-.05), math.pi, L=L, h=.72, seed=q, full=.8)      # it comes over the parapet to the inside too
    for i in range(5): seam(P, ((-10.85+1.83*i)*U-.45, Y2-.16), ((-10.85+1.83*i)*U+.45, Y2-.16), z, 3, 90+i, (.16, .34), ('fern', 'leafy'))
    for edge, pads in MATS.items():
        for i, (_,x,y) in enumerate(pads):
            P.put(fittings.reed_mat, (x,y,z+.009), 0., w=1.93,d=.94,seed=47+i,tag=edge)
    # Storage against the piers leaves both entrances and the sunny strip clear.
    for x,k,n,a in ((-15.78,'baskets',2,-.19),(-13.59,'jars',3,.12),(-8.97,'wood',5,.06)):
        P.put(fittings.stock,(x,Y2-1.,z+.014),a,kind=k,n=n,seed=76)
    P.put(fittings.drying_line,(-14.94,Y2+.08,z+2.69),0.,L=2.91,n=9,seed=16)
    # the walk before the cooks: beds along the well, ivy on its walls, a stone table, what the hamlet keeps against the wall
    for x_, y_ in ((-6.06*U, Y1+.02), (5.10*U, Y2+.02)): P.put(outside.paving, (x_-.30, y_, (z if x_ < 0 else z3)-.006), 0., w=.66, d=5.44, seed=7)      # what shuts the joint of roof and parapet
    for x_, y_, L_, q_ in ((-5.98*U-.56, Y1+3.55, 3.4, 61), (-5.98*U-.56, Y1+.9, 1.5, 62), (-3.42*U+.60, Y1+3.9, 2.6, 63)):
        P.put(outside.bed, (x_, y_, z), math.pi/2, L=L_, w=.80, h=.42, seed=q_)
        for k_ in range(int(L_*2.6)): P.plants.append(dict(id=f'well-plant-{len(P.plants)+1}', kind=('leafy', 'fern', 'shrub', 'leafy')[(k_+q_) % 4], at=[round(x_+r.uniform(-.14, .14), 2), round(y_-L_/2+.3+(k_+.5)*(L_-.6)/int(L_*2.6), 2), round(z+.34, 2)], tall=round(r.uniform(.65, .95), 2)))
    for x_, y_, a_, L_, q_ in ((-5.98*U-.03, Y1+5.2, -math.pi/2, 2.2, 1), (-5.98*U-.03, Y1+2.6, -math.pi/2, 2.0, 2), (-3.42*U+.04, Y1+2.4, math.pi/2, 2.4, 3)): P.put(outside.wall_creeper, (x_, y_, z-.04), a_, L=L_, h=.68, seed=q_, full=.7)
    P.put(fittings.garments, (-2.9*U, Y2-.20, z+2.0), 0., L=1.5, seed=91); P.put(fittings.hung_tools, (.35*U, Y2-.20, z+2.0), 0., L=1.4, what=('rope', 'pick', 'hammer', 'rope', 'mallet'), seed=92); P.put(fittings.stock, (-3.95*U, Y2-.42, z+.01), 0., kind='wood', n=4, seed=93); P.put(fittings.stock, (2.35*U, Y2-.50, z+.01), 0., kind='bales', n=3, seed=94)
    for x_, k_, n_, a_, q_ in ((5.15, 'bales', 3, 0., 95),): P.put(fittings.stock, (x_*U, Y1+(1.7 if k_ == 'crates' else 3.6), Q+.02), a_, kind=k_, n=n_, seed=q_)
    [P.put(fittings.stock, (x_*U, Y1+1.05, Q+.02), 0., kind=k_, n=n_, seed=q_) for x_, k_, n_, q_ in ((5.55, 'baskets', 2, 85), (8.55, 'jars', 3, 86))]; P.put(fittings.drying_line, (6.3*U, Y1+.50, Q+2.70), 0., L=2.9, n=11, seed=88)
    P.put(fittings.garments, (-5*U+.14, Y3+2.2, z3+2.0), math.pi/2, L=1.5, seed=81); P.put(fittings.stock, (-5*U+.62, Y3+3.9, z3+.01), math.pi/2, kind='bales', n=3, seed=82); P.put(fittings.stock, (-5*U+.60, Y3+1.0, z3+.01), math.pi/2, kind='jars', n=3, seed=83); P.put(outside.wall_creeper, (-5*U+.12, Y3+3.2, z3+.5), math.pi/2, L=2.2, h=S, seed=8, full=.8)
    # the middle of the quay: what came off the last boat and has not gone up yet, in three lots with ways between
    for k_, n_, x_, y_, a_, q_ in (('bales', 3, 1.5, RIVER+3.3, .12, 101), ('crates', 2, 2.9, RIVER+3.1, -.10, 102), ('baskets', 2, 1.9, RIVER+2.2, .2, 103), ('sacks', 3, 7.4, RIVER+3.6, 1.5, 104), ('casks', 2, 8.6, RIVER+3.4, .1, 105), ('jars', 3, 7.9, RIVER+2.3, .05, 106), ('wood', 4, -7.3, RIVER+4.0, .1, 107), ('bales', 2, -8.7, RIVER+4.1, -.15, 108)): P.put(fittings.stock, (x_, y_, Q+.01), a_, kind=k_, n=n_, seed=q_)
    P.put(fittings.reed_mat, (4.6, RIVER+3.0, Q+.006), .1, w=2.2, d=1.3, seed=109); P.put(fittings.low_table, (4.6, RIVER+3.9, Q+.01), .08, L=1.8, w=.36, h=.44, seed=110)
    for x_, y_, zz_, a_, w_, d_, n_, q_ in ((-8.9*U, Y2-.45, z, 0., 5., .5, 30, 1), (-6.9*U, Y2-3.1, z, .05, 5., .9, 30, 2), (-3.4*U, Y2-1.6, z, 0., 4.2, 1.6, 20, 3), (-4.4*U, RIVER+6.1, Q, 0., 5., 2.4, 20, 4), (.6*U, RIVER+6.3, Q, 0., 5., 2.6, 20, 5), (4.*U, Y1+4.4, z, 0., 5., 2.4, 20, 6), (-1.5*U, Y3+2.2, z3, 0., 5., 2.4, 20, 7)): P.put(outside.weeds, (x_, y_, zz_+.006), a_, w=w_, d=d_, n=n_, seed=q_)
    ox, oy = -7.55*U, Y2-3.35; P.put(fittings.oven, (ox, oy, z), .06, courses=True)
    for dx, dy, w_, d_, mu, q_ in ((-1.0, -.95, 2.1, .55, .30, 1), (-1.25, -.55, .60, 1.3, .22, 2), (.62, -.60, .60, 1.4, .30, 3), (-.9, .55, 1.8, .40, .05, 4)): P.put(ruins.moss_skin, (ox+dx, oy+dy, z-.004), 0., way=[(d_, 0), (0, 0)], L=w_, much=mu, thick=.040, seed=70+q_)      # moss round its foot, where the washing water runs
    for dx, dy, w_, d_, n_, q_ in ((0., -.85, 2.2, .5, 26, 1), (-.95, 0., .5, 1.6, 26, 2), (.95, 0., .5, 1.6, 26, 3), (-2.3, 1.2, 3.4, 1.4, 26, 4), (1.9, 1.5, 3.6, 1.2, 30, 5), (-1.6, 2.9, 4.6, .4, 30, 6)): P.put(outside.weeds, (ox+dx, oy+dy, z+.004), 0., w=w_, d=d_, n=4+q_, seed=80+q_, broad=True)
    for x_, y_, L_, mu, q_ in ((-10.2*U, Y2-2.2, 2.6, -.12, 1), (-8.6*U, Y2-.75, 2.4, -.05, 2), (-6.4*U, Y2-2.1, 2.4, -.10, 3), (-9.6*U, Y2-3.3, 2.2, .05, 4)): P.put(ruins.moss_skin, (x_, y_, z-.004), 0., way=[(.8, 0), (0, 0)], L=L_, much=mu, thick=.022, seed=90+q_)
    for x_, y_, a_, L_, q_ in ((-5.98*U-.98, Y1+5.1, -math.pi/2, 3.0, 11), (-5.98*U-.02, Y1+5.27, math.pi, 1.5, 12)): P.put(outside.wall_creeper, (x_, y_, z-.02), a_, L=L_, h=.50, seed=q_, full=.75, face=.02)      # ivy over the walls of the beds
    # A broad shelf along the north lip of the bed for fruit.
    P.put(outside.kerb,(-7.2*U-1.29,Y1+3.83,z+.372),0.,L=2.58,h=.146,w=.47,seed=9)
    for x,y,length,a in ((-7.2*U+1.24,Y1+4.30,2.46,math.pi),
                         (-5.98*U-.95,Y1+2.,2.64,math.pi/2)):
        P.put(outside.wall_creeper,(x,y,z-.04),a,L=length,h=.56,seed=32,full=1.25,face=.09)
    for i,(dx,dy,length) in enumerate(((-.8,-.44,1.65),(-.85,.40,1.65),(-1.42,-.94,2.12))):
        P.put(ruins.moss_skin,(ox+dx,oy+dy,z-.008),0.,way=((.42,0.),(0.,0.)),
              L=length,much=.54,thick=.052,seed=35+i,ragged=True)
    for x in (-17.15,-13.72,-10.59,-7.37):
        P.put(ruins.moss_skin,(x-.77,Y2-.59,z-.009),0.,L=1.56,
              way=((.55,0.),(0.,0.)),much=.42,thick=.045,seed=int(-x),ragged=True)
        P.put(outside.weeds,(x,Y2-.37,z+.002),0.,w=1.15,d=.24,n=8,broad=True,seed=int(-x))
    # the roof before the shrine, where what is dried and mended lies out
    for k_, n_, x_, y_, a_, q_ in (('baskets', 3, -.9*U, Y2+4.9, .05, 121), ('jars', 3, .9*U, Y2+4.9, 0., 122), ('bales', 3, -4.6*U, Y2+5.3, .1, 123), ('wood', 4, 2.0*U, Y2+4.7, 0., 124), ('crates', 2, -2.1*U, Y2+5.4, -.1, 125)): P.put(fittings.stock, (x_, y_, z3+.01), a_, kind=k_, n=n_, seed=q_)
    P.put(fittings.reed_mat, (.2*U, Y2+3.3, z3+.006), .1, w=2.4, d=1.4, seed=126); P.put(outside.rack, (1.9*U, Y2+3.0, z3), .2, L=2.0, seed=127); P.put(fittings.low_table, (-1.4*U, Y2+3.9, z3+.01), .1, L=1.9, w=.4, h=.44, seed=128)
    # the terrace over the boat store: the nets are mended here
    for k_, n_, x_, y_, a_, q_ in (('baskets', 3, 8.1, Y1+4.4, 0., 111), ('wood', 4, 10.1, Y1+4.5, 0., 112), ('bales', 3, 17.9, Y1+4.3, 0., 113), ('jars', 2, 12.1, Y1+4.5, 0., 114)): P.put(fittings.stock, (x_, y_, z+.01), a_, kind=k_, n=n_, seed=q_)
    P.put(fittings.reed_mat, (9.3, Y1+3.0, z+.006), .12, w=2.4, d=1.4, seed=115); P.put(outside.rack, (11.3, Y1+2.6, z), .15, L=2.0, seed=116)
    P.land = land; P.ground = ground(land, (-52, -46), (52, 50)); jungle(P, land, (-52, RIVER-1), (52, 50), lambda x, y: max(abs(x)-W-1.8, y-Y3-13.8) if y > RIVER+1 else abs(x)-W-1.8, tries=2600, seed=8, trees=.40, belt=1.6)
    for x, y, zz, L, d in ((WF[0]-1.6, Y1-.0, Q+S+.5, 1.5, 1.3), (WF[1]+.1, Y1-.0, Q+S+.4, 1.6, 1.1), (WF[0]-1.4, Y2, z+S+.5, 1.3, 1.2), (WF[1]+.05, Y2, z+S-.05, .6, 1.0)): P.put(outside.wall_creeper, (x, y-.12, zz-S), 0., L=L, h=S, seed=int(x*3) % 7, full=.9)      # green where the spray falls
    for a, b, zz, n, q in (((WF[0]+.25, Y1+1.0), (WF[1]-.25, Y1+1.0), Q, 5, 1), ((WF[0]+.25, Y2+1.0), (WF[1]-.25, Y2+1.0), z, 5, 2), ((-10.8*U, Y1-.30), (-9.9*U, Y1-.30), Q, 4, 3), ((1.7*U, Y1-.30), (3.1*U, Y1-.30), Q, 5, 4), ((5.0*U, Y1-.3), (10.8*U, Y1-.3), Q, 6, 6), ((8.2*U, Y2-.25), (10.8*U, Y2-.25), z, 7, 7), ((1.9*U, Y2-.28), (3.1*U, Y2-.28), z, 4, 8), ((-10.8*U, Y3-.3), (-6.*U, Y3-.3), z3, 6, 9), ((.6*U, Y3+1.35), (1.4*U, Y3+1.35), z3, 4, 10), ((3.2*U, Y3+1.35), (7.4*U, Y3+1.35), z3, 7, 11), ((-10.8*U, RIVER+.72), (10.6*U, RIVER+.72), Q, 9, 12)): seam(P, a, b, zz, n, q)
    seam(P, (-10.6*U, Y2-.10), (-4.2*U, Y2-.10), z, 9, 13, (.22, .42))
    # Keep the harvest separate from the live plants.
    P.plants = [q_ for q_ in P.plants if not (-16.39 < q_['at'][0] < -11.72
                and Y1+2.57 < q_['at'][1] < Y1+4.36 and z-.1 <= q_['at'][2] < z+.7)]
    P.put(outside.weeds,(-7.2*U,Y1+3.47,z+.38),0.,w=2.27,d=.24,n=15,broad=True,seed=48)
    P.plants = [q_ for q_ in P.plants if all(math.hypot(q_['at'][0]-x_, q_['at'][1]-y_) > .62 or abs(q_['at'][2]-Q) > .5 for x_, y_ in ((4.4, -8.5), (2.8, -8.4), (-.6, -8.5), (2.2, -8.5)))]      # nothing grows through a basket
    P.views = {'from the river': ((-9, RIVER-20, 2.2), (0, 0, 5.6), 26), 'along the quay': ((-5.5*U, RIVER+4.6, Q+1.7), (9, RIVER+5.5, 2.9), 20), 'under the fall': ((fx-5.2, Y1-4.6, Q+1.7), (fx+.6, Y1+1, 3.8), 20), 'the middle street': ((-9.87*U, Y2-4.10, z+1.67), (-7., Y2-1.48, z+.28), 19), 'the shrine': ((-5.5, Y3+.6, z3+1.7), (sx+.6, o, top+.4), 20), 'from across the river': ((-29, RIVER-15, 15.), (1, 0, 4.5), 28), 'across the court': ((-3.5, Y3+11., z3+1.7), (-18, Y3+5, z3+.9), 20), 'over the roofs': ((sx+2.5, o-2.55, top+1.7), (-1, RIVER+4, 3), 18)}
    P.z, P.z3, P.top, P.o, P.fx = z, z3, top, o, fx; return P


def niche_panel(which='keeper', w=.44, h=.92):
    """A carved panel let into the back of a niche."""
    from lite.mesh import Mesh
    m = Mesh(); x0, y0, x1, y1 = look.PANEL[which]
    for g in (-1, 0, 1):
        x0, y0, x1, y1 = look.PANEL[('keeper', which, 'tree')[g+1] if which != 'keeper' else ('serpent', 'keeper', 'tree')[g+1]]; m.quad('XanRelief', *[(g*(w-.04)+x*w*.45, 0, z) for x, z in ((-1, 0), (1, 0), (1, h), (-1, h))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .62)
    return m


def room(name, mods, doors, windows=(), east=(), seed=1, **walls):
    """A room behind a front of n modules: 3 deep, its front wall to the south; doors and windows by their share along the front, as `house` has them."""
    P = Place(name); P.lived = True; L, d, h = round(mods*U-1.1, 4), round(3*U-.8, 4), 3.34; f = lambda t: round(min(max(L-(t*mods*U-.55), .75), L-.75), 3)
    P.chamber(name, L, d, h, 'sleeper', at=(0, 0), seed=seed, band='wave', beams=2, s=dict(doors=tuple((f(t),) for t in doors), windows=tuple((f(t), z, w, hh) for t, z, w, hh in windows)), e=dict(windows=tuple((round(d-(t*3*U-.4), 3), z, w, hh) for t, z, w, hh in east)), **walls)
    P.zone('A', (0, 0, 0), (L, d), h); P.L, P.d, P.h = L, d, h
    P.info = dict(by='the Stone-Sleepers', kind='home', dark='', windows=[dict(at=[round(L-f(t), 3), 0., z+hh/2], yaw=0., size=[w, hh]) for t, z, w, hh in windows]+[dict(at=[L, round(t*3*U-.4, 3), z+hh/2], yaw=round(math.pi/2, 4), size=[w, hh]) for t, z, w, hh in east])
    for w in P.info['windows']: a = w['yaw']; P.lights.append(dict(kind='daylight', at=[round(w['at'][0]-(.5 if a else 0), 3), round(w['at'][1]+(0 if a else .5), 3), w['at'][2]], radius=5.5, strength=1.3, colour=[1., .82, .56], shadow=False, fixture='a window of horn', watts=110, size=.35))
    return P, L-f(doors[0])


def carver():
    P, x = room('CarverShop', 5, (.36,), ((.74, 1.05, 1.1, .95),), seed=31, n=dict(niches=((1.5, 1.05, 1.1, .8, .36), (6.4, 1.05, .8, .8, .36)))); L, d = P.L, P.d
    P.door('carver-in', (x, 0, 0), math.pi, 'out to the quay'); P.put(outside.paving, (x-.85, -.62, -.004), 0., w=1.7, d=.74, seed=5); P.reserve('bench', (3.90+.35*math.sin(.42), d-.92-.35*math.cos(.42), 0), .42+math.pi, extent=[1.14, .20, .44]); P.put(fittings.counter, (4.9, 2.55, 0), math.pi/2+math.pi, L=2.3, as_='counter'); P.put(fittings.shelf, (L-1.35, d, 0), 0., L=2.0, boards=3, as_='shelf-1'); P.put(fittings.shelf, (L, d-2.6, 0), -math.pi/2, L=1.7, boards=2, foot=.8, as_='shelf-2')
    P.put(fittings.reed_mat, (3.55, 1.75, .004), math.pi/2, w=1.9, d=1.2, seed=3); P.put(fittings.reed_mat, (6.45, 2.45, .004), math.pi/2, w=2.1, d=.95, seed=4); P.put(fittings.stock, (L-.44, 3.55, 0), -math.pi/2, kind='baskets', n=2, seed=4); P.put(fittings.leaning, (L, 1.30, 0), -math.pi/2, n=3, seed=2); P.put(fittings.reed_mat, (6.55, 1.25, .004), .1, w=1.9, d=1.0, seed=33); P.put(fittings.stock, (5.35, .44, 0), math.pi, kind='baskets', n=2, seed=5); P.put(fittings.stock, (L-.46, 2.25, 0), -math.pi/2, kind='jars', n=3, seed=3); P.put(fittings.stock, (6.72, .45, 0), math.pi, kind='casks', n=2, seed=9); P.reserve('counter-low', (5.0, 2.55, 0), math.pi/2+math.pi, extent=[1.75, .30, .47]); P.put(fittings.hung_tools, (0, 4.0, 1.95), math.pi/2, L=.95, what=('mallet', 'chisels', 'hammer'), seed=9); P.put(outside.blocks, (.50, .62, 0), .08, nx=1, ny=1, nz=2, size=(.62, .48, .36), seed=7); P.put(fittings.stock, (.42, 1.38, 0), math.pi/2, kind='jars', n=1, seed=23)
    for i, (k, y, z, a) in enumerate((('figure', 1.48, 1.33, .1), ('headlet', 1.86, 1.33, -.25), ('turtle', 2.24, 1.33, .5), ('figure', 2.50, 1.33, -.15), ('headlet', 2.78, 1.33, .2), ('lizard', 1.62, .87, 1.35), ('turtle', 2.10, .87, -.3), ('headlet', 2.45, .87, .15), ('turtle', 2.76, .87, .9))): P.item(k, (L-.20, y, z), -math.pi/2+a, k=(1., .92, 1.08, .85)[i % 4])
    P.item('figure', (1.40, d+.03, .97), .1); P.put(fittings.shelf, (0, 2.55, 0), math.pi/2, L=1.7, boards=2, foot=.80, gap=.50, seed=15, as_='shelf-w'); [P.item(k_, (.20, y_, z_), math.pi/2+a_, k=q_) for k_, y_, z_, a_, q_ in (('headlet', 1.92, 1.345, .2, 1.1), ('figure', 2.30, 1.345, -.1, 1.15), ('turtle', 2.66, 1.345, .4, 1.1), ('headlet', 3.02, 1.345, -.3, .9), ('lizard', 2.05, .845, 1.2, 1.1), ('turtle', 2.55, .845, -.2, 1.2), ('figure', 2.98, .845, .1, .9))]; P.hook(5.168, 2.55, 3.045); [P.item(k_, (6.15+.28*i_, d+.06, 1.07), (-.2, .3, .1, -.4)[i_], k=(.9, 1., .85, 1.05)[i_]) for i_, k_ in enumerate(('turtle', 'figure', 'headlet'))]
    P.put(fittings.carvers_bench, (3.90, d-.92, 0), .42, L=.66); P.put(ruins.grit, (3.9, d-1.35, 0), .3, w=2.0, d=1.3, n=70, seed=8); P.put(ruins.tumble, (1.15, d-.75, 0), .2, w=1.1, d=.9, n=5, big=.42, seed=4); P.put(fittings.stock, (.50, d-.62, 0), math.pi/2, kind='crates', n=1, seed=21); P.put(fittings.stock, (5.45, d-.42, 0), 0., kind='crates', n=1, seed=22); P.put(fittings.hearth, (2.6, d-1.35, 0), 0., w=1.05, uprights='corner'); P.fires[-1].update(kind='cook', width=.57)
    P.use('sell', (6.5, 2.55, 0), (.9, 1.2), 'the counter'); P.use('buy', (3.7, 2.0, 0), (1., 1.2), 'the counter'); P.use('carve', (1.2, 2.40, 0), (1.0, 1.0), 'the carver'); P.info.update(title="The carver's shop", kind='shop', about='A carver of the Stone-Sleepers works at a head for the stair and sells rope, lamps, arrows and picks to people who go up to the mesa.', holder='the carver', who='the carver', sleeps=0, open='by day', gives=[dict(kind='trade', what='picks, rope, lamps, arrows, river fish and stone beads', new=True, at=['counter']), dict(kind='work', what='a grindstone', new=True, at=['grind'])], people=[dict(who='the carver', at='counter', side='back', does='sells')], lives=[])
    P.lights.append(dict(kind='daylight', at=[x, .8, 1.6], radius=4., strength=.8, colour=[.9, .95, 1.], shadow=False, fixture='the open door', watts=50, size=.5)); P.views = {'in the carver\'s shop': ((x-.3, .55, 1.65), (6.2, d, 1.1), 16), 'from behind the counter': ((L-.6, .7, 1.65), (1.2, d-.6, 1.0), 16)}; return P


def sleepers():
    n = WF[0]/U+3.4; P, x = room('SleepersHouse', n, (.30,), ((.62, 1.15, .62, .82), (.85, 1.15, .62, .82)), seed=41, n=dict(niches=tuple((v, 1.0, .5, .5, .3) for v in (1.5, 4.6, 7.8, 9.6)))); L, d = P.L, P.d
    P.door('sleepers-in', (x, 0, 0), math.pi, 'out to the quay'); P.put(outside.paving, (x-.85, -.62, -.004), 0., w=1.7, d=.74, seed=5); P.put(fittings.shutter, (10.02, .06, 1.13), math.pi, w=.60, h=.86, seed=10)
    for i, a in enumerate((1.55, 4.5, 7.45)): P.put(fittings.bed_ledge, (a, d, 0), 0., L=2.6, seed=1+i, as_=f'ledge-{i+1}', role='berth')
    P.put(fittings.reed_mat, (4.35, 2.62, .004), 0., w=2.3, d=1.05, seed=1); P.put(fittings.reed_mat, (8.45, 1.9, .004), .06, w=1.5, d=1.9, seed=2); P.put(fittings.stock, (8.62, .42, 0), math.pi, kind='crates', n=1, seed=8); P.put(fittings.garments, (3.0, d, 1.95), 0., L=1.5, seed=11); P.put(fittings.shelf, (0, 2.0, 0), math.pi/2, L=2.0, boards=2, d=.30, gap=.42, foot=1.16, seed=4, as_='shelf-w'); P.put(fittings.stock, (10.55, 4.35, 0), -.2, kind='jars', n=1, seed=12)
    P.put(fittings.hearth, (6.55, 1.9, 0), 0., w=1.35, uprights=True); P.hook(3.5, 2.437, 3.025); [P.item(k_, (x_, d+.17, 1.0), a_, k=q_) for k_, x_, a_, q_ in (('figure', 1.62, .1, 1.1), ('turtle', 4.72, -.3, 1.), ('headlet', 7.92, .2, 1.05), ('figure', 9.72, -.15, 1.))]; P.put(fittings.leaning, (10.45, 0, 0), math.pi, n=3, seed=65, what=('maul', 'hammer', 'pick')); P.put(fittings.shelf, (8.85, 0, 0), math.pi, L=1.3, boards=1, d=.30, foot=1.42, seed=9, as_='shelf-s'); P.put(fittings.stock, (9.62, .44, 0), math.pi, kind='baskets', n=2, seed=61); P.put(fittings.leaning, (7.35, 0, 0), math.pi, n=3, seed=3); P.put(fittings.shutter, (7.36, .06, 1.13), math.pi, w=.60, h=.86, seed=7); P.put(fittings.reed_mat, (1.35, 2.35, .004), math.pi/2, w=1.9, d=1.0, seed=34); P.put(fittings.stock, (L-.42, 2.75, 0), -math.pi/2, kind='baskets', n=2, seed=63) if False else None; P.put(fittings.stock, (L-.46, 1.50, 0), -math.pi/2, kind='casks', n=1, seed=5); P.put(fittings.stock, (L-.45, .62, 0), -math.pi/2, kind='sacks', n=1, seed=6); P.put(fittings.bench, (0, 2.0, 0), math.pi/2, L=2.0, as_='seat-1', role='seat'); P.put(fittings.shelf, (L, 2.75, 0), -math.pi/2, L=2.0, boards=3, as_='shelf-1')
    P.use('cook', (6.55, .8, 0), (1.2, .7), 'supper'); P.use('sleep', (4.3, d-1.75, 0), (6., .8), 'sleep'); P.use('sit', (8.5, 2.0, 0), (1.4, 1.4), 'supper'); P.info.update(title="The sleepers' house", about='Three quarrymen sleep here on ledges of stone, each with a neck-stone that has worn to his shape.', holder='the quarrymen', who='three quarrymen', sleeps=3, gives=[dict(kind='training', what='two-handed weapons to Journeyman, from the oldest of the three', new=True, at=['seat-1']), dict(kind='container', what='a locked chest at the foot of a ledge', new=True, at=['chest'])], people=[dict(who='the oldest quarryman', at='table', side='front', does='rests')], lives=[dict(who=w, use='berth', at=f'ledge-{i+1}') for i, w in enumerate(('the oldest quarryman', 'his brother', 'the apprentice'))])
    P.views = {'in the sleepers\' house': ((x-1.6, .95, 1.65), (7.4, d, .8), 16), 'from the ledges': ((L-.7, d-1.5, 1.6), (1.5, .8, .9), 16)}; return P


def elder():
    n = WF[0]/U+3.6; P, x = room('ElderHouse', n, (.34,), ((.70, 1.15, .62, .82),), ((.30, 1.15, .8, .9),), seed=51, n=dict(niches=((2.0, .9, 1.3, 1.1, .42), (5.6, .9, 1.3, 1.1, .42)))); L, d = P.L, P.d
    P.door('elder-in', (x, 0, 0), math.pi, 'out to the middle street'); P.put(outside.paving, (x-.85, -.62, -.004), 0., w=1.7, d=.74, seed=5); P.put(fittings.stock, (7.95, d-.45, 0), 0., kind='jars', n=2, seed=71); P.put(outside.bed, (9.62, .46, 0), 0., L=1.25, w=.62, h=.36, seed=4); P.put(fittings.bed_ledge, (0, 3.2, 0), math.pi/2, L=2.6, as_='ledge-1', role='berth'); P.put(fittings.hearth, (5.6, 2.35, 0), 0., w=1.35, uprights=True); P.put(fittings.shelf, (0, 3.2, 0), math.pi/2, L=2.0, boards=1, d=.30, foot=1.36, seed=6, as_='over-bed'); P.put(fittings.garments, (0, 1.5, 2.0), math.pi/2, L=1.2, what=(('straw', .9), ('jade', .75)), seed=12); P.put(fittings.stock, (L-.80, .46, 0), math.pi, kind='jars', n=2, seed=14); P.stepped('offerings', (L-1.5, d, 0), 0., 2.2); P.put(fittings.shelf, (L-1.5, d, 0), 0., L=1.9, boards=1, d=.30, foot=1.42, as_='high'); P.put(fittings.stock, (L-1.35, .46, 0), math.pi, kind='jars', n=3, seed=7); P.item('figure', (L-1.5, d-.20, .84), 0., k=1.25); P.item('turtle', (5.28, d+.05, .97), .5); P.put(fittings.basin, (L-.62, 2.5, 0), math.pi/2, w=1.5, d=1.0)
    P.put(carved.faces, (5.6, d+.40, 1.00), 0., w=.98, h=.90, n=5, plate=False); P.put(niche_panel, (2.0, d+.405, .94), 0., which='tree', w=.38, h=.96); P.hook(2.494, 2.577, 3.318); P.put(fittings.drying_line, (5.6, 3.55, 3.05), .12, L=4.2, n=13, seed=72); P.put(fittings.drying_line, (4.1, 1.35, 3.05), math.pi/2-.1, L=2.2, n=8, seed=73); P.put(fittings.stock, (L-.45, 3.68, 0), -math.pi/2, kind='jars', n=1, seed=74)
    P.put(outside.bed, (L-.62, 1.15, 0), math.pi/2, L=1.1, w=.62, h=.36); P.plants += [dict(id=f'elder-pot-{i+1}', kind=('fern', 'leafy', 'fern')[i], at=[round(9.26+.36*i, 2), .46, .30], tall=(.58, .44, .50)[i], wide=.7, fixture='built in', why='what she picks from for the pot') for i in range(3)]; [P.item(k_, (5.6+x_, d+y_, .90), a_, k=q_) for k_, x_, y_, a_, q_ in (('figure', -.50, .03, .2, 1.1), ('turtle', -.26, .10, .6, 1.), ('headlet', -.02, .02, -.15, 1.05), ('lizard', .20, .11, 1.3, 1.), ('figure', .36, .02, -.25, .9), ('headlet', .52, .09, .3, .85))]; P.plants += [dict(id=f'elder-fern-{i+1}', kind=('fern', 'leafy')[i], at=[round(L-.62, 2), round(.85+.55*i, 2), .30], tall=(.62, .50)[i], wide=.8, fixture='built in', why='ferns she waters from the basin') for i in range(2)]
    P.put(fittings.low_table, (7.35, 3.05, 0), 1.35, L=1.35, as_='low'); P.reserve('fire-seat', (5.75, 3.62, 0), .12, role='seat', extent=[1.0, 1.0, 1.0]);
    P.use('cook', (6.0, 1.3, 0), (1.0, .7), 'supper'); P.use('by-the-fire', (4.35, 2.25, 0), (1.0, 2.0), 'hearing people'); P.use('kneel', (8.5, 2.6, 0), (.9, 1.2), 'hearing people'); P.use('listen-at', (4.9, .95, 0), (.7, .7), 'hearing people'); P.use('wait', (9.3, 2.9, 0), (1.6, .9), 'the elder trades old things'); P.use('trade', (L-1.6, d-1.4, 0), (1.6, .9), 'the elder trades old things'); P.info.update(title="The elder's house", about="The elder lives beside the falling water and can hear if it changes. She keeps a store of old bronze and jade and trades it only for things as old.", holder='the elder', who='the elder', sleeps=1, gives=[dict(kind='trade', what='old jade and bronze and one ceremonial spear, for things of equal age', new=True, at=['offerings']), dict(kind='rest', what='a guest bed', new=True, at=['guest'])], people=[dict(who='the elder', at='chair', side='front', does='listens to the water')], lives=[dict(who='the elder', use='berth', at='ledge-1')])
    P.put(fittings.reed_mat, (4.28, 2.15, .004), math.pi/2, w=2.2, d=1.0, seed=5); P.put(fittings.reed_mat, (5.8, .98, .004), .05, w=1.8, d=1.0, seed=6); P.put(fittings.reed_mat, (9.15, 2.55, .004), math.pi/2, w=2.0, d=1.4, seed=7); P.put(fittings.oil_lamp, (1.52, d+.03, .9), 0.); P.put(fittings.oil_lamp, (5.98, d+.03, .9), 0.)
    P.views = {'in the elder\'s house': ((x-.9, .6, 1.65), (L-1.6, d, .9), 16), 'from her offerings': ((L-.7, d-.8, 1.65), (1.8, 1.2, .8), 16)}; return P


def part(name, box, z, scene='street', **info):
    """An open space as a room of its own: what of the street stands in or beside the box (x0, y0, x1, y1), on the scene's own axes."""
    from place import MADE
    import scenes
    O = scenes.get(scene)[0]; P = Place(name); x0, y0, x1, y1 = box
    for r in O.refs:
        if r[4] == 'game' or r[4].startswith('door:'): continue
        lo, hi = MADE[r[0]].bounds(); c, s = math.cos(r[2]), math.sin(r[2]); q = np.array([(c*a-s*b+r[1][0], s*a+c*b+r[1][1]) for a in (lo[0], hi[0]) for b in (lo[1], hi[1])]); a, b = q.min(0), q.max(0)
        if a[0] < x1+1.5 and b[0] > x0-1.5 and a[1] < y1+1.5 and b[1] > y0-1.5 and r[1][2]+lo[2] < z+4.5 and r[1][2]+hi[2] > z-1.: P.refs.append(r)
    P.fires = [f for f in O.fires if x0 < f['at'][0] < x1 and y0 < f['at'][1] < y1 and abs(f['at'][2]-z) < 3]
    for i, f in enumerate(P.fires): P.reserves.append(dict(id=f'light-{i+1}', role='light', position=[*f['at'], 0.], extent=[.6, .6, .4], built=True))
    P.lights = [dict(kind='spill', at=f['at'], radius=7.3, strength=1., colour=[1., .72, .40], shadow=False, fixture='a street lamp near by') for f in O.fires if x0-6 < f['at'][0] < x1+6 and y0-6 < f['at'][1] < y1+6 and 0 < f['at'][2]-z < 4 and not (x0 < f['at'][0] < x1 and y0 < f['at'][1] < y1)]
    P.zone('A', (x0, y0, z), (x1, y1), 3.); P.info = dict(by='the Stone-Sleepers', holder='the hamlet', who='the hamlet', kind='works', gives=[], arrival=[(x0+x1)/2, y0-.9, z, 0.]); P.info.update(info); P.box = box; return P


def store():
    z = Q+.02; P = part('BoatStore', (WF[1]+.5, Y1+.65, W-.5, Y1+3*U-.55), z, title='The boat store', about="The boatman keeps his gear and the river's catch under the street, open to the quay.", holder='the boatman', who='the boatman', gives=[dict(kind='trade', what='healing herbs from up the river, river fish and passage', new=True, at=['bench'])], people=[dict(who='the boatman', at='bench', side='front', does='sells')]); P.use('sell', (WF[1]+4.2, Y1+1.7, z), (1.6, 1.), 'the boatman'); return P


def cooks():
    z = Q+S+.02; P = part('CookRow', (-11*U+.5, Y2+.65, -3.6*U-.5, Y2+3*U-.55), z, arrival=[-6.37*U, Y2-.5, z, 0.], title="The cooks' row", about='The whole hamlet cooks and eats here in the shade, above the river.', gives=[dict(kind='food', what='a cooking pot over a fire', new=True, at=['light-1']), dict(kind='rest', what='a seat at the long table', new=True, at=['table'])], people=[dict(who='a cook', at='bench', side='front', does='cooks')]); P.use('cook', (-4.95*U, Y2+1.0, z), (1.2, .7), 'supper'); P.use('eat', (-7.1*U, Y2+1.2, z), (2., .7), 'supper'); P.reserve('table', (-7.1*U, Y2+2.55, z), .03+math.pi, extent=[2.2, .74, .80]); P.reserve('shelf-1-low0', (-8.9*U, Y2+4.76, z), 0., extent=[1.9, .36, .59]); P.reserve('shelf-1-low1', (-8.9*U, Y2+4.76, z), 0., extent=[1.9, .36, 1.05]); P.reserve('shelf-1', (-8.9*U, Y2+4.76, z), 0., extent=[1.9, .36, 1.51]); return P


def strip(name, box, z, title, about, holder='the hamlet', uses=(), walk=None, **k):
    """A stretch of street against a house's front, or along an open edge, furnished as a space of its own."""
    def f():
        P = part(name, box, z+.02, title=title, about=about, holder=holder, arrival=[box[0]-2.6, box[1]+.1, z+.02, -math.pi/2], **k); P.use('walk', (*(walk or ((box[0]+box[2])/2, (box[1]+box[3])/2)), z+.02), (1., .9), 'the way along')
        for n, at, size in uses:
            P.use(n, (*at, z+.02), size, n)
        for key,x,y in MATS.get(name, ()):
            P.reserve(key, (x,y,z+.02), 0., extent=[1.86,.90,.016])
        if name == 'RoofEdge':
            P.reserve('sort-board',(-15.46,Y1+3.39,z+.01),-math.pi/2,extent=[1.58,.74,.71])
            P.reserve('garden-rim', (-7.2*U,Y1+4.065,z+.372), math.pi, extent=[2.40,.42,.146])
        return P
    return f


Z1 = Q+S
STRIPS = dict(
    QuayWest=strip('QuayWest', (-8.5*U, Y1-2.0, -6.0*U, Y1-.16), Q, "Before the carver's shop", 'Heads that are finished wait here for a boat.', 'the carver'),
    QuayMiddle=strip('QuayMiddle', (-1.4*U, Y1-2.0, 3.0*U, Y1-.16), Q, "Before the sleepers' house", 'The quarrymen sit here when the light goes.', 'the quarrymen'),
    QuayEdge=strip('QuayEdge', (-5.6*U, RIVER+.75, -.2*U, RIVER+4.2), Q, 'The edge of the quay', 'Nets and fish dry over the water.', 'the boatman', walk=(-2.9*U, RIVER+3.4), uses=(('edge', (-1.85*U, RIVER+1.3), (1.6, .8)),)),
    QuayEast=strip('QuayEast', (5.6*U, RIVER+.75, 9.0*U, RIVER+4.2), Q, 'The fishers\' end of the quay', 'The boats tie up here, and the catch is sorted on the stones.', 'the boatman', walk=(7.3*U, RIVER+3.4), uses=(('edge', (7.0*U, RIVER+1.3), (1.6, .8)),)),
    MiddleStreet=strip('MiddleStreet', (-1.9*U, Y2-2.0, 3.0*U, Y2-.16), Z1, "Before the elder's house", 'The street over the roofs, where the elder\'s sister weaves.'),
    CookEdge=strip('CookEdge', (-10.7*U, Y2-2.15, -4.6*U, Y2-.10), Z1, "Before the cooks' row", 'Food is laid out in the sun here before it goes to the pots.', walk=(-7.6*U, Y2-1.75), uses=(('dry', (-9.5*U, Y2-1.0), (1.9, .9)), ('sort', (-6.1*U, Y2-1.0), (1.9, .9)))),
    RoofEdge=strip('RoofEdge', (-10.6*U, Y1+4.6, -6.4*U, Y1+6.4), Z1, 'The edge of the street', 'Roots and washing dry in the sun between the beds.', walk=(-10.2*U, Y1+5.9), uses=(('dry', (-9.1*U, Y1+5.6), (1.9, .9)),)),
    ShrineCourt=strip('ShrineCourt', (4.75*U, Y3+.3, 7.5*U, Y3+6.2-2.5*U-.3), Z1+S, "The spring's court", 'What people bring to the spring stands along its first step.'))
