"""What stands and lies in the hall of the spring. A place people come to for clean water: jars to fill, a bench to set them on, a chest somebody hid. Loose things are items a player can take."""
import json

import kits
from kits import ROOT

HELD = json.loads((ROOT/'kits/core/furnish/held.json').read_text())['things']; ids = lambda *n: [next(i for i, v in HELD.items() if v['name'] == k) for k in n]
t = lambda id, piece, role, put, why, **k: dict(id=id, piece=piece, role=role, put=put, why=why, **k)
goods = lambda id, put, kind, owner, amount, why, *items: dict(id=id, role='goods', put=put, goods=kind, owner=owner, amount=amount, why=why, items=ids(*items))
S, M = 'zone:S', 'zone:M'
wall = lambda w, z, a: {'against': w, 'in': z, 'along': a}
HALL = dict(kind='works', things=[
    t('jar-1', 'great urn', 'store', wall('s', S, .040), 'filled and left to be fetched when it is cooler'), t('jar-2', 'painted urn', 'store', wall('s', S, .135), 'the same household\'s second jar'),
    t('jar-4', 'murk jar', 'store', wall('n', M, .5), 'a jar for the marsh side, stopped with wax'), t('basket', 'net basket', 'store', wall('s', S, .28), 'let down into the cistern to keep food cool'), t('stool', 'stool', 'seat', wall('w', S, .52), 'whoever waits for a jar to fill sits here'),
    t('casks', 'stack of small casks', 'store', wall('s', S, .685), 'casks for the boats, rinsed and stacked'), t('jars', 'stack of jars', 'store', wall('s', S, .955), 'spare jars, mouths down'), t('deep', 'deep basket', 'store', wall('s', S, .875), 'wet moss to pack round a jar'),
    t('chest', 'small chest', 'container', wall('w', S, .22), 'a diver\'s, with what lay at the bottom of the well', owner='free', contents='salvage', lock=2, must=True), t('fish', 'fish basket', 'store', wall('w', S, .80), 'eels that came down with the spring'), t('lid', 'small lidded basket', 'store', wall('e', S, .66), 'cups and cords for the jars'),
    t('net', 'rope and net on a post', 'store', wall('e', S, .85), 'the net that strains leaves out of the cistern'), t('barrel', 'store barrel', 'store', wall('e', S, .12), 'drinking water for the quay'), t('tall', 'tall jar', 'store', wall('n', M, .22), 'left at the well\'s edge, half full'), t('wide', 'wide jar', 'store', wall('n', M, .80), 'for washing'),
    t('wicker', 'wicker basket', 'store', wall('e', S, .42), 'for carrying moss'),
    goods('bench-goods', {'on': 'bench'}, 'stores', 'free', 'full', 'dippers and cups, for anybody who is thirsty', 'ladle', 'bowl', 'beaker', 'ewer', 'bowl', 'beaker', 'dish', 'soap'),
    goods('shelf-goods', {'on': 'shelf'}, 'stores', 'free', 'full', 'what people leave here from one day to the next', 'pot', 'crock', 'bottle', 'bowl', 'napkin', 'crock', 'kettle', 'ladle'), goods('shelf-low', {'on': 'shelf-low0'}, 'stores', 'free', 'full', 'jars small enough to carry', 'crock', 'ewer', 'pot', 'crock', 'bottle', 'glazed pot'),
    goods('shelf-mid', {'on': 'shelf-low1'}, 'stores', 'free', 'full', 'moss and shells from the cistern', 'hanging moss', 'shell', 'shell', 'soap', 'dish', 'bottle')],
    left_free=[dict(id='s-wall', at=S, wall='s', why='bare stone over the jars, dark with splashing'), dict(id='e-wall', at=S, wall='e', why='the broken gutter leaks here: nothing is hung where it is wet'), dict(id='w-wall', at=S, wall='w', why='the stone head looks out over this end'), dict(id='m-n', at=M, wall='n', why='wet stone between the fall and the well'), dict(id='n-side', at=S, wall='n', why='open to the cistern'), dict(id='m-w', at=M, wall='w', why='the cistern\'s edge, kept clear to draw water'), dict(id='m-e', at=M, wall='e', why='the well\'s edge'), dict(id='m-s', at=M, wall='s', why='the way between the two')])
