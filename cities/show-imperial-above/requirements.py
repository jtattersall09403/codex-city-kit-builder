"""python cities/show-imperial-above/requirements.py     Write docs/identities/imperial-above/requirements.md: every part the places ask for above ground, who asks, who gives it, and which scene shows it."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
N = dict(LI='lilmoth', BP='blackrose-prison', GY='fort-gysilla', RK='rainbreaker-keep', RE='fort-reedmoth', RU='fort-rustmoth', SH='fort-shellmoth', SI='fort-silvermoth', SW='fort-swiftmoth', WI='fort-willowmoth', SO='southwatch-keep', CM='fort-chalkmoth', BW='aphon-belvedere',
         AN='agia-nero', HW='imperial-ruin-14-m109', TT='imperial-ruin-18-m112', MM='imperial-ruin-2-m109', BD='imperial-ruin-22-m105', CB='imperial-ruin-m19-m82', AS='imperial-ruin-m34-m96', ML='lighthouse-9-m114', SF='seafalls-lighthouse', TW='outpost-23-m64', MW='imperial-ruin-m17-m113', FD='imperial-ruin-m19-m74', WR='imperial-ruin-m23-m103')
# (part, family, places, given by, scenes: C cage watch, F flooded fort, L light, V drowned villas)
R = [
 ('Curtain wall by the bay, with a walk and merlons', 'fort', 'BP GY RU SH SI WI MM WR SW RE', 'made on the workings\' fort wall', 'F'),
 ('The same wall broken down in steps, and as a stump', 'fort', 'BP SI HW MM BD WR FD MW CB', 'a setting of the same piece', 'F'),
 ('Gatehouse, square, with a passage, portcullis and rooms over it', 'fort', 'BP GY SH SI WI MM WR CM SO SW', 'made', 'F'),
 ('Square tower, whole', 'fort', 'RU WI SH RK MM FD SO', 'made', 'F'),
 ('Square tower, torn open, its floors showing', 'fort', 'RU HW FD MM WR BP', 'a setting of the same piece', 'F'),
 ('Keep or strongroom: one thick square block', 'fort', 'GY RK SW SO BD RU', 'made: the square tower at another size', 'F'),
 ('Round drum, whole', 'fort', 'BP RE AN ML SF TW', 'the workings\' tower.drum', 'CL'),
 ('Round drum, broken or split', 'fort', 'BP AN MW TT SF', 'the workings\' tower.drum', 'L'),
 ('Barrack range against a wall, with doors and windows', 'fort', 'RU SH SI WI MM WR BP CM GY', 'made', 'F'),
 ('Slate or tile roof, whole and half fallen', 'fort', 'WI RU MM WR CB LI BW SH', 'the workings\' tower.roof; tiles made', 'FV'),
 ('Stair up to a wall walk', 'fort', 'RU WI SI BP WR RE SO', 'made', 'F'),
 ('Forge under a lean-to, its chimney on the wall', 'fort', 'GY RE RU SI WI WR BP MM SH', 'the forge is held; lean-to, hood and chimney made', 'F'),
 ('Buttress and battered foot', 'fort', 'RK SH RU WI SO BP', 'the workings\' tower.buttress', 'F'),
 ('Arch over water with shell or weed to the tide mark', 'fort', 'SH WR LI RK', 'made', 'FV'),
 ('Repairs in timber, reed and sail on the stone', 'mending', 'BP SI SW GY MW SF WR HW', 'made', 'FL'),
 ('Sail hood or sail roof on spars', 'mending', 'SW SF', 'made', 'L'),
 ('Timber loft or frame stood on a stump', 'mending', 'MW SI GY', 'made', 'L'),
 ('Creeper, root and growth on the wall', 'marsh', 'WR CB WI HW LI MM BP', 'library: climber, grown', 'FV'),
 ('Flooded yard with a bank before the doors', 'marsh', 'WR SI MM', 'made', 'F'),
 ('Stone stair round the outside of a tower', 'light', 'AS SF FD TT', 'made', 'L'),
 ('Lamp room with its lamp and openings', 'light', 'AS SF ML TT MW RK', 'made', 'L'),
 ('Ring storey to live in: kitchen, bunks', 'light', 'RE AN SF ML AS BP MW', 'made on the workings\' storey', 'L'),
 ('Brick shed or road-house, small, with one door', 'light', 'TT CB HW FD', 'made', 'L'),
 ('Stone or timber landing with mooring posts', 'light', 'RK GY SO BW ML LI SH', 'library: works.jetty; stone steps made', 'LV'),
 ('Iron cage in ribs and hoops, with a dome', 'watch', 'TW', 'made: the thing the watch is known by', 'C'),
 ('Floor grate and plank floor over a pit', 'watch', 'TW', 'made', 'C'),
 ('Ring of pit benches', 'watch', 'TW', 'made', 'C'),
 ('Pen with an iron gate, whole and bent outward', 'watch', 'TW BP SI WR', 'made', 'C'),
 ('Chain or bar across a road', 'watch', 'TW SI', 'made', 'C'),
 ('Well with its frame', 'watch', 'TW AN WI', 'the workings\' tower.wellhead', 'C'),
 ('Lookout scaffold or post', 'watch', 'TW BD MW SO', 'made', 'C'),
 ('Paved road with its edge and a milestone', 'watch', 'MM CB SI TW', 'made; the world\'s roads are the roads kit\'s', 'C'),
 ('Villa shell in three plans, its sheet of plaster lost in places', 'drowned', 'LI BW', 'made', 'V'),
 ('Villa window with shutters, over and under the water line', 'drowned', 'LI BW', 'made', 'V'),
 ('Loggia or verandah of columns', 'drowned', 'LI BW', 'made', 'V'),
 ('Walk over the roofs and between upper windows', 'drowned', 'LI BW SI', 'made', 'V'),
 ('Stair through a floor into a wet room', 'drowned', 'LI BP HW CB', 'made', 'V'),
 ('Rank of bronze pipes of the sunken shrine', 'drowned', 'LI', 'made', 'V'),
 ('Shrine niche of the Divines, kept or empty', 'civic', 'RK SH BW MW CB WR', 'made', 'FV'),
 ('Iron-strapped and barred door', 'fort', 'RE BD CM RK SW AN WR SH', 'the workings\' leaf_wood; bar made', 'FCL'),
 ('Long bench table, bunks, arms racks, peg rails', 'rooms', 'RE RU SH SI WI SO CM BP AN GY WR TW RK', 'the workings\' dress; held furniture', 'FC'),
 ('Hearth with a hood, in a square room', 'rooms', 'RU SH SW GY RK WI BW CM SO WR', 'made on lite/hearth', 'FV'),
 ('Strongroom or office with a desk and chests', 'rooms', 'RK SW BD GY RE WR SI BP', 'held furniture; grille made', 'F'),
 # left
 ('Roof of thatch three times the fort\'s height', 'left', 'GY', 'woven-reed and the place', ''),
 ('Stack of looted furniture as a wall', 'left', 'HW', 'the place', ''),
 ('Crossbow as wide as a fort', 'left', 'SO', 'wreck-timber and the place', ''),
 ('Skull as large as a headland', 'left', 'ML', 'wild-deep', ''),
 ('Crust of iron on a tower', 'left', 'RU', 'the place', ''),
 ('Tower lying on its side', 'left', 'TT', 'the place: tower.drum turned with tower.tilt', ''),
]
ROOMS = [('Barracks with the mess at one end', 'SH SI WI RU WR GY RE MM', 'soldiers, or whoever holds the fort', 'F: GateBarracks'), ('Gatehouse or captain\'s room with the strongroom', 'WR RU RE SO CM WI SW BD', 'the captain; the quartermaster', 'F: GateRoom'), ('Round kitchen, sleeping room and lamp room', 'SF ML AS MW RE AN', 'a keeper\'s family; lookouts', 'L: LampTower'), ('Beast pit with benches and pens', 'TW', 'soldiers and those who bet', 'C: BeastPit'), ('Upper floor of a villa with the water below it', 'LI BW', 'salvagers; merchants', 'V: VillaRooms'), ('Yard with forge, store and targets', 'RU WI SI WR GY BP MM', 'the smith; the garrison', 'F, outside'), ('Sleeping floor inside bars', 'TW', 'the sergeant and four soldiers', 'C, outside')]


def main():
    own = [r for r in R if r[1] != 'left']; n = len(own); c = sum(bool(r[4]) for r in own); asks = sum(len(r[2].split()) for r in R); met = sum(len(r[2].split()) for r in own if r[4]); line = lambda r: f"| {r[0]} | {len(r[2].split())} | {', '.join(N[q] for q in r[2].split())} | {r[3]} | {' '.join(r[4])} |"
    out = ['# imperial-above: requirements', '', '*Written by `python cities/show-imperial-above/requirements.py` from a reading of all 26 places. Change that file, not this page.*', '', f'The scenes show {c} of {n} parts of the kit, and {met} of the {asks} times that a place asks for any part: {100*met//asks} in 100. Scenes: **C** the cage watch, **F** the flooded fort, **L** the light on the reef, **V** the drowned villas.', '', '## Parts', '', '| Part | Places | Which | Given by | Scenes |', '| --- | --- | --- | --- | --- |', *map(line, own), '', '## Left for the place', '', '| Part | Places | Which | Who makes it | |', '| --- | --- | --- | --- | --- |', *map(line, [r for r in R if r[1] == 'left']), '', '## Rooms and spaces', '', '| Kind | Places | Who uses it | Shown in |', '| --- | --- | --- | --- |', *[f"| {a} | {', '.join(N[q] for q in b.split())} | {u} | {s} |" for a, b, u, s in ROOMS],
           '', '## The plan of the kit', '', 'Everything goes by the workings\' square of 4.2 m, so their vaults lie under our walls. A square building is a plan of whole or half squares with a height; its openings are named by side and square. Its state is a setting: `tear` takes the wall down in steps along its courses. A round one is a drum of any radius. `finish` is stone, brick or plaster.', '', 'Six outlines from the same parts:', '', '- **Wrackmoth:** one gatehouse, two low curtains, a square yard of water.', '- **Fort Rustmoth:** four square towers on a square curtain, the fourth swollen by the place\'s own crust.', '- **Southwatch Keep:** three square towers of falling height, touching, up a bluff.', '- **Fort Shellmoth:** a barrack range on three sea arches with one tower at its end.', '- **Aphon Signal Tower:** one drum of 2.6 m radius, 20 m high, the stair round its outside.', '- **Fort Silvermoth:** five towers torn down to one height, a gate and a stockade.', '- **Bramman\'s Watch:** a villa in white with its loggia on all sides, above a drum in the water.', '- **Blackrose Prison:** eight drums round one of twice their height, curtains between.', '']
    (ROOT/'docs/identities/imperial-above/requirements.md').write_text('\n'.join(out)); print(f'{c} of {n} parts; {100*met//asks} in 100 asks')


if __name__ == '__main__': main()
