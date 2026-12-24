"""Where the game's own signs and banners hang: a trade's cloth by its door, a faction's by its own door.

None is a model of ours. A row says whose it is, and gives the top of the cloth on a flat, clear piece of wall. `authority/README.md` says who gets one; Llaros Seloth's house gets none.
"""
import json, math
from pathlib import Path
import numpy as np
from lite import faces
SIGNS = {'WestForge.0.door': ('sign', 'smith'), 'DockTavern.0.door': ('sign', 'inn'), 'ResinShop.1.door': ('sign', 'alchemist'), 'ConclaveOne.0.door': ('sign', 'spell seller'), 'StoneMarket.0.door': ('sign', 'general trader'), 'HideStore.0.door': ('sign', 'hunter'),
         'MothCaptain.0.door': ('banner', 'Archwardens'), 'Cardruhn.0.door': ('banner', 'House Cardruhn')}
SIZES = (.8, 1.5), (.6, 1.1), (.5, .8)         # the largest that fits the wall there


def spot(p, d, w, h, least=.012, flat=.13, round_=7.):
    """The nearest clear, flat piece of wall beside a door: its top centre and its turn, or None. d is a door of buildings.json."""
    at = np.array(d['at'], float); f = np.array([*d['outward'], 0.]); f /= np.linalg.norm(f); u = np.array([-f[1], f[0], 0.]); refs = [r for r in p.refs if r[0] in p.pieces and r[0] != 'Hist']; T, _ = faces.world(p.pieces, refs, ()); S = faces._scene(T[np.abs(T.mean(1)-at).max(1) < round_])
    G = np.array([(a, b) for a in np.linspace(-w/2, w/2, 7) for b in np.linspace(-h, 0, 9)])
    for s in sorted((g*(d['width']/2+.25+w/2+.1*i) for i in range(28) for g in (-1, 1)), key=abs):
        for z in (3.1, 2.9, 2.7, 3.3, 3.6, 3.9):
            O = at+f*.9+u*(s+G[:, :1])+[0, 0, 1.]*(z+G[:, 1:]); t = S.run(O.astype('f4'), np.tile(-f, (len(O), 1)).astype('f4'), query='DISTANCE')
            if t.max() < 2.4 and np.ptp(t) < flat: return at+f*(.9-t.min()+least+.02)+u*s+[0, 0, z], math.atan2(f[0], -f[1])
    return None


def rows(p, world, turn):
    D = {d['id']: d for b in json.loads((Path(__file__).parents[1]/'buildings.json').read_text())['buildings'] for l in b['lots'] for d in l['doors']}; out = []
    for k, (role, who) in SIGNS.items():
        q, w, h = next(((q, w, h) for w, h in SIZES for q in [spot(p, D[k], w, h)] if q), (None, 0, 0)); assert q, ('no clear wall by the door for its sign', k)
        out.append(dict(role=role, **({'trade': who} if role == 'sign' else {'owner': who}), door=k, at=world(q[0]), turn=turn(q[1]), size=[w, h], why='flat on the wall by the door it speaks for'))
    return out
