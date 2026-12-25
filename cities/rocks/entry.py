"""Each kit's row in kits/register.json and its half page, cities/rocks/use/<id>.md, from what was built and counted.

    python cities/rocks/entry.py COUNTRY ...       after build.py and hand.py; then python tools/register.py page
"""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image
import kit
from scene import ROOT

HERE = Path(__file__).resolve().parent; K = kit.countries.KINDS
SAID = {        # name, look, places, own pieces, how it is used
    'rocks-mesa': ('Chixathe Mesa: chalk under a hard cap', 'Pale chalk cliffs in tall square joints and flat beds, under a dark hard cap that stands out over them; white dust and square blocks at the foot, and one leaning pillar', ('Chixathe Mesa',),
                   'a second level that stacks on the high run; the leaning pillar, 18.6 m, walked to 11 m', 'Set the high run, stack `Stack..` pieces on it as often as the cliff is high (10 m each), and lay `Cap..` on the last, 0.2 m down. The cap is another rock: never leave it off the top.'),
    'banks-mud': ('Mud banks of the mangroves and the bights', 'Low wet banks of brown and red delta mud: slick at the water, bound by roots at the lip, with crab holes, a drift line and the stranded roots of dead mangroves', ('Kotherra Mangroves', 'Topal Bay', 'the Althii isles', 'the bights'),
                  'slicks for the tide flat; stranded mangrove roots; a drift line', 'Set the bank with its ground line at the water. Lay `Slick` and `SlickSmall` before it so that the water covers their edges, and `Drift` along the high-water mark. There is no cliff, cap, scree, boulder, hollow, laid stone or landmark: the mud country has none.'),
    'rocks-black-coast': ('Black coast headlands', 'Dark grey-green rock broken in upright pillars and ribs, black with weed and barnacles to the tide line and pale with lichen above it; a spire, an arch and grey shingle', ('the headlands of Hatandros Bight', 'Skeith Isle'),
                          'a sea arch walked under and over; a cluster of broken pillars; a wave-cut ledge; a shingle beach; the spire, 26 m with a second broken tip, walked to 13 m', 'The wet band is painted up to 1 m over the ground line: put that line at low water. `SeaLedge` stands 0.45 m into the water, `Shingle` closes the clefts.'),
    'banks-river': ('River banks and falls', 'The cut bank of a river\'s bend: turf hanging over dark silt with a pale band and roots; gravel on the inside, flat ford stones, and a black-ledged fall', ('Nha-Enasa', 'the Tulmek Washes', 'the river gorges'),
                    'a point bar in two sizes; a ford; slumped turf; plunge rocks; the fall\'s lip and face, 27 m wide and 10.4 m high', 'Cut banks go on the outside of a bend, `PointBar` on the inside, `Ford` where the river runs straight. The fall is a run: any river cliff joins either end. Its water is the place\'s own.'),
    'rocks-root-bank': ('Root banks of the old jungle', 'Dark mossed rock and earth bound by thick roots that pour over the edge, part and braid down the face; moss where water drips', ('Murkwood', 'the Arnesian Jungle', 'Blackwood'),
                        'an arch of grown roots over a path; the rock in its roots, 14.5 m, walked to 10 m', 'The roots belong to the face: put a tree above a run and it looks as if they were its own. For loose boulders in the Arnesian river country take `tsonac-rocks`.'),
    'rocks-red-clay': ('Red clay rises', 'Not stone: red-brown clay cut by rain into flutes, gullies and pinnacles, with hard dark bands that stand out as ledges and slumps with their turf still on', ('Okuwun-Rahei', 'the clay rises of Hatandros Bight', 'the mounds of Nushara Bayou'),
                       'slumps; a mound; pinnacles; a clay arch; the great butte, 15 m, walked to 10 m', 'Hard bands lie at one height in every piece, so they run on from run to run: keep neighbours on one level. No laid stone: the clay country has none, its banks are shored with wattle and logs.'),
    'rocks-ridge': ('Grey ridges with tilted beds', 'Grey rock in thick beds all tipped one way, a steep broken side and a long shelving one, with orange, white and green lichen', ('Aunike Ridge', 'the Valley of Storms', 'the hills of Aphon Isle'),
                    'the shelving side in two widths, walked up; slabs tipped with the beds; the leaning tooth, 13.5 m, walked to 10 m', 'The beds tip down to the right of whoever faces a run. Keep the runs of one hill facing one way, `Slope..` on its other side, and set two runs face to face for a ravine.'),
}


def main(which):
    B = json.loads((HERE / 'draft/bases.json').read_text()); C = json.loads((HERE / 'draft/cost.json').read_text()); L = {r['model']: r['triangles'] for r in json.loads((HERE / 'draft/lod/lod.json').read_text())}; reg = ROOT / 'kits/register.json'; R = json.loads(reg.read_text()); (HERE / 'use').mkdir(exist_ok=True)
    head = subprocess.run(['git', 'rev-parse', '--short=8', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    for c in which or K:
        name, look, places, own, how = SAID[c]; w = f'ARGRok{K[c].word}'; n = kit.names(c); T = {k: C[w + k]['triangles'] for k in n}; pick = lambda *s: [T[k] for k in n if k.startswith(s)]; span = lambda v: f'{min(v):,} to {max(v):,}' if min(v) < max(v) else f'{v[0]:,}'; far = [L[B[w + k]['model']] for k in n if B[w + k]['model'] in L]; cliff = 'cliff' in K[c].has
        said = [('cliff runs, corners and ends', pick('Run', 'Out', 'In', 'End', 'Stack')), ('caps', pick('Cap')), ('scree, talus, fallen slab and small loose stones', pick('Scree', 'Talus', 'Fallen', 'Strew')), ('outcrops', [T[k] for k in n if k.startswith('Outcrop')]), ('boulders', pick('Boulder')), ('slabs', pick('Ledge', 'Shelf')), ('banks', pick('Bank')), ('banks held up', pick('Wattle', 'Logs', 'Laid')), ('ways up', pick('Steps', 'Ramp', 'Stair', 'Landing')), ('hollow', pick('Hollow')), ('landmark', pick('Landmark'))]; said[0] = (said[0][0], [T[k] for k in n if k.startswith(('Run', 'Out', 'In', 'End', 'Stack')) and not k.startswith('Outcrop')]); said = [(a, v) for a, v in said if v]
        cost = '; '.join(f'{a} {span(v)}' for a, v in said) + f' triangles; {len(far)} far models of {span(far)}; two sheets of 2,048 at most on a piece, one of them shared by all seven kits' if far else '; '.join(f'{a} {span(v)}' for a, v in said) + ' triangles; two sheets of 2,048 at most on a piece, one of them shared by all seven kits'
        what = ('cliff runs of 6, 10 and 16 m by 5 and 10 m high, corners and ends for each, caps, scree, talus, fallen slab, three outcrops, eight boulders of 0.5 to 5 m, two slabs, banks of 4 and 8 m by 0.8, 1.5 and 3 m, banks held by wattle' + (', laid stone' if 'Laid15' in n else '') + ' and logs, steps and landing, a stair up a cliff, a hollow' if cliff else 'banks of 4 and 8 m by 0.4, 0.8 and 1.5 m with corners, banks held by wattle and logs, steps, ramp and landing') + f'; its own: {own}'
        take = f'Copy the rows of cities/rocks/draft/bases.json that begin {w}, build the game files with `python cities/rocks/build.py`, and place by ground line: a piece\'s zero is the ground before it, `seat` says how much deeper it may go. Set a run\'s left end where the last one\'s right end is (`ends`: x, y, turn). {how} Half a page with pictures: cities/rocks/use/{c}.md'
        row = dict(id=c, name=name, kind='rocks', state='exported', look=look, picture=f'images/kits/{c}.jpg', repo='kits', branch='build/rocks', commit=head, folders=['cities/rocks'], first_place='rocks', places=list(places), models=[f'rocks:{w}'], pieces=f'{len(n)}: {what}', cost=cost, take=take, by='Rocks cloud session', updated='2026-12-24')
        i = next((j for j, r in enumerate(R['kits']) if r['id'] == c), None)
        if i is None: i = max(j for j, r in enumerate(R['kits']) if r['kind'] == 'rocks') + 1; R['kits'].insert(i, row)
        else: R['kits'][i] = row
        P = HERE / 'pictures'; front = P / f"{c}-{'front' if cliff else 'bank15'}.jpg"; Image.open(P / f'{c}-study.jpg').resize((1200, 720), Image.LANCZOS).save(ROOT / f'docs/images/kits/{c}.jpg', quality=82)
        study, mine = (Image.open(q).convert('RGB') for q in (HERE / f'studies/{c}.jpg', P / f'{c}-study.jpg')); h = 640; both = [q.resize((round(q.width * h / q.height), h), Image.LANCZOS) for q in (study, mine)]; pair = Image.new('RGB', (sum(q.width for q in both) + 12, h), 'white'); pair.paste(both[0], (0, 0)); pair.paste(both[1], (both[0].width + 12, 0)); pair.save(P / f'{c}-pair.jpg', quality=82)
        grid = '\n'.join(f'| {a} | {len(v)} | {span(v)} |' for a, v in said)
        (HERE / f'use/{c}.md').write_text(f'''# {name}

{look}. For {', '.join(places)}.

![Its pieces together, with a person](../pictures/{c}-study.jpg)
![A stretch of it](../pictures/{front.name})
![The same from 200 metres](../pictures/{c}-far.jpg)

1. Take the rows of `cities/rocks/draft/bases.json` that begin `{w}`. A piece's zero lies on the ground line before it; `seat` is how many metres deeper it may be sunk, `ends` where the next piece begins (x, y, turn), `grows` where a plant may stand.
2. Set runs end to end, turned up to 20 degrees at a joint; `Bank4x..` and `Bank8x..` die away at both ends, so set them 1.2 m into what stands beside them and a hand behind its line (1.8 m, and 0.8 m behind, where the bank is 3 m high); `Out` and `In` take 60 degrees and up to 20 more at each end. Bring your ground up behind the top edge, and down to the ground line before the foot.
3. Finish it: an `End` where a cliff stops, scree or blocks on the longest joints, boulders sunk by a tenth of their height, never two alike side by side. The loose grass in the pictures is the game's own, drawn in: no piece has it, so let grass grow on the ground you bring up behind.
4. {how}

| Pieces | How many | Triangles |
| --- | --- | --- |
{grid}

Its study and the kit's own pieces from the same eye: ![pair](../pictures/{c}-pair.jpg)
''')
    reg.write_text(json.dumps(R, indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__': main(sys.argv[1:])
