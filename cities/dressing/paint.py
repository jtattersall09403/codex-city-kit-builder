"""python cities/dressing/paint.py [make ...]     The kit's four sheets, one for each make, into work/dressing/maps.

Every make has one sheet of 1024 over two metres, and every sheet has the same rows (ROWS), so a shape is drawn once and any make
can wear it. The rows are cut from the shared painters in kits/core/sheets. Only clay, bone, shell, plain cloth and sawdust are drawn here.
Everything runs along U. Cloth, clay and shell are pale on purpose: the colour a piece wants is laid on them by vertex colour.
"""
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from sheets import fibre, field, metal, wood                      # noqa: E402
from sheets.field import ease, mix, noise                         # noqa: E402
from sheets.masonry import lin                                    # noqa: E402

OUT = ROOT/'work/dressing/maps'
METRES, N = 2., 1024
MAKES = dict(arg='ArgDreMarsh', imp='ArgDreOak', dun='ArgDreRed', poo='ArgDreDrift')
WOOD = dict(board0=.22, board1=.22, paint=.16, beam0=.13, beam1=.13, end=.125)
REST = dict(reed=.12, mat=.17, cane=.18, rope=.06, braid=.07, bark=.05, cloth=.10, dust=.05, clay=.10, bone=.045, shell=.025, strap=.045)
ROWS = {**WOOD, **REST}
assert abs(sum(ROWS.values())-METRES) < 1e-6, sum(ROWS.values())


def rows():
    """Share of the sheet from its top, drawn in by three texels so that no neighbour shows from far off."""
    y, out = 0., {}
    for k, h in ROWS.items():
        e = 0. if k == 'end' else .006 if h > .1 else .003
        out[k] = ((y+e)/METRES, (y+h-e)/METRES); y += h
    return out


W, F = wood.Wood, fibre.Fibre
LOOK = dict(
    arg=dict(wood=W(base=(122, 94, 62), grey=.22, wear=.45, checks=.35, knots=6, tool='adze', joints=False, depth=.75, seed=21),
             bark=W(base=(84, 66, 48), grey=.35, wear=.3, checks=1.5, knots=4, rings=90., tool='adze', joints=False, depth=1.1, seed=22),
             fibre=F(straw=(178, 150, 92), cane=(166, 136, 80), rope=(150, 122, 80), dark=(56, 44, 28), dye=(128, 62, 40), age=.12, weave='lozenge', strand=.013, depth=.8, seed=5),
             paint=((132, 62, 42), .34), clay=(158, 110, 80), metal=metal.of(metal.BRONZE, green=.5)),
    imp=dict(wood=W(base=(122, 86, 56), grey=.10, wear=.32, checks=.15, knots=2.5, rings=110., tool='planed', joints=False, depth=.45, seed=5),
             fibre=F(straw=(170, 140, 90), cane=(150, 112, 68), rope=(158, 134, 96), age=.2, weave='twill', strand=.012, depth=.8, seed=7),
             paint=((92, 122, 104), .34), clay=(168, 120, 88), metal=metal.IRON),
    dun=dict(wood=W(base=(94, 42, 33), grey=.05, smoke=.12, wear=.30, checks=.10, knots=1.5, rings=150., tool='planed', joints=False, depth=.45, seed=33),
             fibre=F(straw=(150, 118, 72), cane=(120, 78, 48), rope=(128, 96, 66), dark=(44, 26, 20), dye=(108, 34, 28), age=.08, weave='twill', strand=.012, depth=.8, seed=11),
             paint=((44, 26, 24), .10), clay=(140, 96, 82), metal=metal.of(metal.BRONZE, rub=.7, skinned=.3)),
    poo=dict(wood=W(base=(118, 98, 76), grey=.72, wear=.55, checks=1.1, knots=7, tool='sawn', joints=False, depth=.95, seed=44),
             bark=W(base=(120, 102, 82), grey=.85, wear=.6, checks=1.3, knots=5, tool='adze', joints=False, depth=1., seed=45),
             fibre=F(straw=(150, 130, 92), cane=(132, 108, 76), rope=(142, 124, 96), age=.55, wet=.12, weave='plain', strand=.016, depth=.85, seed=13),
             paint=((98, 116, 122), .62), clay=(158, 122, 96), metal=metal.of(metal.IRON, rust=.8)))


def f(seed, lo, hi, beta=1., stretch=1.):
    return noise(seed, lo, min(hi, N//2), beta, stretch, shape=(N, N))


def painted(c, h, s, colour, worn, seed, line=None):
    """Old paint over a board: brushed along the grain, gone from the raised fibre, with a small step at every flake."""
    big, chip, brush = f(seed, 2, 26, 1.2, .35), f(seed+1, 20, 260, .8, .25), f(seed+2, 2, 300, .5, .03)
    on = ease(.75*big+.65*chip+.25*brush, -2.2+3.1*worn-.12, -2.2+3.1*worn+.12)
    coat = lin(colour)*(1+.10*brush+.10*big)[..., None]
    return mix(c, coat, .94*on), h*(1-.6*on)+.0004*on, s*(1-on)+on*(.16+.10*(line is not None))


def own(look, seed):
    """Clay, bone, shell and cloth, each over a whole sheet; compose() cuts a row out of each."""
    y = (np.arange(N, dtype='f4')[:, None]+.5)/N*METRES; x = (np.arange(N, dtype='f4')[None]+.5)/N*METRES
    big, mid, fine = f(seed+3, 2, 14, 1.4), f(seed+4, 12, 120, 1.), f(seed+5, 90, 500, .3)
    turn, wash = f(seed+11, 3, 200, 1., .02), f(seed+12, 2, 16, 1.5, .30)  # streaks the wet hand drew as the pot turned; the slip's own cloudiness
    ring = f(seed+6, 30, 500, .8, .012)                                 # the potter's fingers: lines that run round the pot
    c = lin(look['clay'])*(1+.030*ring+.06*turn+.08*wash+.02*fine)[..., None]
    c = mix(c, lin((70, 50, 40)), .35*ease(wash+.4*turn, 1.1, 2.6)); c = mix(c, lin((196, 168, 138)), .20*ease(turn-.4*wash, 1.6, 3.2))
    clay = field.develop(c, .00022*ring+.00022*turn+.00010*fine, np.clip(.12+.03*big, .04, .3), METRES, 'plaster', .15)
    grain = f(seed+7, 4, 500, .6, .03)
    c = lin((206, 190, 154))*(1+.09*grain+.08*big)[..., None]; c = mix(c, lin((120, 88, 52)), .55*ease(grain+.5*big, 1., 2.4))
    bone = field.develop(c, .0003*grain, np.clip(.30+.05*mid, .1, .5), METRES, 'plaster', .5)
    band = np.sin(2*np.pi*(y*180+.5*big+.15*mid))
    c = lin((226, 206, 190))*(1+.06*band)[..., None]; c = mix(c, lin((120, 168, 160)), .40*ease(big+.4*band, .0, 1.5)); c = mix(c, lin((214, 140, 136)), .40*ease(-big+.3*band, .2, 1.6))
    shell = (c, .0002*band+.0001*mid, np.clip(.55+.1*band, 0, 1))
    k = 2*np.pi*N/5
    warp, weft = np.sin(k*x/METRES), np.sin(k*y/METRES); slub = f(seed+8, 3, 400, .5, .02)+f(seed+9, 3, 400, .5, 50.)
    fold = f(seed+10, 2, 14, 1.2, 9.)
    c = lin((214, 202, 176))*(1+.05*warp*weft+.055*slub+.05*fine+.10*fold)[..., None]; c = mix(c, lin((150, 128, 96)), .30*ease(big+.4*mid, .6, 2.2))
    cloth = (c, .0006*fold*3+.00016*slub+.00012*warp*weft, np.full((N, N), .04, 'f4'))
    speck, clump = np.random.default_rng(seed+13).standard_normal((N, N)).astype('f4'), f(seed+14, 40, 300, .4)
    speck = speck+.6*(np.roll(speck, 1, 0)+np.roll(speck, 1, 1)); speck /= speck.std(); c = lin((206, 188, 150))*np.clip(1+.26*speck+.12*clump, .25, 1.6)[..., None]      # sawdust: grain by grain, pale and dark
    dust = (c, .0011*speck+.0010*clump, np.full((N, N), .03, 'f4'))
    return dict(clay=clay[:3], bone=bone[:3], shell=shell, cloth=cloth, dust=dust)


def sheet(make):
    q = LOOK[make]; seed = 100*list(MAKES).index(make)+31
    table = {**WOOD, 'beam9': METRES-sum(WOOD.values())}
    c, h, s, _ = wood.timber(q['wood'], N, METRES, table); C, H, S = c.copy(), h.copy(), s.copy()
    at = lambda k, t=ROWS: (lambda y: (round(y/METRES*N), round((y+t[k])/METRES*N)))(sum(v for j, v in t.items() if list(t).index(j) < list(t).index(k)))
    if 'bark' in q:
        b = wood.timber(q['bark'], N, METRES, table); a, z = at('beam1')
        for A, B in zip((C, H, S), b): A[a:z] = B[a:z]
    a, z = at('paint')
    p = painted(c, h, s, *q['paint'], seed, line=make == 'dun' or None)
    for A, B in zip((C, H, S), p): A[a:z] = B[a:z]
    fb = fibre.fibre(q['fibre'], N)
    for k in ('reed', 'mat', 'cane', 'rope', 'braid', 'bark'):
        a, z = at(k); a2, z2 = at(k, fibre.ROWS); o = 0 if k in ('rope', 'braid', 'bark') else (z2-a2-(z-a))//2
        z2 = a2+o+z-a
        for A, B in zip((C, H, S), fb): A[a:z] = np.broadcast_to(B, A.shape)[a2+o:z2]
    for k, r in own(q, seed).items():
        a, z = at(k)
        for A, B in zip((C, H, S), r): A[a:z] = np.broadcast_to(B, A.shape)[300:300+z-a]
    m = metal.pair(q['metal'], metal.of(q['metal'], seed=9), N) if 'n' in metal.pair.__code__.co_varnames[:3] else metal.pair(q['metal'], metal.of(q['metal'], seed=9))
    a, z = at('strap'); r0, r1 = metal.rows(0)['strap']; r0, r1 = round(r0*N), round(r1*N)
    def small(A):                                                        # the strap's row, a quarter its size, four times along the sheet
        A = np.broadcast_to(np.asarray(A, 'f4'), m[0].shape[:2]+np.shape(A)[2:])
        A = A[r0:r1].reshape(r1-r0, N//4, 4, -1).mean(2); i = np.linspace(0, r1-r0, z-a+1).astype(int)
        A = np.stack([A[u:max(v, u+1)].mean(0) for u, v in zip(i, i[1:])]); return np.concatenate([A]*4, 1)
    C[a:z] = small(m[0]); H[a:z] = small(m[1])[..., 0]; S[a:z] = small(m[2])[..., 0]
    return C, H, S


def one(make):
    sig = hashlib.md5(Path(__file__).read_bytes()+b''.join((ROOT/f'kits/core/sheets/{k}.py').read_bytes() for k in ('wood', 'fibre', 'metal', 'field'))).hexdigest()
    k = MAKES[make]; mark = OUT/f'{k}.key'
    if mark.exists() and mark.read_text() == sig: return
    C, H, S = sheet(make); field.save(OUT, k, C, H, S, METRES)
    (OUT/f'{k}.png').write_bytes((OUT/f'{k}_d.png').read_bytes()); mark.write_text(sig); return k


def main(want=()):
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex: print('painted', [k for k in ex.map(one, want or MAKES) if k])


if __name__ == '__main__':
    main(sys.argv[1:])
