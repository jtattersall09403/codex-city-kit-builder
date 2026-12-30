"""python cities/show-imperial-workings/requirements.py     Write docs/identities/imperial-workings/requirements.md: every part, the places that ask for it, who gives it, and what the scenes cover."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
N = dict(BP='blackrose-prison', JA='jarecai', MA='marzai', RK='rainbreaker-keep', CM='fort-chalkmoth', RE='fort-reedmoth', RU='fort-rustmoth', KH='kharaxos', UH='mine-16-m69', JK='mine-20-m70', TS='tarak-shan',
         VI='vicrium', AN='agia-nero', HW='imperial-ruin-14-m109', MM='imperial-ruin-2-m109', BD='imperial-ruin-22-m105', CB='imperial-ruin-m19-m82', DC='mine-25-m68', TP='mine-5-m64', OG='mine-m12-m107',
         TW='outpost-23-m64', FV='abandoned-village-m11-m107', FD='imperial-ruin-m19-m74', WR='imperial-ruin-m23-m103', OC='logging-camp-m19-m101', BL='mine-m17-m106', NS='mine-m17-m112', AC='mine-m22-m103',
         BM='outpost-m11-m102', RC='quarry-m18-m109')
# part: (family, places, given by, scenes that show it: T tower, M mine, P prison, C cut fort)
R = [
 # drifts
 ('Timbered drift, straight, on props', 'drifts', 'JA MA TS VI TP OG FV BL NS AC BM JK KH', 'made', 'MP'),
 ('Drift turn, fork, crossing and dead end', 'drifts', 'JA MA TS VI TP OG FV BL NS AC BM JK', 'made', 'MP'),
 ('Sloping drift with treads, from level to level', 'drifts', 'MA VI TP OG BL NS UH KH CM TS', 'made', 'MC'),
 ('Props charred, cracked or fallen', 'drifts', 'JA KH OG BL NS AC BM OC', 'made: a setting of the prop', 'M'),
 ('Boarded roof and sides behind the props', 'drifts', 'JA VI TP OG BL NS TS MA', 'made', 'M'),
 ('Adit mouth of timber in a hillside', 'drifts', 'VI TP OG BL JK UH TS KH FV', 'made', 'M'),
 ('Flooded stretch of a drift', 'drifts', 'VI BL NS KH MA', 'made', 'M'),
 ('Fall of stone that shuts or narrows a way', 'breaks', 'FV BL FD OG NS CB WR', 'made', 'M'),
 ('Ore at the face: iron, gold, coloured earth', 'drifts', 'VI OG BL NS AC TP RU JK UH DC KH', 'held: the ore veins of the game; a socket in the face', 'M'),
 ('Mine door of timber with a lock', 'drifts', 'VI TP OG BL', 'made', 'M'),
 # gear
 ('Headframe over a shaft, with its wheel', 'gear', 'JA VI NS OG BL', 'made', 'M'),
 ('Winch or windlass with its rope', 'gear', 'OG VI NS DC RC BL', 'made on lite/hoist.py', 'MC'),
 ('Rails, straight, turned and broken off', 'gear', 'JA VI OG TP BL NS', 'made', 'MP'),
 ('Ore cart, whole and wrecked', 'gear', 'VI TP OG BL NS JK', 'made', 'MP'),
 ('High trestle that carries rails', 'gear', 'OG VI KH', 'made', 'M'),
 ('Ore chute', 'gear', 'OG VI BL NS JK', 'made', 'M'),
 ('Crane arm for cut stone', 'gear', 'DC RC UH CM', 'made on lite/hoist.py', 'C'),
 ('Pipe, valve and hand pump', 'gear', 'AC BP RE HW WR', 'made', 'P'),
 ('Smelter, forge and anvil', 'gear', 'VI UH JK RE RU KH MM WR RK', 'held: the game\'s forge and smelter', ''),
 # vaults
 ('Brick vault, open on any side', 'vaults', 'BP HW BD CB RK WR CM MM AN RE', 'made', 'PT'),
 ('Stone pier and arch under the vault', 'vaults', 'BP CB RK WR MM AN HW', 'made', 'PT'),
 ('Vault wall, plain, with a niche or a window', 'vaults', 'BP HW BD CB RK WR CM AN MM FD', 'made', 'PT'),
 ('Cistern with a walk round it', 'vaults', 'RK BP HW AN BD WR', 'made', 'P'),
 ('Stair of stone between levels', 'vaults', 'BP HW BD CB RK WR CM MM AN RE RU', 'made', 'PT'),
 ('Drain a body can swim or crawl through', 'vaults', 'BD RU CB BP WR', 'made', 'P'),
 ('Stone floor, dry, worn and with standing water', 'vaults', 'BP HW BD CB RK WR CM MM AN RE RU FD', 'made', 'PTC'),
 ('Strongroom or powder room with a strapped door', 'vaults', 'BP RK BD MM WR BL CM AN', 'made', 'P'),
 # cells
 ('Cell front of bars with its gate', 'cells', 'BP TW CM MM WR', 'made', 'P'),
 ('Iron rail at a drop', 'cells', 'BP RE AN RK FD', 'made', 'PT'),
 ('Portcullis or barred gate', 'cells', 'CB BP TW WR MM BD', 'made', 'TP'),
 ('Grating across a drain, whole or rusted through', 'cells', 'BD BP RU WR', 'made', 'P'),
 ('Iron-strapped door', 'cells', 'RE BD BP CM TW RK WR AN', 'made', 'PTC'),
 ('Shackles, chains and hooks on a wall', 'cells', 'BP TW TP', 'made', 'P'),
 # breaks and seals
 ('Roots through a wall or a vault', 'breaks', 'BP CB OC FV MM WR HW FD', 'made', 'PT'),
 ('Wall or vault broken open', 'breaks', 'BP OG AN CB MM WR TS JK HW', 'made', 'PMT'),
 ('Brick stopping across a tunnel, whole and broken', 'seals', 'OG JK MA CM FD BM', 'made', 'MP'),
 ('Fallen stone and brick in heaps', 'breaks', 'BP AN BD CB WR FD HW MM OG JK', 'made', 'PTM'),
 ('Water over a floor, still or running in', 'breaks', 'BP HW BD CB WR AN VI BL NS KH RK', 'made: the surface; the game\'s own water in play', 'PTM'),
 ('Fungus on props and walls', 'breaks', 'BL OG BP FV OC', 'made', 'M'),
 # towers
 ('Round storey of a tower, one on another', 'towers', 'AN MM RE CB FD RU BP RK', 'made', 'T'),
 ('Well shaft with a stair round it', 'towers', 'AN RE FD MM BM CB', 'made', 'T'),
 ('Leaning and sunken drum, outside', 'towers', 'AN MM CB FD RU', 'made', 'T'),
 ('Fort wall with a brick band and flooded arches', 'towers', 'WR BD HW MM CB BP RK', 'made; whole walls are the Gideon kit\'s', 'T'),
 ('Broken battlements and wall ends', 'towers', 'AN MM BD CB WR FD HW BP', 'made', 'TP'),
 ('Slate roof, half fallen', 'towers', 'CB WR AN MM', 'made', 'T'),
 ('Mending in plank and reed', 'towers', 'BP TW HW CB AN WR', 'library: cover.reed_wall, cover.boards', 'TP'),
 # cut
 ('Room cut from the rock, with its marks of picks', 'cut', 'CM FD BM JK UH NS RE', 'made', 'C'),
 ('Bench, bunk and shelf of the same stone', 'cut', 'CM FD BM RE', 'made', 'C'),
 ('Door hung on a rock-cut front', 'cut', 'FD BM CM', 'made', 'C'),
 ('Quarry bench and stepped pit wall', 'cut', 'UH DC AC VI CM RC', 'made', 'CM'),
 ('Pillar of rock left standing', 'cut', 'UH DC JK CM BM', 'made', 'C'),
 ('Cut blocks, stacked and on sledges', 'cut', 'DC UH CM RC', 'made', 'C'),
 ('Plank floor wedged between two walls', 'cut', 'RC AN OG BL BP', 'made', 'MT'),
 # furnishing
 ('Bunk, two high, of army make', 'furniture', 'CM RE RU MM WR TW BM BP AN', 'made: the held beds are house beds', 'CT'),
 ('Rack for arms and armour', 'furniture', 'CM BD MM RU RE AN WR BP RK', 'made to the held arms', 'PC'),
 ('Rack for picks, spades and lamps', 'furniture', 'VI OG BL NS JK UH TP OC RC DC', 'made to the held tools', 'M'),
 ('Strongbox niche, pay desk and key board', 'furniture', 'HW BD MM AN CM RE OG BL AC TP JK UH BP', 'made; the strongbox is held', 'PM'),
 ('Tables, seats, chests and beds', 'furniture', 'BP CM RE RU AN MM BD CB OG FD TW RC BM OC TP RK DC', 'held', 'PTMC'),
 ('Camp of outlaws on an old floor', 'furniture', 'BP AN MM BD CB OG BL NS AC WR FD HW FV', 'held, in groups of this kit', 'TM'),
 ('Lamp on a bracket, a chain or a prop', 'furniture', 'BP RK CM RE RU BD TW AC NS AN MM', 'library: wares.lantern', 'PTMC'),
 ('Wall shrine to one of the Divines', 'furniture', 'RK BM CB WR', 'made: a niche; the figure is held', 'P'),
]
LEFT = [('Half round door of the fox-folk in a wall', 'BP'), ('House in a mine wheel, 17 to 25 m', 'KH'), ('Kiln chambers and fire-mouth', 'MA'), ('Iron crust on a tower', 'RU'), ('Hill lid on stone legs', 'UH'), ('Leviathan jaw and neck', 'JK'),
        ('Siege ramp of wagons, tents and dead', 'TS'), ('Stack of furniture as a wall', 'HW'), ('Buried road with a milestone', 'MM'), ('Bamboo through a floor', 'CB'), ('Crystal slope, halls and throne', 'TP'), ('Iron dome of the great cage', 'TW'),
        ('Mangrove under a house', 'OC'), ('Tinted flame walls', 'AC'), ('Clay necks on a hill', 'BM'), ('Eleven homes of eleven times', 'RC'), ('Hot pool with a plume', 'RE')]
SC = dict(T='The sunken watchtower', M='The burnt gold mine', P='The drowned prison', C='The fort cut from the hill')
def main():
    for p, _, w, *_ in R:
        for k in w.split(): N[k]
    n = len(R); c = [r for r in R if r[4]]; w = sum(len(r[2].split()) for r in R); cw = sum(len(r[2].split()) for r in c); O = ['# Imperial workings: what the places ask for', '',
      'Written by `python cities/show-imperial-workings/requirements.py`. Change that, not this page. The list covers the thirty places of [places.md](places.md); Coldbrine is built and left out.', '',
      f'**The four scenes show {len(c)} of the {n} parts ({100*len(c)//n} in 100), which are {cw} of the {w} times a place asks for one ({100*cw//w} in 100).**', '']
    for fam in dict.fromkeys(r[1] for r in R):
        O += [f'## {fam.capitalize()}', '', '| Part | Places | Which | Given by | Shown in |', '| --- | --- | --- | --- | --- |']
        O += [f"| {p} | {len(w.split())} | {', '.join(N[k] for k in w.split())} | {g} | {', '.join(SC[k] for k in s) or 'no scene'} |" for p, f, w, g, s in R if f == fam] + ['']
    O += ['## Left for the place', '', 'Each of these is asked by one place and by nothing else.', '', '| Part | Place |', '| --- | --- |', *(f'| {p} | {N[k]} |' for p, k in LEFT), '',
      '## Rooms and spaces, and who uses them', '', '| Kind | Who uses it | Places |', '| --- | --- | --- |',
      '| Barracks and guardroom | garrisons of the Archwardens, or outlaws in their bunks | fort-chalkmoth, fort-reedmoth, fort-rustmoth, agia-nero, imperial-ruin-2-m109, imperial-ruin-m23-m103 |',
      '| Cells and pens | prisoners once; the risen, beasts or a crew\'s captives now | blackrose-prison, outpost-23-m64, fort-chalkmoth, imperial-ruin-m19-m82 |',
      '| Strongroom, powder room, office | wardens and quartermasters; whoever broke in | blackrose-prison, rainbreaker-keep, imperial-ruin-22-m105, mine-m17-m106 |',
      '| Cistern, cellar, drain | nobody; beasts of the water | rainbreaker-keep, imperial-ruin-14-m109, imperial-ruin-22-m105, imperial-ruin-m23-m103 |',
      '| Drifts, faces and stations | miners, or scavengers and spiders | the thirteen mines |',
      '| Winch house, crew hut | the crew on shift; an outlaw chief | mine-m12-m107, vicrium, mine-m17-m112 |',
      '| Hearth room in a tower or cut in rock | families, squatters, outlaws | imperial-ruin-m19-m74, agia-nero, outpost-m11-m102 |',
      '| Yard, quarry floor, landing | the working crew | mine-16-m69, mine-25-m68, fort-chalkmoth, mine-m22-m103 |', '']
    (ROOT/'docs/identities/imperial-workings/requirements.md').write_text('\n'.join(O)); print(O[4])
if __name__ == '__main__': main()
