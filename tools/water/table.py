"""Writes kits/core/lite/held_water.json, the held moving pieces a kit places, from the measured tables of the water lane.

    python tools/water/table.py

One row a piece, in the game's units: its id, what it costs, its lip and foot, and for every sheet the outline at each height, the way
and speed its pattern runs, the size of one tile, the seconds of its loops and how strong its top, middle and foot are. Nothing in
it is typed by hand. lite/water.py shapes lips and basins from it and the explorer draws its stand-ins from it."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; M = ROOT/'docs/identities/water/measured'; OUT = ROOT/'kits/core/lite/held_water.json'
# piece: (what it is, the base that is placed)
WANT = {
    'fxwaterfallthin128x128': ('fall', 'FXWaterfallThin128x128'), 'fxwaterfallthin256x128': ('fall', 'FXWaterfallThin256x128'),
    'fxwaterfallthin512x64': ('fall', 'FXWaterfallThin512x64'), 'fxwaterfallthin512x128': ('fall', 'FXWaterfallThin512x128'),
    'fxwaterfallthin2048x128': ('fall', 'FXWaterfallThin2048x128'), 'fxwaterfallthin2048x512': ('fall', 'FXWaterfallThin2048x512'),
    'fxwaterfallthin3096x256': ('fall', 'FXWaterfallThin3096x256'), 'fxwaterfallthin4096x256': ('fall', 'FXWaterfallThin4096x256'),
    'fxwaterfallthinsheet': ('fall', 'FXWaterfallThinSheet'), 'fxwaterfallbodytall': ('fall', 'FXWaterfallBodyTall_static'),
    'fxwaterfallbodytall02': ('fall', 'FXWaterfallBodyTall02_static'), 'fxwaterfallbodyslope': ('fall', 'FXWaterfallBodySlope_static'),
    'fxwaterfallthinleak': ('leak', 'FXWaterfallThinLeak'), 'fxwaterfallthinspray2048': ('spray', 'FXWaterfallThinSpray2048'),
    'fxwaterjet00': ('spout', 'FXWaterJet00'), 'fxwaterjetlight': ('spout', 'FXWaterJetLight'), 'fxwaterjet_large01': ('spout', 'TG08_FXWaterJet_Large01'),
    'fxrapidsringheavy': ('ring', 'FxRapidsRingHeavy'), 'fxsplashheavy': ('ring', 'FXSplashHeavyWater'), 'fxsplashheavyfountain': ('ring', 'FXSplashHeavyFountain'),
    'fxsplashlargechurn': ('boil', 'FXLargeSplashChurnWater'), 'fxrapidsfallsline01': ('line', 'FXrapidsFallsLine01'),
    'fxrapids': ('foam', 'FXRapids'), 'fxrapids02': ('foam', 'FXRapids02'), 'fxrapidsbig01': ('foam', 'FXrapidsBig01'),
    'dlcfxfasterrapids01': ('foam', 'DLC1FXFasterRapids01'), 'fxwaterfallskirttallfront': ('skirt', 'FXWaterfallSkirtTallFront'),
    'fxwaterfallskirtslope': ('skirt', 'FXWaterfallSkirtSlope'), 'fxsplashsmallparticles': ('splash', 'FXSplashSmallParticles'),
    'fxsplashsmallparticleslong': ('splash', 'FXSplashSmallParticlesLong'), 'fxfloorsplash_small': ('splash', 'FXFloorSplash_Small'),
    'fxfloorsplash_large': ('splash', 'FXFloorSplash_Large'), 'fxdripssplash01': ('drop ring', 'FXDripsSplash01'),
    'fxdrips01': ('drip', 'FXDrips01'), 'fxdrips01tall': ('drip', 'FXDrips01tall'), 'fxdrips01_more_wider': ('drip', 'FXDrips01_More_Wider'),
    'fxslowdrip01': ('drip', 'FXSlowDrip01'), 'fxslowdrip01_largearea': ('drip', 'FXSlowDrip01_LargeArea'),
    'fxcreekflatlong01': ('creek', 'FXCreekFlatLong01'), 'fxmistlow01adjust': ('mist', 'FXMistLow01Adjust'),
    'water512x512': ('plane', 'Water512'), 'water1024': ('plane', 'Water1024'), 'water2048': ('plane', None), 'waterpuddle01': ('plane', 'WaterPuddleDefaultIntAnkleStill'),
}
# Black Marsh and Valenwood's copy of these asks for a sheet nobody ships (water-measured.md, C): not placed until that is cured.
SHUT = {'fxsplashlargechurn', 'fxsplashlargechurnnorapids', 'fxsplashlargechurnirkgnthand', 'fxwaterfallskirtslope', 'fxwaterfallskirtslopenomist', 'fxwaterfallbodyslope'}
WHITE = {'fxwhitewater01', 'fxwhitewater02', 'fxwhitewater', 'fxcloudroundtile'}


def form(x): a, b = x.split(':'); return f'{b}:{a}'
def rows(f): return [json.loads(l) for l in (M/f).read_text().splitlines()]
def stem(r): return r['model'].split('\\')[-1][:-4]


def sheet(s):
    t = {x['drives']: x for x in s.get('tracks', [])}; mv = s.get('moves', {}); tex = s.get('texture') or (s.get('textures') or [''])[0]; tex = tex.split('\\')[-1]
    q = dict(name=s['name'], lo=s['min'], hi=s['max'], triangles=s.get('triangles', 0), sheet=tex, look='solid' if s['shader'].startswith('BSLighting') and 'warp' not in s['name'].lower() else 'white' if tex in WHITE else 'warp' if 'cloudtileflat' in tex else 'drops' if 'dropripples' in tex or 'splash01sub' in tex else 'fluid')
    if s.get('outline'): q['outline'] = s['outline']
    if s.get('corner_alpha_top_mid_foot'): q['strong'] = s['corner_alpha_top_mid_foot']
    for k in 'vu':
        o, m = t.get(f'{k} offset'), mv.get(k)
        if o and o.get('per_second') is not None: run = round(o['stop']-o.get('start', 0), 3); q[k] = dict(loop=run, tiles=round(o['per_second']*run, 3), **(dict(tile=m['units_a_tile'], speed=m['units_per_second'], way=m['way']) if m else {}))
    if 'u scale' in t: q['stretch'] = t['u scale'].get('keys')
    if 'colour' in t: q['pulse'] = t['colour']['stop']
    return q


def main():
    held = {stem(r): r for r in rows('water-held.jsonl') if r['from'] == 'the game'}; deep = {stem(r): r for r in rows('water-models.jsonl')}; over = {p['piece']: p for p in rows('water-placed.jsonl') if p['what'] == 'height_over_water'}; lap = {p['piece']: p for p in rows('water-placed.jsonl') if p['what'] == 'next_piece_over_this_foot'}; out = {}
    for n, (kind, base) in WANT.items():
        r, h = deep[n], held[n]; b = next((x for x in r['bases'] if x['edid'] == base), None) or max(r['bases'], key=lambda x: x['placed'])
        q = dict(kind=kind, base=b['edid'], id=form(b['id']), draws=r.get('draws', 0), triangles=r.get('triangles', 0), sheets=[sheet(s) for s in r['sheets'] if not s.get('hidden') and s['name'] != 'EditorMarker'],
                 drops=[{k: p[k] for k in ('rate', 'life', 'speed', 'pull', 'size', 'from', 'at', 'way', 'declination', 'loop', 'max') if p.get(k) is not None} for p in r.get('particles', [])])
        if r.get('min'): q['lo'], q['hi'] = r['min'], r['max']
        if h.get('lip'): q['lip'], q['foot'] = h['lip'], h['foot']
        if h.get('swim_box'): q['wet'] = h['swim_box']
        if h.get('scaled'): q['scaled'] = [h['scaled'][k] for k in ('min', 'p10', 'median', 'p90', 'max')]
        if n in over: q['foot_over_water'] = [over[n][k] for k in ('p10', 'p25', 'p50', 'p75', 'p90')]
        if n in lap: q['next_over_foot'] = lap[n]['p50']
        if n in SHUT: q['shut'] = 'its copy in our game asks for a sheet nobody ships'
        out[n] = q
    OUT.write_text('{\n'+',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in out.items())+'\n}\n'); print(f'{len(out)} pieces, {OUT.stat().st_size//1000} kB')


if __name__ == '__main__': main()
