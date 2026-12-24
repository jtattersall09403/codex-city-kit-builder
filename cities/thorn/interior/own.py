"""Whose hand made a room's furniture: a Dres joiner, a marsh family, the watch, or the makers of the city's halls (furniture.py)."""
import json
from functools import lru_cache
from pathlib import Path
MADE = Path(__file__).resolve().parents[3]/'kits/core/furnish/made/thorn.json'
HALLS = {'ThornPalace', 'MerchantHall', 'SaintRoris', 'SaintRorisReturn1', 'Ulvarys', 'ConclaveOne', 'HlaaluHouse'}
DYES = {'reed bed': ('reed bed', 'reed striped bed', 'reed wine bed'), 'dres bed': ('dres bed', 'dres wine bed')}          # no two beds of a room alike
ANY = {'store barrel': 'thorn barrel', 'crate': 'thorn crate', 'tall jar': 'thorn tall jar', 'wide jar': 'thorn wide jar', 'lidded basket': 'thorn lidded basket', 'wide basket': 'thorn wide basket', 'firewood': 'thorn firewood', 'short firewood': 'thorn short firewood', 'washstand': 'thorn washstand', 'scroll chest': 'thorn coffer',
       'arms rack': 'thorn arms rack', 'screen': 'thorn screen', 'wardrobe': 'thorn wardrobe', 'drying rack': 'thorn drying rack', 'loom': 'loom', 'great rug': 'thorn great rug', 'drawer shelf': 'dres drawer shelf', 'scroll shelf': 'dres lattice shelf', 'strong chest': 'dres strapped chest'}
HAND = dict(
    dres={'small table': 'dres small table', 'work table': 'dres work table', 'round table': 'dres round table', 'desk': 'dres desk', 'stool': 'dres stool', 'chair': 'dres chair', 'back bench': 'dres settle', 'bench': 'dres bench', 'open shelf': 'dres dresser', 'long shelf': 'dres sideboard', 'household chest': 'dres carved chest', 'sleeping pallet': 'dres bed', 'low bed': 'dres low bed',
          'rush rug': 'thorn rug', 'wall shelf': 'dres wall shelf', 'cloak pegs': 'dres pegs', 'woven panel': 'thorn hanging', 'flat basket': 'thorn small hanging'},
    reed={'small table': 'reed small table', 'work table': 'reed work table', 'round table': 'reed round table', 'desk': 'reed small table', 'stool': 'reed stool', 'chair': 'reed stool', 'back bench': 'watch settle', 'bench': 'watch bench', 'open shelf': 'reed shelf', 'long shelf': 'reed long shelf', 'household chest': 'reed painted chest', 'sleeping pallet': 'reed bed', 'low bed': 'reed bed',
          'rush rug': 'reed rug', 'wall shelf': 'reed wall shelf', 'cloak pegs': 'reed pegs', 'woven panel': 'reed woven panel', 'flat basket': 'reed flat basket', 'woven star': 'reed star', 'scroll shelf': 'reed shelf', 'great rug': 'reed rug'},
    watch={'small table': 'watch small table', 'work table': 'watch work table', 'round table': 'watch work table', 'desk': 'watch small table', 'stool': 'watch stool', 'chair': 'watch stool', 'back bench': 'watch settle', 'bench': 'watch bench', 'open shelf': 'watch open shelf', 'long shelf': 'watch shelf', 'household chest': 'watch locker', 'sleeping pallet': 'watch bunk', 'low bed': 'watch bunk',
           'rush rug': 'reed rug', 'wall shelf': 'watch wall shelf', 'cloak pegs': 'watch pegs', 'woven panel': 'thorn hanging', 'flat basket': 'thorn small hanging', 'woven star': 'thorn small hanging'})
HAND['hall'] = dict(HAND['dres'], **{'small table': 'hall small table', 'work table': 'hall work table', 'round table': 'hall round table', 'desk': 'dres desk', 'stool': 'hall chair', 'chair': 'hall chair', 'open shelf': 'dres lattice shelf', 'household chest': 'hall chest', 'rush rug': 'hall rug', 'woven panel': 'hall hanging'})


@lru_cache
def made(): return json.loads(MADE.read_text())['pieces'] if MADE.exists() else {}
def like(n): return made().get(n, {}).get('like', n)          # the held piece a made one takes the place of: the word the rest of the code knows


def hand(rec):
    """One hand a house. A mixed house has what each of its people brought."""
    roles = {q['role'] for q in rec['reserves']}; b = rec['building'] or rec['shell']
    if roles & {'watch bunk', 'arms rack', 'guard post', 'cell'} and b not in HALLS or b == 'OldKeep' or rec['shell'].startswith('OldKeep'): return 'watch'
    if rec['shell'] in HALLS or b in HALLS: return 'hall'
    lives = rec['built']['lives']; return 'reed' if lives == 'Saxhleel' else 'dres' if lives == 'Dunmer' else 'mixed'


def choose(name, h, n=0):
    """The made piece for the held word `name` in a house of hand h; n turns a mixed house from one hand to the other."""
    if h == 'mixed': h = ('dres', 'reed', 'dres')[n % 3] if name in ('stool', 'chair', 'flat basket', 'woven panel', 'sleeping pallet', 'low bed', 'rush rug', 'household chest') else 'dres' if n % 2 or name not in ('wall shelf', 'cloak pegs') else 'reed'
    v = HAND[h].get(name) or ANY.get(name); v = DYES[v][n % len(DYES[v])] if v in DYES else v; return v if v in made() else name
