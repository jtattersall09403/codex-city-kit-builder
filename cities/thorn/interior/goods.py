"""The loose things of every room, each a piece the game or a mod already holds: furnish.json says what kind of goods lie on a top and whose they
are; this says which, and lays each one down.

    python goods.py            every interior (seconds each; one whose furniture has not changed is not laid again)
    python goods.py Canal02    one, with what found no room

Written to rooms/loose/<cell>.json: one row a thing, with its editor id, where its origin stands (metres, turns anticlockwise, as furnish.json),
what it lies on, whose it is. Nothing here is modelled by us and nothing is a guess: loose.json holds the measured bounds of each piece, copied
from skyrim-argonia's story/data/sources/assets/registry-*.jsonl. How things are grouped follows that repo's measured
docs/design/how-makers-group-small-things.md: food lies on its plate, a cup stands about .4 m off, like things stack, a board is full from
its middle and its things nearly touch, nothing is squared up.

A group is written as text: 'A B' stand together, 'A*3' is a stack, 'A>B' is B lying on A, 'A+3' is three of them side by side.
"""
import told
import hashlib, json, math, random, re, sys, time
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2]/'kits/core')]
import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.affinity import affine_transform
from shapely.ops import unary_union
from shapely.prepared import prep
import furnishing, households as H, own
from furnish import check as C
from furnish.put import Thing, table, turned
ROOMS, WORK, ROOT = furnishing.ROOMS, furnishing.WORK, furnishing.ROOT
SIZE = json.loads((HERE/'loose.json').read_text())['pieces'] if (HERE/'loose.json').exists() else {}
# Some pieces rest on end in their own files: a hammer on its head, a carrot on its tip. Those are laid down, a quarter turn before the yaw, and the row says so.
LAID = {}
for _n in ('BlacksmithHammer01', 'Saw01', 'FoodCarrot', 'FoodPotato', 'FoodLeek', 'HawkFeathers', 'BeeHoneyComb', 'Taproot', 'CanisRoot01', 'CreepClusterRoot', 'GiantLichen', 'ElvesEar', 'DragonsTongue', 'Nightshade', 'Charcoal', 'Quill01', 'ClothesIron', 'JuniperBerries', 'Mushroom02', 'Wheat'):
    if _n not in SIZE: continue
    (_x, _y, _z), (_a, _b, _c) = SIZE[_n]['size'], SIZE[_n]['from']
    if _x < _y: LAID[_n] = 'y'; SIZE[_n] = dict(SIZE[_n], size=[_z, _y, _x], **{'from': [_c, _b, -_a-_x]})          # about its own y axis: its top goes to +x, its +x face down
    else: LAID[_n] = 'x'; SIZE[_n] = dict(SIZE[_n], size=[_x, _z, _y], **{'from': [_a, -_c-_z, _b]})          # about its own x axis: its top goes to -y
NEST = dict(plate=.055, bowl=.075)          # how much each one adds to a stack

# ---- a house never owns ten of one thing: where a list names a piece, one of its kin may stand there instead, the next one each time
KIN = dict(GlazedCup01=['GlazedCup01', 'GlazedGoblet01', 'BasicTankard01', 'GlazedCup01', 'GlazedCandles01'], GlazedGoblet01=['GlazedGoblet01', 'GlazedCup01'], BasicTankard01=['BasicTankard01', 'GlazedCup01', 'BasicTankard01', 'Flagon'], SilverGoblet01=['SilverGoblet01', 'SilverGoblet02'],
    BasicWoodenPlate01=['BasicWoodenPlate01', 'BasicPlate01', 'GlazedPlate01', 'BasicPlate02'], BasicPlate01=['BasicPlate01', 'BasicWoodenPlate01', 'BasicPlate02'], MudcrabToken=['MudcrabToken', 'XanmeerNisswoCoin', 'DragonflyBlue', 'PearlSmall', 'FishToken', 'MothWingMonarch', 'Shell01'], GhostToken=['GhostToken', 'FishToken', 'MothWingBlue', 'Shell01', 'HawkFeathers'],
    Pearl=['Pearl', 'AmberBee', 'Shell01', 'DragonflyOrange', 'PearlSmall'], Garlic=['Garlic', 'FoodTomato', 'Mushroom04', 'BirdEgg03', 'FoodApple02', 'JuniperBerries', 'Mushroom02'], JazBay=['JazBay', 'JuniperBerries', 'FoodTomato', 'FoodApple02'], BirdEgg01=['BirdEgg01', 'BirdEgg03', 'BirdEgg02'],
    PaperRoll=['PaperRoll', 'PaperRoll', 'RuinedBook', 'ALPAClutterScrolls04', 'ALPAClutterScrolls06'], SaxhleelBoneFlute=['SaxhleelBoneFlute', 'AmberSprigganDoll', 'DollTurtle', 'SaxhleelBoneDagger'], ALPAClutterPottery05=['ALPAClutterPottery05', 'ALPAClutterPottery02', 'XanmeerClutterPot03', 'GlazedJugSmall01', 'ALPAClutterPottery06'],
    ALPAClutterPottery02=['ALPAClutterPottery02', 'ALPAClutterPottery05', 'ALPAClutterPottery06'], ALPAClutterVossaSatlPart02=['ALPAClutterVossaSatlPart02', 'BeeHiveHusk', 'GiantLichen', 'Taproot'], ElvesEar=['ElvesEar', 'DragonsTongue', 'Lavender', 'deathBell', 'FrostMirriam', 'Nightshade'], GiantLichen=['GiantLichen', 'CreepClusterRoot', 'GlowingMushroom'],
    Mushroom01=['Mushroom01', 'Mushroom02', 'Mushroom03', 'Mushroom04', 'Mushroom05', 'Mushroom06'], FoodApple=['FoodApple', 'FoodApple02', 'FoodTomato'], FoodBread01B=['FoodBread01B', 'FoodBread01A', 'FoodSweetroll'], SaltriceFlatbread=['SaltriceFlatbread', 'SaltriceFlatbread', 'FoodSlaughterfishCooked', 'FoodHoneyNutTreat'], FoodCheeseWedge01=['FoodCheeseWedge01', 'FoodCheeseWedge02'],
    FoodCheeseWheel02A=['FoodCheeseWheel02A', 'FoodCheeseWheel01B', 'FoodCheeseWheel01A', 'FoodCheeseWheel02B'], FoodWineBottle02=['FoodWineBottle02', 'FoodWineBottle02A', 'FoodWineAlto'], BoneMeal=['BoneMeal', 'MoonSugar', 'glowDust', 'FireSalts'], SprigganSap=['SprigganSap', 'SprigganSap', 'DwarvenOil', 'VoidSalts'], RuinsLinenPile01=['RuinsLinenPile01', 'RuinsLinenPile01', 'BloodyRags01', 'RuinsLinenPile01'][:2],
    RestoreHealth03=['RestoreHealth03', 'RestoreHealth02', 'RestoreHealth01', 'FortifyHealth01'], RestoreMagicka03=['RestoreMagicka03', 'RestoreMagicka01', 'FortifyMagicka01', 'RestoreMagicka02'], RestoreStamina03=['RestoreStamina03', 'RestoreStamina02', 'RestoreStamina01', 'FortifyStamina01'], CureDisease=['CureDisease', 'ResistFire25', 'ResistMagic25', 'FortifyCarry01'],
    CritterPondFish01Ingredient=['CritterPondFish01Ingredient', 'CritterPondFish04Ingredient', 'CritterPondFish02Ingredient'], CritterPondFish03Ingredient=['CritterPondFish03Ingredient', 'CritterPondFish05Ingredient'], MudcrabChitin=['MudcrabChitin', 'SlaughterfishScales'], Basket04=['Basket04', 'Basket01', 'Basket05'], ALPAClutterBasket01=['ALPAClutterBasket01', 'Basket03', 'BasketClosed01'], ALPAClutterBasket02=['ALPAClutterBasket02', 'Basket05', 'Basket04'],
    GlazedJugSmall01=['GlazedJugSmall01', 'Glazed02Jug01'], GlazedPlate01=['GlazedPlate01', 'BasicPlate02'], BasicKnife01=['BasicKnife01', 'BasicKnife01', 'SaxhleelFishingKnife'], TreasXanmeerUrn02=['TreasXanmeerUrn02', 'TreasXanmeerUrn01', 'TreasXanmeerUrn03'], XanmeerClutterPot01=['XanmeerClutterPot01', 'XanmeerClutterPot03', 'XanmeerClutterPot02'])
ALONE = {'GlazedCandles01', 'Flagon', 'RuinedBook', 'AmberSprigganDoll', 'BeeHiveHusk', 'GlowingMushroom'}          # one of these is enough in a house

# ---- whose table it is
POOR = {'laundry', 'reed splitter', 'mat weaver', 'eel trap maker', 'net mender', 'fish smoker', 'hide scraper', 'basket weaver', 'basket maker', 'cloth dryer', 'candle maker', 'cloth mender'}
GOOD = {'ThornPalace', 'MerchantHall', 'Cardruhn', 'Vicecanons', 'Vicecanons.1', 'TearFactors.1', 'MothCaptain', 'ConclaveOne'}
WATCH = {'MothArms', 'MothBarracks', 'MothBond', 'OldKeep', 'OldKeepReturn1', 'OldKeepReturn1.1'}
WARE = dict(
    plain=dict(plate='BasicWoodenPlate01', bowl='BasicWoodenBowl01', cup='BasicTankard01', jug='ALPAClutterPottery02', pot='ALPAClutterPottery01'),
    marsh=dict(plate='BasicWoodenPlate01', bowl='XanmeerClutterPot02', cup='GlazedCup01', jug='ALPAClutterPottery05', pot='XanmeerClutterPot01'),
    glazed=dict(plate='GlazedPlate01', bowl='BasicWoodenBowl01', cup='GlazedCup01', jug='GlazedJugSmall01', pot='GlazedPot01'),
    watch=dict(plate='BasicPlate01', bowl='BasicWoodenBowl01', cup='BasicTankard01', jug='Flagon', pot='CastIronPotSmall01'),
    good=dict(plate='SilverPlate01', bowl='GlazedPlate01', cup='SilverGoblet01', jug='GlazedJugSmall01', pot='GlazedPot01'))
DISH = dict(sax=['SaltriceFlatbread', 'SnailMeatCooked', 'FrogLegCooked', 'FoodSalmonCooked', 'SaltriceFlatbread'], dun=['SaltriceFlatbread', 'FoodSalmonCooked', 'FoodPotatoesBaked', 'FoodLeeksGrilled'], imp=['FoodBread01B', 'FoodSalmonCooked', 'FoodCheeseWedge01', 'FoodBeefCooked', 'FoodLeeksGrilled'])
SOUP = dict(sax=['MarshmerrowSoup', 'SaltriceNoodles'], dun=['SaltriceNoodles', 'MarshmerrowSoup'], imp=['SaltriceNoodles'])
DRINK = dict(sax=['JeelSa', 'TeeLel'], dun=['FoodWineBottle02', 'TeeLel'], imp=['FoodWineAlto', 'FoodWineBottle02'])
RAW = dict(sax=['CritterPondFish01Ingredient+2 SaxhleelFishingKnife', 'SnailMeat SaxhleelFishingKnife', 'FrogLegRaw+2 BasicKnife01', 'FoodSalmon+3 SaxhleelFishingKnife'], dun=['FoodLeek+2 BasicKnife01', 'FoodCabbage BasicKnife01', 'CritterPondFish03Ingredient+2 BasicKnife01'], imp=['FoodCarrot+3 BasicKnife01', 'FoodPotato+3 BasicKnife01', 'FoodCabbage FoodLeek BasicKnife01'])
DRY = dict(sax=['Garlic+3', 'Mushroom01', 'BirdEgg01+3', 'SwampFungalPod01'], dun=['Garlic+3', 'FoodPotato+2', 'JazBay+3'], imp=['FoodApple+3', 'Garlic+3', 'FoodCheeseWheel02A', 'BirdEgg01+3'])
KEEP = dict(sax=['DollTurtle', 'SaxhleelBoneFlute', 'Shell01', 'ALPAClutterPottery02', 'MudcrabToken+2', 'AmberBee', 'ALPAClutterVossaSatlPart02', 'ALPAClutterPottery05', 'GhostToken', 'XanmeerClutterPot01'],
            dun=['Glazed02Urn01', 'GlazedGoblet01+2', 'GlazedJugSmall01', 'GlazedCup01+2', 'GlazedPlate01', 'Pearl', 'FoodWineBottle02'], imp=['GlazedJugSmall01', 'BasicTankard01+2', 'FoodWineAlto', 'Lute', 'GlazedGoblet01', 'BasicPlate01'])
USED = ['RuinsLinenPile01', 'LeatherStrips', 'RuinsLinenPile01*2', 'BasicKnife01', 'Leather01']       # what a household has on a shelf besides

# one book is in a house once
BOOKS = dict(sax=['Book0ArgonianAccountBook1', 'Book0ArgonianAccountBook3', 'Book2CommonPirateKing', 'Book2CommonTheFirmament', 'Book2CommonDarkestDarkness', 'Book1CheapTheYellowBookofRiddles', 'Book2CommonBeggarPrince', 'Book2CommonChancesFolly', 'Book2CommonCakeandTheDiamond', 'Book2CommonAMinorMaze', 'Book1CheapUncommonTaste'],
             dun=['Book2ReligiousAncestorsandtheDunmer', 'Book2CommonTheHopeoftheRedoran', 'Book1CheapBiographyofBarenziahvI', 'Book1CheapBiographyofBarenziahvII', 'Book1CheapBiographyofBarenziahvIII', 'Book3ValuableAzuraandtheBox', 'Book2CommonRealBarenziahV1', 'Book2CommonRealBarenziahV2', 'Book2CommonRealBarenziahV3', 'Book2ReligiousAedraandDaedra', 'Book4RareInvocationofAzura'],
             imp=['Book1CheapBriefHistoryoftheEmpirev1', 'Book1CheapBriefHistoryoftheEmpirev2', 'Book1CheapBriefHistoryoftheEmpirev3', 'Book1CheapBriefHistoryoftheEmpirev4', 'Book2CommonThirdEra', 'Book2CommonShortLifeUrielSeptim', 'Book2CommonPensionOfAncestorMoth', 'Book2CommonOblivionCrisis', 'Book2CommonGalerionTheMystic', 'Book2CommonRuinsofKemelZe'],
             watch=['Book2CommonManualMixedUnitTactics', 'Book1CheapCombatTips', 'Book2CommonFirstHoldRevolt', 'Book2CommonPirateKing', 'Book1CheapTheYellowBookofRiddles'],
             nine=['Book2ReligiousTheAmuletofKings', 'Book2ReligiousTrialsofStAlessia', 'Book2CommonOverviewofGodsandWorship', 'Book2ReligiousSpiritofNirn', 'Book2ReligiousAedraandDaedra'],
             tribunal=['Book2ReligiousAncestorsandtheDunmer', 'Book4RareInvocationofAzura', 'Book3ValuableAzuraandtheBox', 'Book2ReligiousAedraandDaedra', 'Book2CommonBookofDaedra'])
OWN_BOOKS = {'ResinShop': ['SkillAlchemy3'], 'Nine.1': BOOKS['nine'], 'Nine': BOOKS['nine'], 'SaintRoris': BOOKS['tribunal'], 'SaintRorisReturn1': BOOKS['tribunal'], **{k: BOOKS['watch'] for k in WATCH | {'MothCaptain'}}, **{k: BOOKS['sax'][:6]+BOOKS['dun'][:6]+BOOKS['imp']+BOOKS['dun'][6:]+BOOKS['sax'][6:] for k in ('Riana', 'Riana.1')}}
SCROLLS = ['ALPAClutterScrolls01', 'ALPAClutterScrolls02', 'ALPAClutterScrolls04', 'ALPAClutterScrolls05', 'ALPAClutterScrolls06']      # fixed: a room's filed papers are looked at, not carried off

# ---- a trade's bench, by the words furnish.json has for it: the groups on it
BENCH = {
 'draw-knives and a bow half shaved': ['SaxhleelBowPlain', 'BasicKnife01+2', 'SaxhleelArrowBarbed+4', 'LeatherStrips'], 'brushes, a lamp and lockpicks': ['Lantern01', 'XanmeerClutterPotBroken01', 'Lockpick+3', 'XanmeerNisswoCoin+3', 'LeatherStrips'], 'a ring, a purse and one glove': ['BasicTankard01', 'GemGarnet', 'Gold001+3', 'RuinsLinenPile01'],
 'bowls of grain and a tally': ['BasicWoodenBowl01*2', 'Wheat', 'BasicWoodenBowl01', 'PaperRoll'], 'leather, wax and a dented helm': ['Leather01', 'BeeHoneyComb', 'LeatherStrips BasicKnife01', 'SaxhleelIronDagger'], 'weights in order and a small file': ['IngotIron*2', 'IngotIron', 'IngotCorundum', 'BasicKnife01', 'PaperRoll'],
 'a field map and a knotted cord': ['ALPAClutterScrolls02', 'LeatherStrips+2', 'Inkwell01 Quill01', 'PaperRoll'], 'seed in heaps, good and bad': ['BasicWoodenBowl01>Wheat', 'BasicWoodenBowl01*2', 'Wheat', 'WoodenLadle01'], 'scales, a tally and small coin': ['Gold001+6', 'BasicWoodenBowl01>SaltPile', 'PaperRoll', 'Gold001+4', 'LeatherStrips'], 'tally sticks and chalk': ['Firewood01', 'Charcoal+2', 'BasicTankard01', 'BasicKnife01'],
 'draw-knives, hubs half cut': ['Saw01', 'BlacksmithHammer01 BasicKnife01', 'Firewood01'], 'needles, thread, a coat in pieces': ['RuinsLinenPile01', 'LeatherStrips BasicKnife01', 'GlazedCup01'],
 'ink, pens and a letter begun': ['PaperRoll', 'Inkwell01 Quill01', 'BOOK', 'GlazedCup01'], 'wicks, shears, a lamp in pieces': ['Lantern01', 'LeatherStrips BasicKnife01', 'ALPAClutterPottery02'],
 'sieves and a scoop': ['BasicWoodenBowl01*3', 'BasicWoodenBowl01>BoneMeal', 'WoodenLadle01', 'BoneMeal'], 'scoops and a small scale': ['BasicWoodenBowl01>SaltPile', 'SaltPile+2', 'WoodenLadle01', 'ALPAClutterPottery02+2'],
 'wicks and a dipping pan': ['CastIronPotSmall01', 'BeeHoneyComb+2', 'LeatherStrips'], 'soap and a beating stick': ['RuinsLinenPile01*2', 'ClothesIron', 'BasicWoodenBowl01', 'RuinsLinenPile01'],
 'palm, needles and a torn sail': ['RuinsLinenPile01*2', 'LeatherStrips SaxhleelFishingKnife', 'RuinsLinenPile01'], 'files, blanks and a lock laid open': ['Lockpick+3', 'BasicPlate01>Lockpick', 'BlacksmithHammer01', 'IngotIron'],
 'mortars and sieves': ['BasicWoodenBowl01>Garlic', 'BasicWoodenBowl01*2', 'GlazedCup01+2', 'BasicWoodenPlate01>ElvesEar', 'GiantLichen'], 'dye cakes and stirring sticks': ['BasicWoodenBowl01+2', 'WoodenLadle01', 'RuinsLinenPile01', 'XanmeerClutterPot02'],
 'gouges and a panel half cut': ['Firewood01', 'BasicKnife01+2', 'DollTurtle', 'BlacksmithHammer01'], 'awl, last and a boot without its sole': ['Leather01*2', 'LeatherStrips', 'BasicKnife01 BlacksmithHammer01'],
 'resin, bark and rolling board': ['BasicWoodenPlate01>CanisRoot01', 'GlazedCup01', 'BoneMeal', 'SprigganSap+2'], 'chisels, a fret begun': ['BlacksmithHammer01', 'OreMoonstone+2', 'BasicKnife01'],
 'thread, a bow drill, a necklace half strung': ['PearlSmall+5', 'Pearl+2', 'Shell01', 'LeatherStrips'], 'twine, needles of bone': ['LeatherStrips+2', 'SaxhleelBoneDagger', 'Shell01'], 'knives and a splitting block': ['SpikyGrass01+3', 'BasicKnife01', 'Firewood01'],
 'knives and split fish': ['FoodSalmon+3 SaxhleelFishingKnife', 'CritterPondFish01Ingredient+3', 'BasicWoodenPlate01>FoodSalmonCooked'], 'brushes, a tile with its pattern pricked out': ['GlazedPlate01*3', 'GlazedCup01+2 Quill01', 'GlazedPlate01', 'Inkwell01'],
 'scrapers and pegs': ['CrocodilePelt', 'BasicKnife01+2', 'Leather01*2'], 'bunches tied with grass': ['ElvesEar', 'FrostMirriam', 'HangingMoss', 'Thistle01', 'CanisRoot01+2'],
 'knives and a scaling board': ['FoodSalmon+3 SaxhleelFishingKnife', 'CritterPondFish02Ingredient+3', 'MudcrabChitin', 'FrogLegRaw+2', 'SlaughterfishEgg01+3'], 'glue, wire, a jar in three pieces': ['GlazedPot01', 'GlazedJugSmall01', 'LeatherStrips', 'GlazedCup01+2'],
 "a child's letters, corrected": ['PaperRoll', 'Inkwell01 Quill01', 'BOOK', 'Charcoal+2'], 'adze, plane, a rib marked out': ['Saw01', 'BlacksmithHammer01', 'Firewood01', 'Charcoal'], 'splicing tools': ['LeatherStrips+2', 'BasicKnife01', 'Spigot01', 'BlacksmithHammer01'],
 'the tools of the house': ['BlacksmithHammer01 BasicKnife01', 'Saw01', 'LeatherStrips', 'BasicTankard01'], 'spindle and carding combs': ['RuinsLinenPile01', 'LeatherStrips', 'BasicWoodenBowl01', 'RuinsLinenPile01'],
 'lumps of resin by colour': ['BasicWoodenBowl01>SprigganSap', 'BasicWoodenBowl01', 'AmberBee', 'SprigganSap+3', 'BasicWoodenBowl01'], 'bandages, bowls, a saw kept covered': ['RuinsLinenPile01*2', 'BasicWoodenBowl01*2', 'RestoreHealth03+2', 'Saw01'],
 'cord, wax and a fid': ['LeatherStrips+2', 'BeeHoneyComb', 'BasicKnife01'], 'fruit, a candle, a folded prayer': ['BasicWoodenPlate01>FoodApple', 'GlazedCup01', 'PaperRoll']}

# ---- what is sold. By the interior, then by the words of the row where one interior sells several kinds
SALE = {
 'Canal16Stilt': ['BasicWoodenPlate01>FoodSalmonCooked', 'CritterPondFish03Ingredient+2', 'JeelSa', 'BasicWoodenBowl01*3', 'SaxhleelFishingKnife', 'BasicWoodenPlate01>FoodSlaughterfishCooked'],
 'Canal17Stilt': ['RuinsLinenPile01*2', 'Basket04', 'LeatherStrips+2', 'BasicKnife01', 'RuinsLinenPile01'],
 'Canal24Return1': ['ALPAClutterBasket02', 'BasicWoodenBowl01*3', 'ALPAClutterBasket02', 'HorseHide', 'ALPAClutterBasket02', 'BasicWoodenBowl01*2', 'BasketClosed01', 'LeatherStrips', 'RuinsLinenPile01'],
 'Canal26': ['RuinsLinenPile01*3', 'RuinsLinenPile01', 'ClothesIron', 'RuinsLinenPile01*2', 'Basket04'],
 'Canal27': ['CureDisease+3', 'RestoreHealth03+2', 'RuinsLinenPile01', 'BasicWoodenBowl01>Garlic', 'ElvesEar', 'RestoreStamina03+2'],
 'NineReturn1': ['BasicWoodenPlate01>FoodBread01B', 'BasicTankard01+3', 'BasicWoodenBowl01*3', 'BasicWoodenPlate01>SaltriceFlatbread', 'BasicTankard01+2'],
 'TwoLanterns': ['LeatherStrips+3', 'GlazedCandles01', 'BeeHoneyComb', 'GlazedCandles01', 'BasicKnife01', 'LeatherStrips+2', 'Lantern01'],
 'Canal01': ['SaxhleelBowPlain', 'SaxhleelArrowBarbed+5', 'SaxhleelArrowForked+4', 'LeatherStrips+2', 'HawkFeathers+3', 'Firewood01', 'SaxhleelBowPlain', 'SaxhleelArrowBarbed+3'],
 'Canal02': ['BOOK', 'ALPAClutterScrolls01', 'BOOK', 'PaperRoll', 'BOOK', 'ALPAClutterScrolls05', 'Inkwell01 Quill01'],
 'Canal02Return1': ['Lantern01', 'Lockpick+4', 'LeatherStrips+2', 'RestoreHealth03+2', 'Lantern01+2', 'BasicKnife01+2', 'BlacksmithHammer01', 'ALPAClutterPottery02+2', 'RestoreStamina03+2'],
 'Canal03': ['BasicWoodenPlate01>FoodBread01B', 'SaltriceFlatbread', 'BasicWoodenPlate01>SaltriceFlatbread', 'FoodBread01B', 'BasicWoodenBowl01>BoneMeal', 'BasicWoodenBowl01*2', 'FoodBread01B', 'BeeHoneyComb'],
 'Canal03Return1': ['Leather01*3', 'BasicWoodenBowl01>SaltPile', 'CrocodilePelt', 'SaltPile+2', 'LeatherStrips+2', 'FoodSalmonCooked+2', 'Leather01*2', 'BasicWoodenPlate01>FoodSalmonCooked'],
 'Canal04Return1': ['RuinsLinenPile01*3', 'RuinsLinenPile01', 'ClothesIron', 'RuinsLinenPile01*2', 'BasicWoodenBowl01'],
 'Canal10': ['ElvesEar', 'BasicWoodenBowl01>Garlic', 'FrostMirriam', 'CanisRoot01+2', 'GiantLichen+2', 'Thistle01', 'HangingMoss', 'JazBay+4', 'BasicWoodenBowl01', 'SwampFungalPod01'],
 'Canal13': ['PearlSmall+6', 'Shell01', 'Pearl+3', 'BasicPlate01>Pearl', 'Shell01', 'PearlSmall+5', 'GemGarnet', 'AmberBee', 'LeatherStrips'],
 'Canal14': ['BasicWoodenBowl01*2', 'Gold001+4', 'Wheat', 'BasicWoodenBowl01', 'PaperRoll'],
 'Canal19': ['GlazedPlate01*4', 'GlazedPot01', 'GlazedCup01+3', 'Glazed02Urn01', 'GlazedJugSmall01', 'GlazedGoblet01+2', 'GlazedPot02', 'Glazed02Jug01', 'GlazedPlate01*3', 'GlazedJugLarge01'],
 'Canal20': ['Leather01*3', 'LeatherStrips+3', 'CrocodilePelt', 'Leather01*2'],
 'Canal25Return2': ['Lantern01', 'ALPAClutterPottery02+2', 'Lantern01+2', 'GlazedCandles01', 'LeatherStrips', 'Lantern01'],
 'Canal28': ['BlacksmithHammer01', 'IngotIron*2', 'Saw01', 'BasicWoodenBowl01', 'LeatherStrips+2', 'BasicKnife01+2', 'Spigot01', 'BlacksmithTongs01'],
 'Canal08': ['IngotIron*3', 'BlacksmithHammer01', 'RuinsLinenPile01*3', 'Lantern01', 'IngotSteel*2', 'BasicKnife01+2', 'CastIronPotSmall01', 'RuinsLinenPile01*2', 'Saw01', 'SaxhleelArrowBarbed+3', 'BlacksmithTongs01', 'BasicPlate01*3'],
 'Canal08Return1': ['RuinsLinenPile01', 'BasicWoodenBowl01*2', 'LeatherStrips', 'RuinsLinenPile01', 'GlazedJugSmall01', 'BasicWoodenBowl01>ElvesEar', 'RuinsLinenPile01*2', 'BasicKnife01', 'GlazedCup01+2'],
 'Canal25': ['XanmeerClutterPot01', 'TreasXanmeerUrn03', 'GlazedGoblet01+2', 'Glazed02Urn01', 'XanmeerClutterPot02*2', 'GlazedJugSmall01', 'Lantern01', 'XanmeerNisswoCoin+4', 'XanmeerClutterPotBroken01', 'BasicPlate02*2'],
 'Cardruhn.1': ['GlazedJugSmall01', 'RuinsLinenPile01*2', 'GlazedPlate01*3', 'FoodWineBottle02+2', 'Glazed02Urn01', 'GlazedCup01+3'],
 'ConclaveOne': ['ALPAClutterScrolls01', 'SoulGemPiece002+3', 'BOOK', 'GemGarnet+2', 'ALPAClutterScrolls02', 'SoulGemPiece001+2', 'Pearl+2', 'BOOK'],
 'DockTavern': ['BasicTankard01+3', 'FoodWineBottle02+2', 'BasicWoodenPlate01>SaltriceFlatbread', 'JeelSa+2', 'BasicTankard01+4', 'BasicWoodenBowl01*3', 'FoodCheeseWheel02B', 'TeeLel', 'BasicWoodenPlate01>FoodSalmonCooked', 'FoodWineAlto+2'],
 'saltrice, loose in the bin': ['BasicWoodenBowl01'],
 'GuildGranary': ['PaperRoll', 'BasicTankard01+2', 'BasicWoodenBowl01', 'XanmeerNisswoCoin+4', 'Wheat'],
 'HideStore': ['Leather01*3', 'CrocodilePelt', 'LeatherStrips+2', 'Gold001+4', 'Leather01*2'],
 'MerchantHall': ['RuinsLinenPile01*2', 'BasicWoodenBowl01>SaltPile', 'GlazedJugSmall01', 'GlazedCup01+2', 'Gold001+5', 'BasicWoodenBowl01', 'Pearl+3', 'RuinsLinenPile01', 'IngotIron*2', 'GlazedPlate01*2', 'Leather01*2'],
 'MothArms': ['SaxhleelIronDagger', 'SaxhleelDagger', 'BlacksmithHammer01', 'SaxhleelArrowBarbed+3', 'Leather01*2', 'Inkwell01 Quill01'],
 'ResinShop': ['SprigganSap+3', 'RestoreHealth03+2', 'CureDisease+3', 'GlazedCup01+2', 'RestoreStamina03+2', 'RestoreMagicka03+2', 'BasicWoodenBowl01>SprigganSap', 'AmberBee', 'GlazedPot02', 'CanisRoot01+2', 'FanikGocIngredient', 'SwampFungalPod01'],
 'TearFactors': ['BasicTankard01+3', 'FoodWineBottle02+2', 'GlazedJugSmall01', 'BasicWoodenPlate01>FoodBread01B', 'Inkwell01 Quill01'],
 'TollClerk': ['PaperRoll', 'Inkwell01 Quill01', 'ALPAClutterScrolls01', 'RuinsLinenPile01', 'GlazedCup01+3', 'GlazedJugSmall01', 'LeatherStrips'],
 'Ulvarys': ['Gold001+5', 'Inkwell01 Quill01', 'BasicWoodenBowl01>SaltPile', 'RuinsLinenPile01', 'PaperRoll', 'BasicWoodenBowl01'],
 'Votives': ['ALPAClutterPottery02+3', 'GlazedJugSmall01', 'FoodApple+3', 'BasicWoodenPlate01>ElvesEar', 'Lantern01', 'Shell01', 'BoneMeal', 'GlazedCup01+3', 'ALPAClutterPottery05', 'Pearl', 'GhostToken+2'],
 'WestForge': ['SaxhleelIronDagger', 'IngotIron*3', 'BlacksmithHammer01', 'CastIronPotSmall01', 'IngotSteel*2', 'BasicPlate01*3', 'CastIronPotMedium01', 'BasicKnife01+3', 'BlacksmithTongs01', 'IngotCorundum*2'],
 'carved panels and stone beads': ['PearlSmall+6', 'OreMoonstone+2', 'XanmeerClutterPot02', 'DollTurtle', 'PearlSmall+5', 'XanmeerClutterPot01'], 'lamps and lamp glass': ['Lantern01+2', 'ALPAClutterPottery02+2', 'Lantern01', 'GlazedCup01+3'],
 'pots, stacked by size': ['GlazedPot01', 'BasicWoodenBowl01*4', 'ALPAClutterPottery01', 'GlazedPot02', 'ALPAClutterPottery05', 'GlazedPlate01*5', 'ALPAClutterPottery02+2'], "the weigher's counter": ['IngotIron*2', 'IngotCorundum', 'BasicWoodenBowl01', 'Inkwell01 Quill01', 'Gold001+3'],
 'scrolls in the order they were learned': SCROLLS[:3]+['BOOK', 'ALPAClutterScrolls05', 'BOOK']}
ARMS = [['SaxhleelSpearAmmo+3', 'SaxhleelSpearAmmo+2', 'SaxhleelBowPlain'], ['SaxhleelSword', 'SaxhleelWarAxe+2', 'SaxhleelSpearAmmo+3'], ['SaxhleelBowPlain', 'SaxhleelArrowBarbed+4', 'SaxhleelWarclub01', 'SaxhleelDagger+2'], ['SaxhleelMace+2', 'SaxhleelSword', 'SaxhleelArrowForked+4']]
GIFT = dict(sax=['ElvesEar', 'Shell01', 'MudcrabToken+2', 'GhostToken', 'FoodApple', 'BirdEgg02', 'AmberBee', 'GiantLichen', 'Pearl', 'FishToken'], mix=['GlazedCup01>BoneMeal', 'ElvesEar', 'Shell01', 'GhostToken', 'FoodApple', 'Pearl'],
            dun=['BoneMeal', 'GlazedCup01', 'FoodApple', 'GlazedGoblet01', 'Pearl', 'SaltriceFlatbread', 'JazBay+2'], nine=['FoodApple', 'Gold001+2', 'GlazedCup01', 'Thistle01', 'Gold001', 'FoodBread01B', 'GlazedGoblet01'], saint=['BasicPlate01>FoodApple', 'BoneMeal', 'Gold001+3', 'GlazedCup01+2', 'ElvesEar', 'GlazedGoblet01', 'BasicWoodenPlate01>SaltriceFlatbread', 'Pearl', 'FoodWineBottle02'])


# ---- what stands on a floor by a wall: the tallest first, the rest close against it. By whose it is, then by what is done there
FLOOR = dict(
    sax=['ALPAClutterPottery04 ALPAClutterPottery03 ALPAClutterPottery01', 'ALPAClutterBasket01 ALPAClutterBasket02 ALPAClutterPottery06', 'ALPAClutterPottery03 ALPAClutterPottery05+2', 'ALPAClutterBasket02+2 ALPAClutterPottery02', 'TreasXanmeerUrn02 XanmeerClutterPot03 XanmeerClutterPot01', 'ALPAClutterBasket01+2 FirewoodPileSmall01Cypress'],
    dun=['Glazed02Urn01 GlazedJugLarge01 GlazedPot01', 'GlazedPot02 GlazedPot01 GlazedJugSmall01', 'GlazedJugLarge01+2 Basket03', 'Glazed02Jug01 GlazedPot02 GlazedJugSmall01', 'Basket04 BasketClosed01 GlazedPot01'],
    imp=['Basket04 Basket01 Bucket01', 'MeadBarrel01+2 Bucket02a', 'BasketClosed01+2 GlazedJugLarge01', 'Basket05 Bucket01', 'MeadBarrel01 CastIronPotMedium01 Bucket01'],
    good=['TreasXanmeerUrn01 GlazedJugLarge01 GlazedPot01', 'Glazed02Urn01 Glazed02Jug01', 'GlazedPot02+2 GlazedJugSmall01', 'BasketClosed01 Basket04'])
FLOOR_OF = {'HideStore': ['CrocodilePelt*4', 'Bucket02a Bucket01', 'Leather01*5 LeatherStrips', 'BasketClosed01 Basket04'], 'WestForge': ['OreIron+4', 'Bucket02a Firewood01*2', 'OreCorundum+3 Bucket01', 'MeadBarrel01 Bucket01'], 'StoneMarket': ['XanmeerClutterPot03 XanmeerClutterPot01+2', 'TreasXanmeerUrn01 TreasXanmeerUrn02', 'OreMoonstone+4', 'BasketClosed01+2 Basket04'],
            'GuildGranary': ['BasketClosed01+3', 'Basket05 Basket04', 'BasketClosed01+2 Bucket01', 'Wheat+3'], 'Riana': ['ALPAClutterScrollsChest01', 'BasketClosed01 Basket04', 'ALPAClutterPottery04 ALPAClutterPottery03']}
FLOOR_OF['Riana.1'] = FLOOR_OF['Riana']
BEDSIDE = dict(sax=['ALPAClutterPottery02', 'GlazedCup01', 'DollTurtle', 'SaxhleelBoneFlute', 'ALPAClutterPottery05'], dun=['GlazedCup01', 'GlazedJugSmall01', 'GlazedGoblet01', 'BOOK'], imp=['BasicTankard01', 'Flagon', 'BasicTankard01 BasicWoodenBowl01', 'BOOK'])
FULL = dict(few=.30, some=.38, full=.46)          # how much of a top is covered when enough has been laid


# What our pictures show for a word of told.py: the loose piece nearest to it. The game's own things are laid by skyrim-argonia.
HELD = told.words()[0]; TRAYS = ['BasicPlate01', 'BasicWoodenPlate01', 'GlazedPlate01', 'SilverPlate01', 'BasicWoodenBowl01']
SHOW = dict(shell='Shell01', feather='HawkFeathers', flute='SaxhleelBoneFlute', whistle='SaxhleelBoneFlute', doll='DollTurtle', toy='DollTurtle', drum='Drum', knife='BasicKnife01', dagger='SaxhleelDagger', candle='GlazedCandles01', lamp='Lantern01', lantern='Lantern01', coin='Gold001+3', money='Gold001+4', letter='PaperRoll', list='PaperRoll', map='ALPAClutterScrolls02', chart='ALPAClutterScrolls04', deed='PaperRoll', contract='PaperRoll', receipt='PaperRoll', invoice='PaperRoll', manifest='ALPAClutterScrolls05', petition='PaperRoll', deposition='PaperRoll', report='PaperRoll', permit='PaperRoll+2', certificate='PaperRoll', paper='PaperRoll', drawing='PaperRoll', scroll='ALPAClutterScrolls01', folio='RuinedBook02', ledger='Book0ArgonianAccountBook1', register='Book0ArgonianAccountBook3', tally='Book0ArgonianAccountBook3', quill='Quill01', inkwell='Inkwell01 Quill01', ink='Inkwell01', shirt='RuinsLinenPile01', linen='RuinsLinenPile01*2', robe='RuinsLinenPile01', rag='BloodyRags01', bandage='RuinsLinenPile01', coat='RuinsLinenPile01', pillow='RuinsLinenPile01', leather='Leather01', strap='LeatherStrips', thong='LeatherStrips', twine='LeatherStrips', cord='LeatherStrips', pelt='CrocodilePelt', hide='HorseHide', hammer='BlacksmithHammer01', mallet='BlacksmithHammer01', saw='Saw01', tong='BlacksmithTongs01', bucket='Bucket01', pail='Bucket02a', basket='ALPAClutterBasket02', ladle='WoodenLadle01', spoon='WoodenLadle01', scoop='WoodenLadle01', kettle='Kettle01', tankard='BasicTankard01', beer='BasicTankard01', ale='BasicTankard01', flask='Flagon', bottle='FoodWineBottle02', wine='FoodWineAlto', goblet='GlazedGoblet01', silver='SilverGoblet01', ewer='SilverJug01', gem='GemGarnet', amber='AmberBee', lockpick='Lockpick', axe='SaxhleelWarAxe', ingot='IngotIron', charcoal='Charcoal', skull='BoneMeal', tooth='SkeeverTail', bread='FoodBread01A', loaf='FoodBread01B', crust='FoodBread01A', bun='FoodSweetroll', cake='FoodSweetroll', pie='FoodSweetroll', cheese='FoodCheeseWedge01', apple='FoodApple', fruit='FoodApple02', cabbage='FoodCabbage', potato='FoodPotato+3', tomato='FoodTomato+2', carrot='FoodCarrot+2', leek='FoodLeek+2', garlic='Garlic+2', fish='CritterPondFish02Ingredient', crab='MudcrabChitin', fowl='FoodChicken', meat='FoodBeefCooked', egg='BirdEgg01+2', honey='BeeHoneyComb', mushroom='Mushroom03+2', herb='Lavender', flower='Lavender', leaf='ElvesEar', garland='FrostMirriam', wreath='FrostMirriam', wheat='Wheat', grain='Wheat', salt='SaltPile', soup='MarshmerrowSoup', stew='SaltriceNoodles', crock='ALPAClutterPottery05', gourd='XanmeerClutterPot02', saucer='BasicPlate02', dish='BasicPlate02', platter='BasicWoodenPlate01', beaker='GlazedCup01', bark='Taproot', root='Taproot', hinge='IngotIron', clothes='ClothesIron')


class Lot:
    """One household's or shop's choices, the same each time for the same house."""

    def __init__(self, k):
        self.k = k; self.rec = json.loads((ROOMS/f'{k}.json').read_text()); L = self.rec['built']['lives']; self.r = random.Random(sum(ord(c)*(i+7) for i, c in enumerate(k))); self.base = k.split('Return')[0].split('.')[0]
        self.f = json.loads((ROOMS/f'furnish/{k}.json').read_text()); trade = {t for t in POOR if any(t in (x.get('why') or '') for x in self.f['things'])}
        self.eat = 'dun' if L == 'Dunmer' else 'sax' if 'Saxhleel' in L else 'imp'
        if k in WATCH and self.r.random() < .5: self.eat = 'imp'
        self.ware = WARE['good' if k in GOOD else 'watch' if k in WATCH else 'plain' if trade or 'Stilt' in k else 'glazed' if self.eat != 'sax' or sum(map(ord, k)) % 3 == 0 else 'marsh']; self.turns = {}; self.met = set(); self.read = []
        self.books = list(OWN_BOOKS.get(k, BOOKS['sax' if self.eat == 'sax' else 'dun' if self.eat == 'dun' else 'imp'])); start = 0 if k in OWN_BOOKS else self.r.randrange(len(self.books)); self.books = self.books[start:]+self.books[:start]

    def turn(self, name, xs, n=1):
        """The next n of a list, going round, starting somewhere of this house's own."""
        i = self.turns.setdefault(name, self.r.randrange(len(xs))); self.turns[name] = i+n; return [xs[(i+j) % len(xs)] for j in range(n)]

    def kin(self, e):
        """This piece or the next of its kin."""
        for x in self.turn('kin '+e, KIN[e], len(KIN[e])) if e in KIN else [e]:
            self.turn('kin '+e, KIN.get(e, [e]))
            if x in SIZE and not (x in ALONE and x in self.met): self.met.add(x); return x
        return e

    def book(self):
        b = next((b for b in self.books if b not in self.read), None); self.read += [b] if b else []; return b

    def spoken(self, g):
        """The things a row's words speak of, as our pictures can show them; skyrim-argonia lays its own from the same words."""
        w = self.ware; own = dict(cup=w['cup'], mug=w['cup'], bowl=w['bowl'], plate=w['plate'], jug='Flagon', pitcher='Flagon', pot='CastIronPotSmall01', jar='ALPAClutterPottery02', book='BOOK', novel='BOOK', volume='BOOK', primer='BOOK', hymnbook='BOOK', journal='BOOK'); out = []
        for part in re.split(', | and ', told.said(g['why'])):
            e = [x for n in told.names(part, HELD) for x in [own.get(n) or SHOW.get(n)] if x]
            if e: out.append(e[0] if len(e) == 1 or 'BOOK' in e[0] or e[0] not in TRAYS+[w['plate'], w['bowl']] else f'{e[0]}>{e[1]}' if 'BOOK' not in e[1] else e[0])
        return out

    def setting(self, food=True): w = self.ware; return f"{w['plate']}>{self.turn('dish', DISH[self.eat])[0]} {w['cup']}" if food else f"{w['plate']} {w['cup']}"

    def groups(self, g, piece, boards):
        """The groups for one row of goods, most wanted first."""
        w = self.ware; kind, why, k = g.get('of') or g['goods'], told.base(g['why']), self.k; e = self.eat; n = dict(few=1, some=2, full=4)[g['amount']]*max(1, boards)
        if kind == 'tools': return BENCH.get(why) or BENCH['the tools of the house']
        if kind == 'arms': return self.turn('arms', ARMS)[0]
        if kind == 'offerings':
            at = g['put']['on']; who = 'nine' if k == 'Nine' else 'saint' if k == 'SaintRoris' else 'dun' if 'ancestor-niche' in at else 'mix' if 'ancestor things' in why else 'sax'
            if at.startswith('altar'): return ['SilverGoblet01', 'SilverPlate01>FoodBread01B', 'Glazed02Urn01', 'SilverPlate01>FoodApple', *self.turn('gift', GIFT[who], 4)]          # the great altar: the best vessels first
            return self.turn('gift', GIFT[who], 8 if who == 'saint' else 3)
        if kind == 'for sale':
            S = SALE.get(why) or SALE.get(k) or SALE.get(self.base) or KEEP[e]; return self.turn('sale'+(why if why in SALE else ''), S, min(len(S), max(4, n+2)))
        if kind == 'papers':
            busy = piece in ('open shelf', 'long shelf', 'wall shelf')
            if busy: return self.turn('scrolls', SCROLLS, max(1, boards))+['BOOK']*(5 if k.startswith('Riana') else 1)+(['PaperRoll'] if boards > 1 else [])
            return ['PaperRoll', 'Inkwell01 Quill01']+(['BOOK'] if len(self.read) < (9 if k.startswith('Riana') else 3) else [])+([w['cup']] if self.r.random() < .5 else [])+(['ALPAClutterScrolls01'] if g['amount'] == 'full' or 'ledger' in why or 'claims' in why else [])
        if kind == 'household':
            if 'dice' in why: return ['BasicTankard01+3', 'Gold001+4', 'MudcrabToken+2']
            if 'robe' in why or 'vestments' in why: return ['RuinsLinenPile01*2', 'RuinsLinenPile01*3', 'RuinsLinenPile01', 'RuinsLinenPile01*2']
            return self.turn('keep', KEEP[e], 2+(boards > 1)*2)+self.turn('used', USED, 1+(boards > 1))+([w['cup']+'+2', w['jug']] if boards > 1 else [])
        if 'forty' in why: return [f"{w['bowl']}*6", 'BasicPlate01*6', 'BasicPlate01*5', 'BasicWoodenBowl01*4', 'GlazedCup01+5', 'BasicWoodenBowl01*4', 'BasicPlate01*4', 'GlazedJugSmall01']
        if 'next dinner' in why: return [self.setting(False), self.setting(False), w['jug'], f"{w['plate']}*3"]
        if boards: return [f"{w['plate']}*{self.r.randint(2, 4)}", f"{w['cup']}+3", f"{w['bowl']}*{self.r.randint(2, 3)}", w['jug'], *self.turn('dry', [d for d in DRY[e] if d.split('+')[0] in SIZE], 2), f"{w['cup']}+2", self.turn('drink', DRINK[e])[0], w['pot']]
        if 'cut up' in why: return [self.turn('raw', RAW[e])[0], w['bowl'], *self.turn('dry', [d for d in DRY[e] if d.split('+')[0] in SIZE])]
        out = [self.setting()]
        if 'noon' in why: return [f"{w['plate']}*2 {w['cup']}", f"{w['bowl']}>{self.turn('soup', SOUP[e])[0]}", w['jug']]
        if 'fruit' in why: return [f"{w['plate']}>FoodApple {w['cup']}", f"{w['plate']}>SaltriceFlatbread", w['jug'], w['cup']]
        if 'bowls' in why: return [f"{w['bowl']}*{3 if g['amount'] == 'some' else 2}", f"{w['plate']}>{self.turn('dish', DISH[e])[0]}", w['cup']+'+2', self.turn('drink', DRINK[e])[0]]
        return out+[self.setting() for _ in range(n)]+[f"{w['bowl']}>{self.turn('soup', SOUP[e])[0]}", self.turn('drink', DRINK[e])[0]]


def small(e):
    """A thing's own box: its middle from its origin, half its width and depth, its foot and its height."""
    s = SIZE[e]; o = s['from']; return np.array([o[0]+s['size'][0]/2, o[1]+s['size'][1]/2]), s['size'][0]/2, s['size'][1]/2, o[2], s['size'][2]


def rect(at, a, hx, hy, more=0.): return Polygon(turned([[-hx-more, -hy-more], [hx+more, -hy-more], [hx+more, hy+more], [-hx-more, hy+more]], a)+np.asarray(at))


class Top:
    """One level things stand on: where it is free, which way is along it, and how high a thing may be."""

    def __init__(self, free, along, z, head): self.free, self.d, self.z, self.head = free, np.asarray(along, float), z, head; q = np.array(free.convex_hull.exterior.coords)@np.array([self.d, [-self.d[1], self.d[0]]]).T; self.lo, self.hi = q.min(0), q.max(0)


def tops(k, rec, F, world, on):
    """The levels of what a row of goods lies on."""
    P = table()['pieces']; T = {r['id']: Thing(r, P[r['piece']], r['pose']) for r in F['things'] if 'pose' in r and 'piece' in r}; out = []
    if on in T:
        t = T[on]; L = sorted(t.piece['tops'], key=lambda q: q['z']); along = turned([1, 0], t.pose[3])
        if t.piece['kind'] in ('container',): L = L[-1:]
        for i, q in enumerate(L): out.append((Polygon(t.world(q['outline'])).buffer(-.012).difference(LineString([t.world([[0, y_]])[0] for y_ in (-.5, .5)]).buffer(.03) if t.row['piece'] == 'dres drawer shelf' and i < len(L)-1 else Polygon()), along, t.pose[2]+q['z'], (L[i+1]['z']-q['z']-.05) if i+1 < len(L) else .55))
        out = [(f, d, z, min(h, .26) if z-t.pose[2] > 1.7 else h) for f, d, z, h in out]          # on a dresser's head one low thing, clear of the vault
    else:
        q = next(q for q in rec['reserves'] if q['id'] == on); x, y, z, a = q['position']; w, d = q['extent'][:2]; s = .03; X = np.arange(-w/2+s, w/2, s); Y = np.arange(-d/2+s, d/2, s) if on.startswith('altar') else np.arange(s, d+.16, s); G = np.array([[u, v] for v in Y for u in X]); W = turned(G, a)+[x, y]
        up = 1.32 if 'niche' in on or 'shrine' in on else 2.0; h = z+up-world.cast(np.c_[W, np.full(len(W), z+up)], [0, 0, -1]); ok = (h > z+(.7 if on.startswith('altar') else .3)) & (h < z+up-.12)
        if not ok.any(): return []
        v, n = np.unique((h[ok]/.02).round().astype(int), return_counts=True); lvl = [v[np.argmax(n)]]
        for l in lvl:
            m = ok & (abs(h/.02-l) < .8); out.append((unary_union([box(u-s/2-.001, v_-s/2-.001, u+s/2+.001, v_+s/2+.001) for u, v_ in G[m]]), None, float(np.median(h[m])), .8))
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); out = [(affine_transform(f, [*R[0], *R[1], x, y]).buffer(-.01), R[:, 0], zz, hh) for f, _, zz, hh in out]
    res = []
    for f, d, z, head in out:
        for i, t in T.items():
            if i == on or t.piece['kind'] in ('rug', 'over', 'hung'): continue
            for lo, hi, O in t.layers():
                if hi > z+.03 and lo < z+min(head, .5):
                    for o in O:
                        g = Polygon(o).buffer(.015)
                        if g.intersects(f): f = f.difference(g)
        f = max(getattr(f, 'geoms', [f]), key=lambda g: g.area) if not f.is_empty else f
        if not f.is_empty and f.area > .01: res.append(Top(f, d, z, head))
    return res


def read(text):
    """A group as its things: [(piece, how many upward, [what lies on it])], anchor first."""
    out = []
    for w in text.split():
        w, _, over = w.partition('>'); w, _, side = w.partition('+'); w, _, up = w.partition('*'); out += [(w, int(up or 1), over or None)]*int(side or 1)
    return out


def lay(k):
    """[(rows, what found no room)] for one interior."""
    lot = Lot(k); F = lot.f; world = furnishing.World(np.load(WORK/k/'shell.npy'), C.read_solids(ROOMS/f'solids/{k}.json')); PC = {r['id']: {'scroll shelf': 'open shelf', 'drawer shelf': 'open shelf', 'desk': 'work table'}.get(own.like(r.get('piece')), own.like(r.get('piece'))) for r in F['things']}; rows = []; out = []; lots = {}
    def put(got, on, goods, owner):
        for e, at, z, a, hx, hy in got:
            p = at-turned(small(e)[0], a); r = SIZE[e]
            rows.append(dict(id=f'loose-{len(rows)+1}', edid=e, record=r['record'], on=on, **({'goods': goods} if goods else {}), **({'laid': LAID[e]} if e in LAID else {}), pose=[round(float(p[0]), 3), round(float(p[1]), 3), round(float(z-r['from'][2]), 3), round(a % (2*math.pi), 4)], owner=owner))
    def things(text):
        said_ = text
        if 'BOOK' in text.split() or 'BOOK' in text:
            b = lot.book()
            if not b: return []
            text = text.replace('BOOK', b)
        got = [(q[0] if q[1] > 1 else lot.kin(q[0]), q[1], lot.kin(q[2]) if q[2] else None) for q in read(text) if q[0] in SIZE]
        for j, (e, n, over) in enumerate(got):          # one book of a kind in a house: a second ledger is a roll of papers
            if SIZE[e]['record'] == 'BOOK' and text != e or e.startswith('Book0'): got[j] = ('PaperRoll', n, over) if e in lot.read and 'BOOK' not in said_ else got[j]; lot.read.append(e)
        return got
    for g in F['things']:
        if g['role'] == 'goods' and 'on' in g['put']: lots.setdefault(g['put']['on'], []).append(g)
    for r in F['things']:          # a table or a shelf nobody wrote goods for has its owner's things on it all the same
        if PC[r['id']] in ('work table', 'small table', 'open shelf', 'long shelf', 'wall shelf') and r['id'] not in lots: lots[r['id']] = [dict(id=None, put={'on': r['id']}, goods='household', owner=r.get('user') or H.LIFE[k][1], amount='few', why='')]
    for on, G in lots.items():
        L = tops(k, lot.rec, F, world, on); room = [prep(t.free) for t in L]; taken = [[] for _ in L]; boards = len(L) if PC.get(on) in ('open shelf', 'long shelf', 'wall shelf') else 0; at = 0
        if not L: out.append((on, 'no flat top was met')); continue
        full = [t.free.area for t in L]; cover = lambda l: sum(q.area for q in taken[l])/full[l]
        for g in G:
            for again in range(4):          # until enough of it is covered
                spoken = lot.spoken(g) if not again else []; todo = spoken+lot.groups(g, PC.get(on), boards)[len(spoken)//2 if spoken else 0:]; per = max(1, math.ceil(len(todo)/len(L))); most = max(FULL[g['amount']], .42 if PC.get(on) == 'wall shelf' else 0.)*(1. if boards or (g.get('of') or g['goods']) in ('for sale', 'arms') else .8)
                if again and (g['goods'] == 'offerings' and on.startswith('altar') or min(cover(l) for l in range(len(L))) > most): break
                for j, text in enumerate(todo):
                    order = sorted(range(len(L)), key=lambda l: (cover(l) > most, (l-at) % len(L))) if boards else range(len(L))
                    if again and cover(order[0]) > most: break
                    items = things(text)
                    if not items: continue
                    for l in order:
                        s = lot.r.uniform(.08, .92) if again else (.5+(j//len(L)) % per)/per+lot.r.uniform(-.12, .12); got = group(L[l], room[l], taken[l], items, s, lot.r, boards)
                        if got: put(got, on, g['id'], g['owner']); at = l+1; break
                    else:
                        if not again: out.append((on, f'{text}: no room'))
    walls(lot, put, rows, world); floors(k, lot, world, things, put, out); return rows, out


# ---- what hangs along a stretch of wall. Each piece is one the game or a mod already hangs; HANG says which way it looks and how far its top is under the peg
STRUNG = dict(sax=['HangingElvesEar01', '01fishhanging', 'HangingGarlicBraid', '01fishhanging2', 'HangingFrostMirriam'], dun=['HangingGarlicBraid', 'HangingFrostMirriam', 'HangingElvesEar01', 'HangingGarlicBraid'], imp=['HangingGarlicBraid', 'HangingRabbit02', 'HangingPheasant01', 'HangingFrostMirriam'])
WOVEN = ['WallBasket01', 'WallBasketHex04', 'WallBasket03', 'WallBasket04']
KEYS = ['KeyPegHolder01']


def walls(lot, put, rows, world):
    """The goods rows that hang: things in a line along the wall, their tops near one height, never quite evenly spaced."""
    P = table()['pieces']; wallside = [Thing(r, P[r['piece']], r['pose']) for r in lot.f['things'] if 'pose' in r and 'piece' in r and P[r['piece']]['kind'] not in ('rug',)]; w_ = WORK/lot.k/'windows.json'; panes = json.loads(w_.read_text()) if w_.exists() else []
    for g in lot.f['things']:
        if g['role'] != 'goods' or 'hung' not in g['put'] or 'pose' not in g: continue
        x, y, z, a = g['pose']; w = g['wide']; top = z+.7; S = STRUNG[lot.eat] if g['goods'] == 'kitchen' else WOVEN+KEYS if g['goods'] == 'tools' else WOVEN; along = turned([1, 0], a); out_ = turned([0, -1], a); u = -w/2; got = []
        while True:
            e = next((q for q in lot.turn('hang'+g['goods'], S, len(S)) if q in SIZE and small(q)[1]*2 <= w/2-u+.001 and (small(q)[1] < .5)), None); lot.turn('hang'+g['goods'], S, 2)
            if e is None: break
            c, hx, hy, low, h = small(e); m = np.array([x, y])+along*(u+hx)-out_*(.08-hy-.005); got.append((e, m, top-h-lot.r.uniform(0, .05), a, hx, hy)); u += 2*hx+lot.r.uniform(.05, .14)
        if got:          # the line sits in the middle of its stretch
            spare = (w/2-u)/2+.04; got = [(e, m+along*max(spare, 0), zz, aa, hx, hy) for e, m, zz, aa, hx, hy in got]
        def free(e, m, z, hx, hy):          # not into what stands on a shelf or a table under it
            low, h = small(e)[3:]; lo, hi = z, z+h
            c_, mx, my = small(e)[:3]; g_ = rect(m, g['pose'][3], mx, my)          # nor across a window and its stones, a corbel, or what hangs there already
            if any(min(hi, z1)-max(lo, z0) > .03 and g_.intersects(LineString([(x0, y0), (x1, y1)]).buffer(.18, cap_style='square')) for x0, y0, x1, y1, z0, z1 in panes) or any(min(hi, t_.pose[2]+b_)-max(lo, t_.pose[2]+a_) > .02 and any(Polygon(o_).buffer(.03).intersects(g_) for o_ in O_) for t_ in wallside for a_, b_, O_ in [(l0-t_.pose[2], l1-t_.pose[2], oo) for l0, l1, oo in t_.layers()]): return False
            if world.inside(np.array([[*(m+turned([x_, y_], g['pose'][3])), z_] for x_ in np.linspace(-hx, hx, 5) for y_ in (0., -hy) for z_ in np.linspace(lo+.04, hi-.04, 4)]), .02).any(): return False
            for q in rows:
                c, qx, qy, _, qh = small(q['edid']); p = np.array(q['pose'][:2])+turned(c, q['pose'][3]); b = q['pose'][2]+SIZE[q['edid']]['from'][2]
                if q['on'] != 'wall' and b < hi+.02 and b+qh > lo-.02 and np.hypot(*(p-m)) < max(hx, hy)+max(qx, qy)+.02: return False
            return True
        put([q for q in got if free(q[0], q[1], q[2], q[4], q[5])], 'wall', g['id'], g['owner'])


# what a stretch of floor holds, by the kind of its row; else by whose house it is (FLOOR)
ALONG = dict(fuel=['FirewoodPileSmall01', 'Firewood01*3 Firewood01*2', 'Firewood01*2 Bucket01'], tools=['Bucket02a Bucket01', 'Basket05 Firewood01*2', 'Bucket01 Leather01*3', 'BasketClosed01 Basket04'],
             kitchen=['CastIronPotMedium01 CastIronPotSmall01', 'Bucket02a Basket04', 'GlazedJugLarge01 CastIronPotSmall01'])


def floors(k, lot, world, things, put, out=()):
    """What stands on the floor: a cluster against a wall here and there, never where somebody walks or a use needs the room, and something by each bed."""
    rec, F = lot.rec, lot.f; P = table()['pieces']; T = [Thing(r, P[r['piece']], r['pose']) for r in F['things'] if 'pose' in r and 'piece' in r]; runs = [r for r in F['things'] if r['role'] == 'goods' and 'against' in r['put'] and 'pose' in r]; kind = 'good' if k in GOOD else lot.eat; Q = {q['id']: q for q in rec['reserves']}; held = {r['put'].get('fills') for r in F['things']}
    def spot(at, size, turn, more=0.): x, y = at[:2]; w, d = size[:2]; return Polygon(turned([[-w/2-more, -more], [w/2+more, -more], [w/2+more, d+more], [-w/2-more, d+more]], turn)+[x, y])
    for room in rec['rooms']:
        z = room['floor']; o = Polygon(room['outline']).buffer(0)
        if o.is_empty or o.area < 3: continue
        s = .06; x0, y0, x1, y1 = o.bounds; G = np.stack(np.meshgrid(np.arange(x0+s/2, x1, s), np.arange(y0+s/2, y1, s)), -1).reshape(-1, 2)
        import shapely as sh
        G = G[sh.contains_xy(o.buffer(-.02), G[:, 0], G[:, 1])]; hit = z+1.2-world.cast(np.c_[G, np.full(len(G), z+1.2)], [0, 0, -1]); ok = abs(hit-z) < .03; floor = unary_union(sh.box(*(G[ok]-s/2-.001).T, *(G[ok]+s/2+.001).T)) if ok.any() else Polygon()
        stand = [Polygon(q).buffer(0) for t in T if t.piece['kind'] not in ('hung', 'over', 'rug') for lo, hi, O in t.layers() if lo < z+1 and hi > z+.02 for q in O if lo > z-.4]
        bare = floor.buffer(-.02)-unary_union([q.buffer(.05) for q in stand]); near = lambda p: abs(p[2]-z) < .6
        keep = [sh.Point(p[:2]).buffer(.62) for p in rec['checks'].values() if near(p)]+[sh.Point(d['arrival'][:2]).buffer(1.1) for d in rec['doors'] if near(d['arrival'])]+[spot(d['position'], (d['width']+.3, 1.5), d['position'][3]) for d in rec['doors'] if near(d['position'])]
        keep += [sh.Point(u['at'][:2]).buffer(.6) for u in rec['uses'] if near(u['at'])]+[spot(q['position'], q['extent'], q['position'][3], .1) for i, q in Q.items() if near(q['position']) and i not in held and q['role'] != 'light']
        keep += [sh.Point(np.array(t.middle())+t.way(t.piece['front'])*(t.half(t.way(t.piece['front']))+.35)).buffer(.35) for t in T if abs(t.pose[2]-z) < .6 and t.piece['kind'] not in ('hung', 'over', 'rug')]
        keep += [Polygon(q).buffer(-.12) for t in T if t.piece['kind'] == 'rug' and abs(t.pose[2]-z) < .3 for lo, hi, O in t.layers() for q in O]          # a rug is walked on
        free = bare-unary_union(keep); walk = floor.buffer(-.02)-unary_union([q.buffer(.33) for q in stand]); base = max((q.area for q in getattr(walk, 'geoms', [walk])), default=0)
        def try_(text, cands, on, owner, goods=None, gap=.7):
            nonlocal free, walk, base
            items = things(text)
            if not items or free.is_empty: return False
            e, up, over = items[0]; c, hx, hy, _, h = small(e)
            for p, d, out_ in ((p, d, v) for p, d in cands for v in (.04, .11, .19, .28)):          # off the wall by its skirting
                a = math.atan2(d[1], d[0])+lot.r.uniform(-.12, .12); at = np.array(p)+np.array([-d[1], d[0]])*(min(hx, hy)+out_); a += math.pi/2 if hy > hx*1.3 else 0; q = rect(at, a, hx, hy)
                if not free.contains(q): continue
                t = Top(free.intersection(sh.Point(at).buffer(1.)), d, z, 1.6); t.free = max(getattr(t.free, 'geoms', [t.free]), key=lambda g: g.area); got = [(e, at+[lot.r.uniform(-.01, .01), lot.r.uniform(-.01, .01)], z+j*(NEST['bowl'] if h > .1 else h), a+(lot.r.uniform(-.3, .3) if j else 0), hx, hy) for j in range(up)]; mine = [q]
                for e2, up2, _ in items[1:]:
                    c2, hx2, hy2, _, h2 = small(e2); best = None
                    for u in np.arange(0, math.tau, .3):
                        for r in (max(hx, hy)+max(hx2, hy2)+.01, max(hx, hy)+max(hx2, hy2)+.12):
                            p2 = at+[math.cos(u)*r, math.sin(u)*r]; q2 = rect(p2, a+.4*u, hx2, hy2)
                            if t.free.contains(q2) and not any(q2.intersects(m) for m in mine):
                                w = o.exterior.distance(sh.Point(p2))
                                if on == 'floor' and w > max(hx2, hy2)+.3 and all(q.distance(q2) > .2 for q in stand): continue          # beside its fellow, but out on the open floor
                                best = min(best, (w, r, tuple(p2), a+.4*u)) if best else (w, r, tuple(p2), a+.4*u)
                    if best: _, _, p2, a2 = best; mine.append(rect(p2, a2, hx2, hy2)); got += [(e2, np.array(p2), z+j*h2, a2, hx2, hy2) for j in range(up2)]
                M = unary_union(mine); after = walk-M.buffer(.33); big = max((g.area for g in getattr(after, 'geoms', [after])), default=0)
                if big < base-M.buffer(.33).area-.25: continue          # it would shut somebody in
                put(got, on, goods, owner); free = free-M.buffer(gap if on == 'floor' else .05); walk, base = after, big; return True
            return False
        E = []
        ring = np.array(o.exterior.coords)
        if not o.exterior.is_ccw: ring = ring[::-1]
        for a, b in zip(ring[:-1], ring[1:]):
            L = math.dist(a, b)
            if L < .3: continue
            d = (b-a)/L; E += [(a+d*u, d, min(u, L-u)) for u in np.arange(.2, L-.1, .15)]
        lot.r.shuffle(E); E.sort(key=lambda e: round(min(e[2], 1.)*2)); C_ = [(p, d) for p, d, _ in E]; who = H.LIFE[k][1]
        for t in T:
            if t.piece['kind'] == 'bed' and abs(t.pose[2]-z) < .6:
                m = t.middle(); c = [(m+t.way(w)*(t.half(t.way(w))+.03)+t.way(v)*(t.half(t.way(v))*u), turned(t.way(w), -math.pi/2)) for u in (.7, .45, .85, .2) for w, v in (('+x', '-y'), ('-x', '-y'), ('+y', '-x'), ('-y', '-x'), ('+x', '+y'), ('-x', '+y'), ('+y', '+x'), ('-y', '+x'))]
                try_(lot.turn('bed', BEDSIDE[lot.eat])[0], c, t.id, t.row.get('user') or who)
        S = FLOOR_OF.get(k) or (FLOOR['good']+FLOOR['sax'][:4]+FLOOR['dun']+FLOOR['imp'][:2] if k == 'ThornPalace' else FLOOR[kind])
        mine = [g for g in runs if abs(g['pose'][2]-z) < .3 and o.buffer(.3).contains(sh.Point(g['pose'][:2]))]
        for g in mine:          # the stretches of wall furnish.json gives to goods: filled from end to end
            x, y, _, a = g['pose']; d = -turned([1, 0], a); w = g['wide']; back = np.array([x, y])+turned([0, .25], a); L = ALONG.get(g['goods']); C2 = [(back+d*u, d) for u in np.arange(-w/2+.12, w/2-.1, .06)]; n = 0
            for _ in range(int(round(w/.5))+2): n += try_(lot.turn('along'+g['goods'], L)[0] if L and lot.r.random() < .7 else lot.turn('floor', S)[0], C2, 'floor', g['owner'], g['id'], .02)
            if not n: out.append((g['id'], 'nothing found room there'))
        for _ in range(int(np.clip(round(room['area']/11), 1, 5)) if not mine else 0): try_(lot.turn('floor', S)[0], C_, 'floor', who)


def group(t, free, taken, items, share, r, boards):
    """Where the things of one group lie on a top, or None if its first one does not fit. Each goes as near the first as it can."""
    n = np.array([-t.d[1], t.d[0]]); got = []; mid = np.array([t.lo[0]+(t.hi[0]-t.lo[0])*share, (t.lo[1]+t.hi[1])/2]); first = None; mine = []
    for e, up, over in items:
        c, hx, hy, _, h = small(e); kind = 'plate' if 'Plate' in e else 'bowl'; step = NEST[kind] if 'Plate' in e or 'Bowl' in e else h
        if e.startswith('XanmeerClutterPot02'): step = .1
        while up > 1 and h+step*(up-1) > t.head: up -= 1
        if h+step*(up-1) > t.head: continue
        long = max(hx, hy) > 1.6*min(hx, hy); base = math.atan2(t.d[1], t.d[0])+(math.pi/2 if hy > hx else 0); goal = mid if first is None else first+[r.choice([-1, 1])*.05, r.uniform(-.05, .05)]
        U = np.arange(t.lo[0]+.04, t.hi[0]-.03, .03); V = np.arange(t.lo[1]+.03, t.hi[1]-.02, .03); C_ = np.array([[u, v] for u in U for v in V]) if len(U) and len(V) else np.zeros((0, 2)); best = None
        want = .29 if first is not None and ('Cup' in e or 'Tankard' in e or 'Goblet' in e) and 'Plate' in items[0][0] else 0.
        order = np.argsort(np.abs(np.hypot(*(C_-goal).T)-want)+(np.abs(C_[:, 1]-mid[1])*.3 if boards else 0)) if len(C_) else []
        for a in ([base+r.uniform(-.16, .16)+(math.pi if r.random() < .5 else 0), base] if long else [r.uniform(0, 2*math.pi) if hx*hy < .035 and abs(hx-hy) < .03 else base+r.uniform(-.35, .35), base]):
            for i in order[:900]:
                p = t.d*C_[i, 0]+n*C_[i, 1]; k_ = .68 if boards and re.search('Basket0|Bowl|LeatherStrips', e) else .94; q = rect(p, a, hx*.94, hy*.94); in_ = q if k_ > .9 else rect(p, a, hx*k_, hy*k_)          # a round thing may stand a little over a board's edge
                if free.contains(in_) and not any(q.intersects(o) for o in taken) and not any(q.intersects(o) for o in mine): best = (p, a, q, C_[i]); break
            if best: break
        if not best:
            if first is None: return None
            continue
        p, a, q, at = best; first = at if first is None else first; mine.append(q); z = t.z
        for j in range(up): got.append((e, p+[r.uniform(-.008, .008), r.uniform(-.008, .008)] if j else p, z+step*j, a+(r.uniform(-.2, .2) if j else 0), hx, hy))
        if over and over in SIZE:
            hz = z+step*(up-1)+(.03 if 'Plate' in e else .045); got.append((over, p+[r.uniform(-.015, .015), r.uniform(-.015, .015)], hz, a+r.uniform(-.6, .6), *small(over)[1:3]))
    taken += mine; return got or None


def faults(k):
    """What is wrong with one interior's loose things, from the committed files alone: a piece nobody measured, one that rests on nothing, two in one place, a book twice, a lived-in room with nothing in it."""
    d = json.loads((ROOMS/f'loose/{k}.json').read_text())['loose']; F = json.loads((ROOMS/f'furnish/{k}.json').read_text())['things']; rec = json.loads((ROOMS/f'{k}.json').read_text()); P = table()['pieces']; T = {r['id']: Thing(r, P[r['piece']], r['pose']) for r in F if 'pose' in r and 'piece' in r}; spots = {q['id'] for q in rec['reserves']}; out = []; L = []
    for r in d:
        if r['edid'] not in SIZE: out.append(f"{r['id']}: {r['edid']} is not in loose.json"); continue
        c, hx, hy, low, h = small(r['edid']); q = rect(np.array(r['pose'][:2])+turned(c, r['pose'][3]), r['pose'][3], hx*.9, hy*.9); z = r['pose'][2]+low; L.append((r, q, z, z+h))
        if r['on'] in T and T[r['on']].piece['kind'] != 'bed':
            t = T[r['on']]
            if not any(abs(z-t.pose[2]-v['z']) < .012 or z > t.pose[2]+v['z'] for v in t.piece['tops']) or not any(Polygon(t.world(v['outline'])).buffer(.03).contains(q.centroid) for v in t.piece['tops']): out.append(f"{r['id']}: {r['edid']} does not lie on {r['on']}")
        elif r['on'] not in T and r['on'] not in ('floor', 'wall') and r['on'] not in spots: out.append(f"{r['id']}: {r['on']} is not in the room")
    for i, (a, q, lo, hi) in enumerate(L):
        for b, q2, lo2, hi2 in L[i+1:]:
            if lo2 < hi-.05 and lo < hi2-.05 and abs(lo-lo2) < .02 and q.intersection(q2).area > .12*min(q.area, q2.area): out.append(f"{a['id']} and {b['id']}: {a['edid']} and {b['edid']} are in one place")
    books = [r['edid'] for r in d if r['record'] == 'BOOK']; out += [f'{b}: twice in one house' for b in {b for b in books if books.count(b) > 1}]
    if len(d) < 3: out.append(f'only {len(d)} loose things')
    return out


def key(k): return hashlib.sha1(b''.join(p.read_bytes() for p in (HERE/'goods.py', HERE/'loose.json', ROOMS/f'furnish/{k}.json', ROOMS/f'{k}.json', ROOMS/f'solids/{k}.json', ROOT/'kits/core/furnish/table.json', own.MADE))).hexdigest()


def clear(k, rows):
    """The rows without those that would stand through another piece of the room: a lamp hung before a shelf, the shelf above."""
    P = table()['pieces']; T = [Thing(r, P[r['piece']], r['pose']) for r in json.loads((ROOMS/f'furnish/{k}.json').read_text())['things'] if r.get('pose') and r.get('piece')]
    L = [(t.row['id'], lo, hi, Polygon(o).buffer(-.015)) for t in T if t.piece['kind'] != 'rug' for lo, hi, O in t.layers() for o in O]; out = []
    for r in rows:
        c, hx, hy, _, h = small(r['edid']); z = r['pose'][2]+SIZE[r['edid']]['from'][2]; g = rect(np.array(r['pose'][:2])+turned(c, r['pose'][3]), r['pose'][3], hx*.8, hy*.8)
        if r.get('laid') or not any(i != r['on'] and min(hi, z+h)-max(lo, z) > .03 and o.intersection(g).area > .15*g.area for i, lo, hi, o in L): out.append(r)
    return out


def job(a):
    k, fresh = a; p = ROOMS/f'loose/{k}.json'; done = WORK/k/'loose.key'; h = key(k)
    if not fresh and p.exists() and done.exists() and done.read_text().split('\n')[0] == h: return k, *json.loads(done.read_text().split('\n')[1])
    rows, out = lay(k); rows = clear(k, rows); p.parent.mkdir(exist_ok=True); sold = sorted({r['edid'] for r in rows})
    p.write_text('{'+json.dumps(dict(room=k, about='each loose thing: its editor id, where its origin stands in the room (metres, turns anticlockwise; `laid`: first a quarter turn about its own x axis, top to -y, or its own y axis, top to +x), what it lies on, the furnish.json row it belongs to, its owner'))[1:-1]+',\n "loose": [\n'+',\n'.join('  '+json.dumps(r) for r in rows)+'\n ]}\n')
    res = [len(rows), sold, out]; done.write_text(h+'\n'+json.dumps(res)); return k, *res


def main(want):
    t = time.time(); ks = want or sorted(p.stem for p in ROOMS.glob('*.json'))
    with Pool(4) as p: R = list(p.imap_unordered(job, [(k, bool(want)) for k in ks]))
    for k, n, sold, out in sorted(R):
        if want or n < 3 or any('such' in w or 'met' in w for _, w in out): print(k, n, *[f'\n   {i}: {w}' for i, w in out if want or 'room' not in w])
    bad = [(k, w) for k in ks for w in faults(k)]; print(*[f'{k}: {w}' for k, w in bad[:20]], sep='\n')
    print(len(bad), 'faults;', len(R), 'interiors', sum(r[1] for r in R), 'loose things of', len({e for r in R for e in r[2]}), 'kinds;', sum(len(r[3]) for r in R), 'groups found no room', f'{time.time()-t:.0f} s'); return len(bad)


if __name__ == '__main__':
    sys.modules['goods'] = sys.modules['__main__']; sys.exit(bool(main(sys.argv[1:])))
