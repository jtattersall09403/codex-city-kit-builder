"""Fixed street pieces: doors, lamps, cloths, stalls, cranes, boats, roof terraces."""
import math
import numpy as np
from shapely.geometry import Polygon, Point
import skins, rig, rigging, plan, walls, wares
from skins import OPEN, TRIM, RELIEF, CLOTH, cell
from lite.mesh import Mesh, Face, inset

SQ = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])


def cloth(m, q, c, sag=.25, n=4, valance=.34, col=1., ties=True):
    """A heavy cloth: q = back-left, back-right, front-right, front-left (seen from above, front to -y). It bellies between its ties, the free edge swags from tie to tie, and cords hold it down."""
    q = np.asarray(q, float); wide = float(np.linalg.norm(q[1]-q[0])); k = max(2, round(wide/1.15)); S = np.linspace(0, 1, 3*k+1); T = np.array([0, .3, .65, 1.]); swag = lambda s: np.abs(np.sin(np.pi*s*k)); g0 = lambda s, t: (1-t)*((1-s)*q[0]+s*q[1])+t*((1-s)*q[3]+s*q[2])
    g = np.array([[g0(s, t)-[0, 0, sag*4*s*(1-s)*(.4+.6*t)*(1-t*.6)+.13*swag(s)*t+.16*math.sin(math.pi*t)] for s in S] for t in T]); L = wide/4; uv = np.array([[(s, .985-.62*t) for s in S] for t in T]); U = cell(CLOTH[c], uv); shade_ = (1.04-.20*swag(S)*T[:, None])[..., None]*np.ones(3)*col
    m.grid('cloth', g, U, shade_, True, False); m.grid('cloth', g-[0, 0, .015], U, .55*shade_, True, True)
    f = g[-1]; d = np.array([[0, -.05*math.sin(9*s), -valance*(1+.12*math.sin(7*s+1))] for s in S]); k_ = np.stack([f, f+d*.5+[0, .02, 0], f+d]); V = cell(CLOTH[c], np.array([[(s, v) for s in S] for v in (.365, .18, .0)])); m.grid('cloth', k_, V, shade_[-1][None]*np.array([1., .95, .9])[:, None, None], True, True); m.grid('cloth', k_+[0, .012, 0], V, .6*shade_[-1][None], True, False)
    if ties:
        for i in range(k+1): p = g[-1][3*i]; m.beam('wood', p+[0, 0, .03], p-[0, .0, .16], .035, .035, .5)


def lantern(m, p, s=1.):
    p = np.asarray(p, float); m.lathe('openings', p, [(.09*s, 0), (.13*s, .1*s), (.13*s, .32*s), (.07*s, .42*s)], 6, 1., wraps=1); uv = m.parts['openings'][-1]
    P, U, C, N = m.parts['openings'].pop(); V = np.stack([U[..., 0]*6-np.floor((U[..., 0]*6).min(1, keepdims=True)+1e-6), np.clip((P[..., 2]-p[2])/(.42*s), 0, 1)], -1); m.parts['openings'].append((P, np.asarray(cell(OPEN['win_grille'], V.reshape(-1, 2)*[.5, .9]+[.03, .05])).reshape(V.shape), C, N)); m.lathe('gilt', p+[0, 0, .4*s], [(.19*s, 0), (.17*s, .03*s), (.07*s, .11*s), (.03*s, .2*s)], 6, np.array([.45, .8, .9, 1.])); m.lathe('gilt', p-[0, 0, .04*s], [(.0, -.05*s), (.11*s, .0), (.145*s, .06*s), (.09*s, .06*s)], 6, np.array([.5, .6, .9, .6]))


def brass(m):
    """Lamp brackets and bowls take their brass from the bands of the gate leaf, on the openings sheet."""
    if 'gilt' in m.parts and 'openings' in m.parts:
        a, b, c, d = OPEN['gate']
        for P, U, C, N in m.parts.pop('gilt'): m.tris('openings', P, np.stack([a+(c-a)*(.06+.06*(U[..., 0] % 1)), b+(d-b)*(.075+.02*(U[..., 1] % 1))], -1), np.minimum(C*1.3, 1.), N)
    return m


def door(name):
    """Unit leaf: 1 wide, 1 high, scaled to its opening; looks to -y."""
    m = Mesh(); m.quad('openings', (-.5, 0, 0), (.5, 0, 0), (.5, 0, 1), (-.5, 0, 1), cell(OPEN[name], SQ)); m.quad('openings', (.5, .1, 0), (-.5, .1, 0), (-.5, .1, 1), (.5, .1, 1), cell(OPEN[name], SQ), .7); m.solid((0, .05, .5), (1, .1, 1)); return m


def tinted(m, c): return Mesh().add(m, tint=np.array(c)) or m


BED = .85          # metres across a fire bowl's bed


def plate(m, z, w, h):
    """The brass back of a bracket on the wall, pointed at both ends."""
    P = [(0, -h/2), (w/2, -h/2+w/2), (w/2, h/2-w/2), (0, h/2), (-w/2, h/2-w/2), (-w/2, -h/2+w/2)]; m.poly('gilt', [(x, -.025, z+y) for x, y in P], None, .75)
    for (a, b), (c, d) in zip(P, P[1:]+P[:1]): m.quad('gilt', (a, 0, z+b), (c, 0, z+d), (c, -.025, z+d), (a, -.025, z+b), None, .5)


def arm(m, P, r):
    """A forged bracket bent through its points in the plane of x: one bar, mitred at each bend, four sided, over a man's head."""
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; x = np.array([1., 0, 0]); n = np.cross(x, d); A = np.arange(5)*math.tau/4+math.pi/4; k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    G = P[:, None]+(np.linspace(1., .9, len(P))[:, None]*r)[..., None]*(np.cos(A)[None, :, None]*x+np.sin(A)[None, :, None]*n[:, None]); m.grid('gilt', G, np.stack(np.broadcast_arrays(np.arange(5)[None]/4., k[:, None]*4), -1), .8, True, True)


def lamps(K):
    """Three more wall lamps: a square glazed box, a temple bowl on chains, a reed gourd on a bent cane."""
    lit = lambda n: cell(OPEN[n], SQ)
    m = Mesh(); plate(m, -.1, .14, .46); m.beam('gilt', (0, 0, .02), (0, -.46, .02), .035, .05, .7, ends=True); arm(m, [(0, 0, -.3), (0, -.13, -.26), (0, -.24, -.14), (0, -.3, .0)], .026); m.beam('gilt', (0, -.4, 0), (0, -.4, -.1), .025, .025, .6)
    m.box('openings', (0, -.4, -.48), (.24, .24, .32), 0, 1., 1., 'bt', lit('win_grille')); m.box('gilt', (0, -.4, -.53), (.29, .29, .05), 0, .4); m.lathe('gilt', (0, -.4, -.16), [(.22, -.012), (.235, .012), (.11, .07), (.03, .15)], 4, np.array([.35, .8, .95, 1.]), phase=math.pi/4, smooth=False); m.box('gilt', (0, -.4, -.565), (.2, .2, .035), 0, .7); m.lathe('gilt', (0, -.4, -.64), [(.0, 0), (.035, .035), (.02, .08)], 6, .9); [m.beam('gilt', (x, -.4+y, -.49), (x, -.4+y, -.16), .022, .022, .85) for x in (-.12, .12) for y in (-.12, .12)]; K['WallLampBox'] = m
    m = Mesh(); plate(m, .1, .13, .34); arm(m, [(0, 0, .02), (0, -.12, .14), (0, -.3, .19), (0, -.42, .16), (0, -.44, .08)], .032); m.lathe('gilt', (0, -.42, .04), [(.0, 0), (.035, .03), (.0, .07)], 6, .9); [m.beam('gilt', (0, -.42, .1), (.17*math.cos(a), -.42+.17*math.sin(a), -.38), .012, .012, .8) for a in (.5, 2.6, 4.7)]
    for part, n, rim, inner in (('-', 9, .18, []), ('+', 12, .176, [(.165, .10)])):          # a wall inside the bowl, so its rim is not seen through; whatever looks for free ground knows the plainer bowl (scene.fitted)
        A = np.arange(n)*math.tau/n; m.lathe('gilt'+part, (0, -.42, -.56), [(.0, -.05), (.06, 0), (.165, .08), (.215, .19), (.18, .195)]+inner, 12, np.array([.7, .6, .72, 1.12]+([.9, .4] if inner else [.5]))); m.poly('openings'+part, [(rim*math.cos(a), -.42+rim*math.sin(a), -.39) for a in A], cell(OPEN['win_amber'], [(.5+.4*math.cos(a), .5+.4*math.sin(a)) for a in A]))
    m.lathe('openings', (0, -.42, -.385), [(.17, 0), (.10, .022), (.01, .03)], 9, 1., wraps=1); P, U, C, N = m.parts['openings'].pop(); m.parts['openings'].append((P, cell(OPEN['win_amber'], np.stack([.584+.03*np.cos(U[..., 0]*math.tau), .482+.03*(P[..., 2]+.4)/.2], -1)), C*1.1, N)); K['WallLampBowl'] = m
    m = Mesh(); q = [np.array([0, 0, -.2]), np.array([0, -.2, .06]), np.array([0, -.42, .08]), np.array([0, -.5, -.04])]; plate(m, -.2, .1, .2); arm(m, [*q, np.array([0, -.5, -.1])], .02)
    m.lathe('openings', (0, -.5, -.52), [(.05, 0), (.17, .11), (.17, .25), (.04, .44)], 8, 1., wraps=1); P, U, C, N = m.parts['openings'].pop(); V = np.stack([.1+.8*np.abs(((U[..., 0]*4) % 2)-1), np.clip((P[..., 2]+.52)/.44, .04, .96)], -1); m.parts['openings'].append((P, cell(OPEN['win_lattice'], V), C, N)); K['WallLampReed'] = m


def kit():
    K = dict(DoorDres=door('door_dres'), DoorPlank=door('door_wood'), DoorGreat=door('gate'), DoorTemple=tinted(door('gate'), (.72, .92, 1.1)), DoorOld=tinted(door('gate'), (.74, .86, .62)))
    m = Mesh(); h = door('door_wood'); m.add(h, (-.25, 0, 0), 0, (.49, 1, 1), np.array([1.15, .95, .8])); m.add(h, (.25, .1, 0), math.pi, (.49, 1, 1), np.array([1.15, .95, .8])); K['DoorWork'] = m
    m = door('gate'); g = Mesh().add(m, (0, 0, 0), 0, (3.4, 1.5, 4.2)); K['GateLeaves'] = g
    m = Mesh(); plate(m, -.12, .12, .42); arm(m, [(0, 0, -.02), (0, -.14, .1), (0, -.3, .15), (0, -.42, .12), (0, -.42, .02)], .026); arm(m, [(0, 0, -.26), (0, -.1, -.18), (0, -.17, -.02), (0, -.16, .1)], .018); lantern(m, (0, -.42, -.46)); K['WallLamp'] = m
    m = Mesh(); m.beam('gilt', (0, 0, 0), (0, 0, -.7), .03, .03, .5); lantern(m, (0, 0, -1.25), 1.3); K['HangLamp'] = m
    m = Mesh(); m.box('ashlar', (0, 0, 0), (.7, .7, .5), 0, .85, .85, 'b'); m.box('wood', (0, 0, .5), (.2, .2, 2.6), 0, .9, .85, 'b'); m.beam('wood', (-.5, 0, 3.0), (.5, 0, 3.0), .12, .14, .9, ends=True); lantern(m, (-.42, 0, 2.42), 1.25); lantern(m, (.42, 0, 2.42), 1.25); m.solid((0, 0, 1.4), (.5, .5, 2.8)); K['LampPost'] = m
    m = Mesh(); m.box('glyph', (0, 0, 0), (.95, .95, .9), 0, .9, .82, 'b'); A = np.arange(8)*math.tau/8; ash = cell(OPEN['dark'], [(.5+.4*math.cos(a), .5+.4*math.sin(a)) for a in A])          # a bare bed of ash: the game's flame lies on it
    for part, bed, inner in (('-', BED*.54, []), ('+', .43, [(.40, .30)])):          # with a wall inside it, so no gap shows round the ash; the goods are set down by the plainer bowl (scene.fitted)
        m.lathe('gilt'+part, (0, 0, .9), [(.16, 0), (.3, .14), (.52, .36), (.56, .46), (.46, .44)]+inner, 8, np.array([.45, .5, .6, .8]+([.6, .35] if inner else [.4]))); m.poly('openings'+part, [(bed*math.cos(a), bed*math.sin(a), 1.26) for a in A], ash, .9)
    m.solid((0, 0, .7), (.9, .9, 1.4)); K['FireBowl'] = m
    for c in ('wine', 'ochre', 'indigo', 'rust'):
        for s in (3, 5):
            m = Mesh(); w = s/2; cloth(m, [(-w, -.02, .2), (w, -.02, .2), (w, -1.7, -.45), (-w, -1.7, -.45)], c, .12)
            for g in (-1, 1): m.beam('wood', (g*w*.96, -.02, -.75), (g*w*.96, -1.66, -.46), .07, .08, .8)
            m.beam('wood', (-w, -1.68, -.45), (w, -1.68, -.45), .07, .08, .8); K[f'Awning{c.title()}{s}'] = m
        m = Mesh(); cloth(m, [(-1.9, 1.5, 3.0), (1.9, 1.5, 3.0), (1.9, -1.5, 2.55), (-1.9, -1.5, 2.55)], c, .22)
        for x in (-1.8, 1.8):
            for y, h in ((1.45, 3.05), (-1.45, 2.6)): rig.post(m, x, y, h, .14)
        rig.slab(m, (0, -1.1, .765), 3.2, .75, .09); m.solid((0, -1.1, .4), (3.2, .75, .8))
        for y, h in ((1.45, 2.97), (-1.45, 2.5)): rig.rail(m, (-1.95, y, h), (1.95, y, h), .09, .11)
        for x in (-1.4, 1.4): [rig.rail(m, (x+g*.0, -1.1+g*.27, 0), (x, -1.1+g*.27, .72), .09, .09, end='edge') for g in (-1, 1)]; rig.rail(m, (x, -1.42, .3), (x, -.78, .3), .06, .08)
        for x in (-1.8, 1.8):                                      # knee braces, pegged into post and rail
            g = -1 if x > 0 else 1
            for y, h in ((1.45, 3.05), (-1.45, 2.6)): rig.rail(m, (x, y, h-.62), (x+g*.56, y, h-.10), .07, .09)
        K[f'Stall{c.title()}'] = m
        m = Mesh(); cloth(m, [(-1.7, 1.3, 2.35), (1.7, 1.3, 2.35), (1.7, -1.3, 2.2), (-1.7, -1.3, 2.2)], c, .3)
        for x in (-1.62, 1.62):
            for y in (-1.22, 1.22): m.box('wood', (x, y, 0), (.11, .11, 2.4), 0, .85, 1., 'b')
        K[f'Pergola{c.title()}'] = m
    m = Mesh()                                      # palace pavilion: two-tier swept cloth roof
    for x in (-2.2, 0, 2.2):
        for y in (-1.6, 1.6): m.box('wood', (x, y, 0), (.2, .2, 3.4), 0, .8, .9, 'b')
    for z, k in ((2.5, 1.), (4.0, .78)):
        cloth(m, [(-3*k, 0, z+.95), (3*k, 0, z+.95), (3.3*k, -2.4*k, z+.25), (-3.3*k, -2.4*k, z+.25)], 'wine', .25); t = Mesh(); cloth(t, [(-3*k, 0, z+.95), (3*k, 0, z+.95), (3.3*k, -2.4*k, z+.25), (-3.3*k, -2.4*k, z+.25)], 'wine', .25); m.add(t, yaw=math.pi)
        for x in (-2.2*k, 2.2*k): m.box('wood', (x, 0, z), (.18, .18, 1.05), 0, .8, 1., 'b')
    K['Pavilion'] = m
    K['Crane'] = rig.crane()
    m = Mesh(); m.lathe('bark', (0, 0, 0), [(.2, 0), (.17, 6.4), (.05, 6.5)], 6, np.array([.5, 1., 1.])); wares.turn(m, 'rope', (0, 0, 5.64), [(.19, 0), (.245, .03), (.205, .075), (.245, .11), (.205, .155), (.245, .19), (.18, .23)], 8, math.tau*.24, np.array([.5, 1., .5, 1., .5, 1., .7]), v=[.1, .5, .9, .5, .1, .5, .9]); m.solid((0, 0, 3.2), (.36, .36, 6.4)); K['MooringPost'] = m
    m = Mesh(); m.box('ashlar', (0, 0, -.2), (.42, .42, 1.25), 0, .85, .75, 'b'); K['RoadPost'] = m
    m = walls.pylon(4.6, 3.4, 10.2, .60, .4, arch=(1.7, 4.6), through=False, wings=True, cap=.8); m.solid((0, 0, 4), (4.2, 3.1, 8)); K['StairPylon'] = m
    K['Skiff'] = boat(5.2, 1.35, .55, 0); s = boat(13.5, 4.0, 1.9, 1); K['Ship'] = s
    K['Bench'] = wares.bench()
    K['Well'] = rig.well()
    m = Mesh(); m.lathe('thatch', (0, 0, 0), [(1.5, 0), (1.55, .7), (1.1, 1.5), (.35, 2.0), (.02, 2.1)], 9); m.solid((0, 0, .9), (2.4, 2.4, 1.8)); K['GrainStack'] = m
    m = Mesh(); a, b, c = (.0, 0, 0), None, None; [m.box('plaster', (x, -.55, 0), (.4, .4, .46), 0, .9, 1.05, 'b') for x in (-1.3, 1.3)]; m.box('plaster', (0, 0, 0), (3., .7, .45), 0, .9, 1., 'b'); m.box('mud', (0, 0, .45), (2.8, .5, .02), 0, 1., 1., 'b'); K['Planter'] = m
    lamps(K); [brass(K[k]) for k in ('WallLampBox', 'WallLampBowl', 'WallLampReed', 'WallLamp', 'HangLamp', 'LampPost', 'FireBowl')]
    for k in ('WallLamp', 'WallLampBox', 'WallLampBowl', 'WallLampReed', 'HangLamp', 'LampPost'): skins.lamp(K[k])
    return K


def bunting(m, a, b, sag=2.2):
    """A line of small pennants between two points, each end tied to a stake that runs on into the wall, which leans away from it higher up."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b-a); n = max(6, int(L/1.9)); T = np.linspace(0, 1, n+1); P = [a+(b-a)*t-[0, 0, sag*4*t*(1-t)] for t in T]
    for i, (p, q) in enumerate(zip(P, P[1:])): m.quad('cloth', p-[0, 0, .55], q-[0, 0, .55], q, p, cell(CLOTH[['wine', 'ochre', 'rust'][i % 3]], [(0, 0), (.28, 0), (.28, .20), (0, .20)]))
    f = np.array([*(b-a)[:2], 0.]); f /= np.linalg.norm(f)
    for q, s in ((a, -1), (b, 1)): m.beam('timber', q-f*s*.10-[0, 0, .02], q+f*s*.65+[0, 0, .05], .07, .07, .8, ends=True)


def boat(L, B, D, rig):
    m = Mesh(); n = 9; S = np.linspace(-1, 1, n); w = lambda s: B/2*(1-abs(s)**2.6)**.7; sheer = lambda s: D*(.55+.45*s*s*(1.1 if s > 0 else .9)); keel = lambda s: -.45*D*(1-abs(s)**3); g = lambda s, t: np.array([s*L/2, t*w(s)*(1.0), sheer(s)])
    for q in (-1, 1):
        G = np.array([[np.array([s*L/2*(1 if k else .94), q*w(s)*[.0, .72, 1.][k], [keel(s), keel(s)*.35+sheer(s)*.2, sheer(s)][k]]) for k in (0, 1, 2)] for s in S]); U = np.array([[(s*L/4, k*.45) for k in (0, 1, 2)] for s in S]); m.grid('wood', G, U, np.array([[.4, .75, 1.]]*n), True, q < 0); I = G*[.96, .9, 1.]; I[:, 0, 2] += .12; m.grid('wood', I, U, .6, True, q > 0)
        for i in range(n-1):          # board between the two skins under the rail, or the sea shows there from a quay
            c = [G[i, 2], G[i+1, 2], I[i+1, 2], I[i, 2]]; m.quad('wood', *(c if q < 0 else c[::-1]), None, .8)
        for a, b in zip(S, S[1:]): m.beam('trim' if rig else 'wood', g(a, q)+[0, 0, .03], g(b, q)+[0, 0, .03], .1+.06*rig, .12+.08*rig, .9, (.38, .42) if rig else None)
    m.beam('wood', (L/2*.93, 0, -.35*D), (L/2+.05, 0, sheer(1)+.28*D), .16+.06*rig, .20+.10*rig, .75, ends=True); m.beam('wood', (-L/2*.95, 0, -.3*D), (-L/2-.03, 0, sheer(-1)+.10*D), .14+.06*rig, .16+.08*rig, .75, ends=True)          # stem and stern post, the planks' ends let into them
    if not rig:          # bottom boards clear of the waterline, or the sea lies inside her
        for x0, x1 in zip(S[1:-1], S[2:-1]): m.quad('wood', (x0*L/2, -w(x0)*.82, .10), (x1*L/2, -w(x1)*.82, .10), (x1*L/2, w(x1)*.82, .10), (x0*L/2, w(x0)*.82, .10), None, .62)
    if not rig: [m.box('wood', (x, 0, .22), (.24, w(x*2/L)*1.8, .05), 0, .9) for x in (-1.1, .2, 1.3)]
    if rig:
        m.poly('wood', [(L/2*.95, 0, D*.42)]+[(s*L/2*.93, w(s)*.9, D*.42) for s in S[1:-1]][::-1]+[(-L/2*.95, 0, D*.42)]+[(s*L/2*.93, -w(s)*.9, D*.42) for s in S[1:-1]], None, .8); m.solid((0, 0, D*.3), (L*.8, B*.8, D*.5)); m.lathe('bark', (.6, 0, D*.4), [(.17, 0), (.09, 10.5)], 6)
        a, b, c = np.array([3.9, 0, 3.6]), np.array([-2.9, 0, 10.6]), np.array([-4.7, 0, 3.]); m.beam('wood', a-(b-a)*.04, b+(b-a)*.04, .13, .13, .9, ends=True); rigging.lateen(m, a-[0, 0, .10], b-[0, 0, .10], c)
        for x, y in ((-1.4, 1), (-1.4, -1), (-3.1, 1), (-3.1, -1)): e_ = g(x*2/L, y*.97); m.beam('bark', (.6, y*.05, 10.35), e_, .035, .035, .8); m.box('wood', (*e_[:2], e_[2]-.04), (.12, .10, .16), 0, .7)          # shrouds only, made fast to blocks on her rail: a stay to the stem went through the yard, and one aft ended in the air
        for z in (6.75, 6.95, 7.15): m.lathe('bark', (.6, 0, z), [(.155, 0), (.18, .05), (.155, .1)], 7, .75)
        rigging.rope(m, c, (-5.9, .9, D+.1), .022, .15); z = D*.42          # the sheet; then a reed tilt aft, a thwart, and what she carries
        rigging.tilt(m, -5.6, -3.4, 1.12, z, .55, 1.45, 2); m.box('wood', (-2.6, 0, z+.36), (.30, 3.3, .06), 0, .95); [m.box('wood', (-2.6, y, z), (.10, .10, .36), 0, .8, 1., 'tb') for y in (-1.3, 0, 1.3)]; m.solid((-2.6, 0, z+.2), (.3, 3.3, .42)); m.box('wood', (3.9, 0, z+.36), (.30, 2.0, .06), 0, .95); [m.box('wood', (3.9, y, z), (.10, .10, .36), 0, .8, 1., 'tb') for y in (-.8, .8)]
        for k, (q, x, y, a_) in enumerate(((wares.crate(seed=1), 2.35, .55, .15), (wares.crate(seed=2), 2.30, -.32, -.1), (wares.sack(None, seed=3), 1.55, .95, 0.), (wares.sack('rice', seed=4), 1.62, .35, .8), (wares.laid(5), 1.55, -.55, .4), (wares.laid(6), 1.62, -1.05, .2), (wares.jar('sea', .84, .26, 1), 3.05, .30, 0.), (wares.jar('earth', .70, .23, 2), 3.10, -.35, 0.), (wares.coil(), -1.2, -.95, 0.), (wares.basket('greens', seed=2), -1.5, .95, 0.))): m.add(q, (x, y, z), a_)
        m.box('wood', (-6.72, 0, -.5), (.40, .10, D+.7), 0, .8, .8); m.beam('wood', (-6.7, 0, D+.25), (-5.3, 0, D+.42), .07, .08, .9, ends=True)
    return m


def terrace(h, rng=None):
    """What stands on a flat roof: cloth shade, planters, green. Returns placements."""
    P = np.array(h['poly']); A = h['area']; z = h['at'][2]; g = Polygon(P).buffer(0); r = plan.rnd(h['seed'], 'terrace'); out = []; free = g.buffer(-.55)
    if free.is_empty or A < 9: return out
    e = max(range(len(P)), key=lambda i: np.hypot(*(P[(i+1) % len(P)]-P[i]))); yaw = math.atan2(*(P[(e+1) % len(P)]-P[e])[::-1]); used = []
    def put(name, rad, tries=40, sc=1., y=None):
        x0, y0, x1, y1 = free.bounds; f = free.buffer(-rad*.6)
        if f.is_empty: return
        for _ in range(tries):
            q = np.array([r.uniform(x0, x1), r.uniform(y0, y1)])
            if f.contains(Point(q)) and all(np.hypot(*(q-p)) > rad+s for p, s in used): used.append((q, rad)); out.append((name, (*q, z), yaw if y is None else y, sc)); return
    if A > 18 and r.random() < .92: put('Pergola'+['Wine', 'Wine', 'Rust', 'Ochre', 'Indigo'][int(r.integers(5))], 1.75)
    if A > 48: put('Pergola'+['Wine', 'Rust', 'Ochre'][int(r.integers(3))], 1.75)
    for _ in range(int(min(8, 2+A/9))): k = ['Shrub', 'BloomBush', 'PotPalm', 'PalmMid', 'TreeSmall', 'Cypress'][int(r.choice(6, p=[.25, .27, .24, .06, .1, .08]))]; put(k, .75, sc=float(r.uniform(.6, .72) if k in ('PalmMid', 'TreeSmall') else r.uniform(.8, 1.1)), y=float(r.uniform(0, 6)))
    return out
