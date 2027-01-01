"""Our own models of the kinds of thing Skyrim holds, for the explorer's page alone. Never exported to the game.

    P = props.Shop('imp')                       # the make: arg, imp, dun or poo, whose one sheet every prop of the scene wears
    key, fit = P.piece('store barrel', row)     # a word of kits/core/furnish/table.json with its row: the prop and its 4 x 4 fit
    key, fit = P.loose('Skyrim.esm:0319E3')     # a loose thing by its id: the prop at its measured size, lying at z = 0
    key, fit = P.plant(dict(kind='fern', tall=1.1, id='x'))
    P.made[key]                                 # [dict(P, UV, N, C, I, sheet, cut, two)], as lite.readback.dressed gives a model

No game file, picture or shape is used: each is drawn here from the dressing kit's own parts and scaled to the box of the thing it
stands for. A name nothing fits gets the nearest by its box, and is listed in `P.unknown`.
"""
import functools, json, math, re, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT/'kits/core', ROOT/'cities/dressing'):
    if str(p) not in sys.path: sys.path.insert(0, str(p))
from make import K, Z, chance                                         # noqa: E402
import library, paint, shapes                                                  # noqa: E402
from lite import shade                                                # noqa: E402

import importlib.util                                                  # noqa: E402
_s = importlib.util.spec_from_file_location('dressing_props', ROOT/'cities/dressing/props.py'); dress = importlib.util.module_from_spec(_s); _s.loader.exec_module(dress)      # by its path: it has this file's name

FURNISH = ROOT/'kits/core/furnish'
T = math.tau
IRON, STEEL, GOLD, BRASS = (.50, .50, .53), (1.15, 1.18, 1.22), (1.5, 1.12, .42), (1.3, .95, .5)
RED, LEATHER = (.62, .17, .10), (.42, .26, .15)
KINDS = {}


def kind(words, box=None):
    """A prop: the words it answers to, and the size it is drawn at (its box, when it differs from what the mesh measures)."""
    def keep(f): KINDS[f.__name__.rstrip('_')] = dict(make=f, words=words.split()); return f
    return keep


def ball(k, p, r, col, row='clay', n=9, squash=1., tall=1.):
    A = np.linspace(0, math.pi, 6); k.turned((p[0], p[1], p[2]-r*tall), Z, [(r*tall*(1-math.cos(a)), max(r*math.sin(a), .001)) for a in A], row, n, col, (False, False), squash, False)


def blade(k, p0, p1, w0, w1, t, col=STEEL, row='strap', up=(0, 0, 1), point=True):
    """A flat blade along a line: a lozenge in section, drawn to a point."""
    a, b = np.asarray(p0, float), np.asarray(p1, float); d = (b-a)/np.linalg.norm(b-a); n = np.asarray(up, float); s = np.cross(d, n); S = k.S
    R = [(0., w0), (.75, w0+(w1-w0)*.75), (1., .001 if point else w1)]
    G = np.array([[a+(b-a)*u+s*w/2*x+n*t/2*z for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1), (-1, 0))] for u, w in R])
    v = S.v(row, np.array([0., .5, 1., .5, 0.])); L = np.linalg.norm(b-a)/S.metres; U = np.array([[(u*L, q) for q in v] for u, _ in R]); k.m.grid(S.mat, G, U, col, False)


# ---- small things ----
@kind('bottle wine ale mead brandy sujamma greef shein flin drink nectar potion poison theilul brew beer flask vial tonic philter draught elixir')
def bottle(k, i): dress.bottle(k, i)
@kind('bowl dish porridge soup stew chowder salt sugar powder ash meal ashes noodles dust salts')
def bowl(k, i): (dress.powder if i % 2 else dress.bowl)(k, i)
@kind('cup beaker mug tankard goblet chalice')
def cup(k, i): k.pot((0, 0, 0), [(.030, 0), (.038, .02), (.036, .06), (.042, .095)], dress.CLAY[i % 4], 12); k.round([(.036, 0, .075), (.066, 0, .066), (.064, 0, .034), (.036, 0, .022)], .005, 'clay', 5, .9)
@kind('jug ewer pitcher kettle_ milk')
def jug(k, i): dress.jug(k, i)
@kind('plate platter saucer tray')
def plate(k, i): k.turned((0, 0, 0), Z, [(0, .07), (.005, .10), (.016, .135), (.019, .130, .9), (.010, .095, .8), (.008, .003, .85)], 'clay', 16, dress.CLAY[i % 4], (True, False), grain=False)
@kind('jar crock urn_ honey jelly jam dye ink pot_ glazed mortar vase butter')
def jar(k, i): dress.jar(k, i)
@kind('bread loaf bun pie dumpling flatbread cake dough pastry sweetroll')
def loaf(k, i): dress.loaf(k, i)
@kind('cheese')
def cheese(k, i):
    A = np.linspace(.5, T, 13); c = (.92, .74, .42)
    k.turned((0, 0, 0), Z, [(0, .10), (.01, .108), (.06, .108), (.07, .10)], 'clay', 16, c, (True, True), grain=False)
    k.sheet((0, 0, .0705), (.10, 0, .0705), (.085, .05, .0705), (0, 0.004, .0705), 'clay', (.96, .84, .56))
@kind('fish trodh mullet shiner salmon trogfish snapper eelfin eel slaughterfish ray shark carp trout tadpole')
def fish(k, i):
    c = ((.62, .66, .68), (.70, .58, .44), (.50, .58, .52))[i % 3]; X = [(-.20, .006), (-.17, .018), (-.10, .040), (0, .050), (.08, .040), (.13, .016), (.15, .010)]
    k.turned((-.2, 0, .024), (1, 0, 0), [(x+.2, r*(.9), .8+.3*(j % 2)) for j, (x, r) in enumerate(X)], 'shell', 10, c, (False, False), .5, False)
    for s in (-1, 1): k.sheet((.145, 0, .024), (.21, s*.055, .026), (.20, s*.02, .024), (.145, s*.002, .024), 'shell', np.array(c)*.8); k.sheet((.21, s*.055, .0255), (.145, 0, .0235), (.145, s*.002, .0235), (.20, s*.02, .0235), 'shell', np.array(c)*.8)
    k.turned((-.165, .012, .036), (0, .4, 1), [(0, .006), (.003, .004)], 'clay', 6, .15, grain=False)
@kind('apple fruit tomato egg eggs fig plum berry berries peach orange fruits nut onion potato yam')
def fruit(k, i): c = ((.90, .22, .12), (.62, .70, .22), (1.05, .62, .20), (1.0, .92, .80))[i % 4]; ball(k, (0, 0, .036), .038, c, 'clay', 10, tall=.95); k.round([(0, 0, .066), (.004, 0, .082)], .0022, 'bark', 4, .6)
@kind('root carrot leek ginger tuber trama radish turnip garlic')
def root(k, i):
    for j in range(3): a = .25*(j-1); c = ((1., .48, .18), (.92, .82, .66), (.74, .42, .30))[i % 3]; k.round([(-.02, .035*(j-1), .018), (.05, .035*(j-1)+a*.05, .017), (.13, .035*(j-1)+a*.12, .010), (.17, .035*(j-1)+a*.17, .006)], [.017, .018, .010, .002], 'clay', 8, c); [k.sheet((-.02, .035*(j-1), .02), (-.10, .035*(j-1)+s*.03, .035), (-.10, .035*(j-1)+s*.045, .03), (-.02, .035*(j-1)+.006, .02), 'cloth', (.35, .50, .20)) for s in (-1, 1)]
@kind('mushroom fungal pholiota stinkhorn mucksponge bloatspore beacon toadstool cap spore')
def mushroom(k, i):
    c = ((.80, .55, .36), (.72, .30, .22), (.90, .84, .70))[i % 3]
    for x, y, s in ((0, 0, 1), (.045, .02, .65), (-.03, .04, .5)): k.round([(x, y, 0), (x+.004, y, .05*s)], [.012*s, .008*s], 'bone', 7, 1.); k.turned((x+.004, y, .045*s), Z, [(0, .010*s, .6), (-.004*s, .034*s, .7), (.006*s, .036*s), (.020*s, .022*s), (.026*s, .002)], 'clay', 11, c, (False, False), grain=False)
@kind('herb herbs leaf nightshade frond bamboo cane wheat wickwheat saltrice hay moss nirnroot scathecraw garland creep leaves grass cabbage hackle kotu fanik plant petals stem')
def herbs(k, i):
    c = ((.42, .54, .24), (.62, .62, .30), (.34, .46, .30))[i % 3]
    for j in range(13):
        a = (chance(j, i)-.5)*.7; L = .16+.10*chance(j, 3); p = np.array((-.09, (chance(j, 6)-.5)*.03, .012+.02*chance(j, 2))); q = p+(L*math.cos(a), L*math.sin(a), .01*chance(j, 8)); k.round([p, q], .0025, 'reed', 3, c, (False, False)); w = np.array((-math.sin(a), math.cos(a), 0))*.018; m = p+(q-p)*.55
        for f in (.35, .65, 1.): r = p+(q-p)*f; k.sheet(r-w, r+(q-p)*.16, r+w, r-(q-p)*.12, 'cloth', c)
    k.tie((-.05, 0, .018), (1, 0, 0), .05, .036, 3, .003)
@kind('candle wax taper')
def candle(k, i): k.turned((0, 0, 0), Z, [(0, .048), (.006, .055), (.014, .05), (.015, .02)], 'strap', 12, BRASS, grain=False); k.turned((0, 0, .012), Z, [(0, .019), (.03, .021), (.09, .018), (.098, .011)], 'bone', 10, (.98, .86, .60), (False, True), grain=False); k.round([(0, 0, .108), (.002, 0, .122)], .0016, 'bark', 4, .25)
@kind('lantern')
def lantern(k, i):
    k.turned((0, 0, 0), Z, [(0, .07), (.02, .075), (.028, .05)], 'strap', 8, IRON, grain=False); k.turned((0, 0, .20), Z, [(0, .078), (.015, .08), (.05, .03), (.065, .012)], 'strap', 8, IRON, grain=False)
    for j in range(4): a = j*T/4+.4; k.round([(math.cos(a)*.066, math.sin(a)*.066, .02), (math.cos(a)*.066, math.sin(a)*.066, .205)], .005, 'strap', 5, IRON)
    k.turned((0, 0, .028), Z, [(0, .048), (.17, .048)], 'cloth', 8, (1.6, 1.15, .5), (False, False), grain=False); k.round([(.02, 0, .262), (.03, 0, .29), (0, 0, .315), (-.03, 0, .29), (-.02, 0, .262)], .004, 'strap', 5, IRON)
@kind('book tome volume certificate_ ledger journal diary certificate_')
def book(k, i): dress.lying(k, i)
@kind('scroll chart map note letter paper deed contract recipe certificate treasure rolled')
def scroll(k, i): dress.scroll(k, i)
@kind('quill pen feather feathers')
def quill(k, i): k.round([(-.12, 0, .006), (.10, 0, .010)], [.0025, .001], 'bone', 4, 1.); [k.sheet((-.04, 0, .008), (.10, s*.006, .011), (.08, s*.022, .012), (-.03, s*.018, .009), 'cloth', (.9, .88, .82)) for s in (-1, 1)]
@kind('purse pouch satchel bag_')
def purse(k, i): dress.pouch(k, i)
@kind('coin coins septim drake lockpick ring necklace amulet key token circlet')
def coin(k, i): [k.turned((.018*(j % 3-1)+.004*chance(j), .017*(j//3-.5), .0018*(j % 2)), Z, [(0, .010), (.0018, .010)], 'strap', 9, GOLD, grain=False) for j in range(6)]
@kind('gem ruby emerald sapphire garnet amethyst diamond amber soul crystal obsidian pearl tear')
def gem(k, i): c = ((1.2, .16, .16), (.2, .95, .35), (.2, .35, 1.3), (.75, .3, 1.1), (1.4, .75, .2), (1.1, 1.2, 1.3))[i % 6]; k.turned((0, 0, 0), Z, [(0, .010, .7), (.012, .022, 1.1), (.020, .014, 1.3)], 'shell', 6, c, grain=False)
@kind('ingot bar scrap')
def ingot(k, i):
    c = ((.7, .7, .74), STEEL, GOLD, (.75, .42, .26), (.30, .34, .32))[i % 5]; A = [(-.11, -.035), (.11, -.035), (.11, .035), (-.11, .035)]; B = [(x*.88, y*.72) for x, y in A]; t = [(*q, .045) for q in B]; b = [(*q, 0) for q in A]; k.sheet(*t, 'strap', c)
    for j in range(4): q = (j+1) % 4; k.sheet(b[j], b[q], t[q], t[j], 'strap', np.array(c)*.85)
@kind('ore coal charcoal stone_ rock bog iron_ clay_ salts_ resin_')
def ore(k, i): [k.turned((.05*math.cos(j*2.3)*(j > 0), .05*math.sin(j*2.3)*(j > 0), -.004), (.2*chance(j)-.1, .2*chance(j, 2)-.1, 1), [(0, .035), (.022, .046), (.042, .032), (.052, .004)], 'dust', 6, np.array((.5, .42, .36))*(.6+.5*chance(j, i)), (False, False), grain=False) for j in range(4)]
@kind('hide pelt leather fur skin scales chitin strips')
def hide(k, i):
    c = ((.62, .44, .28), (.44, .32, .22), (.70, .62, .48))[i % 3]; A = np.linspace(0, T, 21); G = np.array([[((.34+.09*math.cos(4*a+.5)+.03*math.sin(7*a))*r*math.cos(a), (.26+.07*math.cos(4*a+.5))*r*math.sin(a), .004+.018*(1-r)*abs(math.sin(3*a+r*4))) for a in A] for r in (1., .7, .35, .01)]); S = k.S
    k.m.grid(S.mat, G, np.stack((.3+G[..., 0]/S.metres, S.v('cloth', np.abs((G[..., 1]/S.tall('cloth')) % 2-1))), -1), np.array([[np.array(c)*(.75+.35*(1-r)) for a in A] for r in (1., .7, .35, .01)]), True)
@kind('bone tusk horn tooth teeth claw claws skull antler leg shell tail toe finger')
def bone(k, i): k.round([(-.10, 0, .018), (-.04, .006, .014), (.05, .004, .014), (.10, 0, .018)], [.015, .009, .009, .014], 'bone', 8, 1.); [ball(k, (x, y, .017), .014, 1., 'bone', 8) for x in (-.105, .103) for y in (-.010, .011)]
@kind('meat riblet jerky flesh steak ham fowl chicken cooked raw haunch')
def meat(k, i): c = ((.75, .26, .20), (.58, .32, .18))[i % 2]; k.turned((-.06, 0, .038), (1, 0, 0), [(0, .012), (.015, .034), (.06, .044), (.11, .034), (.14, .014)], 'clay', 10, c, (True, True), .8, False); k.round([(.07, 0, .038), (.13, 0, .034)], .009, 'bone', 7, 1.2); ball(k, (.135, .006, .034), .013, 1.2, 'bone', 7)
@kind('knife dagger cleaver chisel shears scissors awl fork spoon razor needle nail')
def knife(k, i): blade(k, (0, 0, .008), (.20, 0, .006), .032, .026, .006); k.round([(-.11, 0, .011), (0, 0, .010)], [.012, .010], 'beam1', 7, .8); k.board(-.006, .006, -.024, .024, .004, .017, 'strap', IRON, .001)
@kind('sword scimitar katana sabre blade shortsword longsword greatsword')
def sword(k, i): blade(k, (0, 0, .012), (.72, 0, .010), .05, .035, .010); k.round([(-.15, 0, .014), (0, 0, .013)], [.014, .013], 'rope', 7, .5); k.board(-.012, .012, -.085, .085, .003, .023, 'strap', IRON, .003); ball(k, (-.165, 0, .016), .020, IRON, 'strap', 8)
@kind('axe hatchet waraxe pickaxe pick adze battleaxe woodcutter mattock')
def axe(k, i): k.round([(-.40, 0, .018), (.0, .006, .017), (.32, 0, .018)], [.016, .014, .015], 'beam0', 7); k.face([(.20, -.02), (.30, -.02), (.34, .10), (.33, .16), (.17, .16), (.20, .08)], 0, 0, 'strap', 1.) if False else [k.sheet(*q, 'strap', STEEL) for q in ([(.21, -.03, .028), (.29, -.03, .028), (.33, .15, .018), (.17, .15, .018)], [(.17, .15, .016), (.33, .15, .016), (.29, -.03, .006), (.21, -.03, .006)], [(.29, -.03, .006), (.33, .15, .016), (.33, .15, .018), (.29, -.03, .028)], [(.21, -.03, .028), (.17, .15, .018), (.17, .15, .016), (.21, -.03, .006)], [(.21, -.03, .006), (.29, -.03, .006), (.29, -.03, .028), (.21, -.03, .028)])]
@kind('spear pike staff halberd trident javelin harpoon oar shovel broom_ rake hoe pole pitchfork')
def spear(k, i): k.round([(-.9, 0, .016), (0, .004, .015), (.75, 0, .016)], [.013, .015, .012], 'beam0', 7); blade(k, (.74, 0, .016), (1.02, 0, .014), .055, .05, .012); k.tie((.70, 0, .016), (1, 0, 0), .03, .03, 4, .004)
@kind('broom besom brush')
def broom(k, i): k.round([(-.55, 0, .03), (.35, 0, .03)], .014, 'beam0', 7); [k.round([(.32, .008*math.cos(j*2.4), .03+.008*math.sin(j*2.4)), (.68, .07*math.cos(j*2.4)*math.sqrt(chance(j)), .035+.028*math.sin(j*2.4))], .005, 'reed', 4, .9, (False, True)) for j in range(16)]; k.tie((.37, 0, .03), (1, 0, 0), .05, .05, 4, .004)
@kind('bow longbow crossbow')
def bow(k, i): X = np.linspace(-1, 1, 11); k.round([(.62*x, .20*(1-x*x)-.05*(abs(x) > .9), .014) for x in X], [.007+.009*(1-x*x) for x in X], 'beam1', 7); k.round([(-.62, -.05, .014), (.62, -.05, .014)], .0018, 'cloth', 3, .9); k.tie((0, .2, .014), (1, 0, 0), .034, .034, 9, .003)
@kind('arrow arrows bolt bolts quiver dart')
def arrows(k, i):
    for j in range(6): y, z = .018*(j % 3-1), .008+.014*(j//3); k.round([(-.36, y, z), (.34, y*1.1, z)], .0038, 'reed', 5); blade(k, (.34, y*1.1, z), (.39, y*1.1, z), .016, .012, .005, IRON); [k.sheet((-.35, y, z), (-.25, y, z), (-.26, y+s*.010, z+.010), (-.35, y+s*.012, z+.012), 'cloth', (.85, .8, .7)) for s in (-1, 1)]
    k.tie((.05, 0, .015), (1, 0, 0), .06, .034, 3, .004)
@kind('shield buckler targe')
def shield(k, i): c = k.dye[i % 5]; k.turned((0, 0, 0), Z, [(0, .30, .6), (.012, .31), (.03, .29), (.055, .16), (.062, .09)], 'paint', 20, c, (False, True)); k.turned((0, 0, .055), Z, [(0, .09), (.03, .07), (.045, .03), (.05, .003)], 'strap', 12, BRASS, grain=False); k.round([(.305*math.cos(a), .305*math.sin(a), .012) for a in np.linspace(0, T, 21)], .010, 'strap', 5, IRON, (False, False))
@kind('cuirass armor armour mail breastplate chestplate')
def cuirass(k, i):
    c = ((.62, .60, .58), LEATHER, (.52, .40, .30))[i % 3]; row = 'strap' if i % 3 == 0 else 'cloth'; k.turned((0, 0, 0), Z, [(0, .20), (.05, .175), (.20, .165), (.36, .205), (.46, .19), (.52, .10), (.54, .085, .6)], row, 16, c, (False, False), .62, False)
    for s in (-1, 1): k.turned((s*.19, 0, .44), (s, 0, .5), [(-.02, .10), (.03, .095), (.07, .06), (.085, .01)], row, 10, np.array(c)*.9, (False, False), .8, False); k.round([(s*.09, -.10, .50), (s*.10, -.12, .30)], .012, 'bark', 5, .5)
    k.turned((0, 0, .06), Z, [(0, .182), (.035, .178)], 'bark', 16, .5, (False, False), .64, False)
@kind('helm helmet hat hood cap_ coif mask crown')
def helmet(k, i): c = ((.62, .60, .58), LEATHER)[i % 2]; k.turned((0, 0, 0), Z, [(0, .125), (.03, .122), (.12, .118), (.19, .085), (.225, .035), (.235, .004)], 'strap' if i % 2 == 0 else 'cloth', 14, c, (False, False), .86, False); k.turned((0, 0, 0), Z, [(0, .129), (.03, .130)], 'strap', 14, BRASS, (False, False), .86, False); k.board(-.012, .012, -.122, -.106, -.0, .10, 'strap', IRON, .002)
@kind('boot boots shoe shoes sandal sandals sabatons')
def boots(k, i):
    for s in (-1, 1): k.turned((s*.075, .05, 0), Z, [(0, .048), (.08, .046), (.20, .052), (.27, .060), (.272, .052, .4)], 'cloth', 10, LEATHER, (False, False), 1., False); k.turned((s*.075, .06, .036), (0, -1, -.05), [(0, .046), (.10, .046), (.17, .036), (.20, .010)], 'cloth', 10, LEATHER, (False, True), .9, False)
@kind('glove gloves gauntlet gauntlets bracers')
def gloves(k, i): [(k.turned((s*.07, .08, .03), (0, -1, 0), [(0, .046), (.09, .034), (.12, .042), (.18, .036), (.21, .012)], 'cloth', 9, LEATHER, (True, True), .6, False), k.round([(s*.07+s*.03, -.03, .028), (s*.07+s*.055, -.08, .024)], [.014, .010], 'cloth', 6, LEATHER)) for s in (-1, 1)]
@kind('clothes cloth robe robes linen napkin shirt trouser wrap blanket bandage dress garment tunic apron rag cloak roughspun')
def cloth(k, i): dress.cloth(k, i)
@kind('basket')
def basket(k, i): dress.basket(k, i)
@kind('bucket pail tub')
def bucket(k, i): k.turned((0, 0, 0), Z, [(0, .11), (.24, .14), (.24, .125, .7), (.05, .10, .4), (.05, .003, .4)], 'board0', 14, .9, (True, False)); [k.turned((0, 0, z), Z, [(0, r), (.022, r+.002)], 'strap', 14, IRON, (False, False), grain=False) for z, r in ((.03, .1165), (.18, .135))]; k.round([(-.14, 0, .22), (-.11, 0, .34), (0, 0, .39), (.11, 0, .34), (.14, 0, .22)], .005, 'strap', 5, IRON)
@kind('pot_ cauldron kettle')
def kettle(k, i): k.pot((0, 0, 0), [(.05, 0), (.10, .03), (.125, .09), (.105, .15), (.095, .165), (.11, .18)], IRON, 14, row='strap'); k.round([(-.10, 0, .17), (-.09, 0, .28), (0, 0, .32), (.09, 0, .28), (.10, 0, .17)], .005, 'strap', 5, IRON)
@kind('ladle spoon_')
def ladle(k, i): k.round([(-.02, 0, .03), (.12, 0, .018), (.28, 0, .022)], .006, 'beam0', 6); k.turned((-.05, 0, 0), Z, [(0, .015), (.012, .035), (.03, .042), (.028, .036, .7), (.008, .004, .6)], 'beam1', 10, .9, (True, False))
@kind('hammer mallet mace warhammer maul club')
def hammer(k, i): k.round([(-.24, 0, .022), (.06, 0, .022)], [.014, .012], 'beam0', 7); k.board(.04, .095, -.065, .065, 0, .046, 'strap', IRON, .006)
@kind('tong tongs pliers')
def tongs(k, i): [k.round([(-.26, s*.045, .010), (.05, s*.012, .010), (.10, -s*.022, .010), (.17, -s*.004, .010)], .0065, 'strap', 5, IRON) for s in (-1, 1)]; k.pin((.06, 0, .018), (0, 0, 1), .010)
@kind('saw')
def saw(k, i): k.sheet((-.02, -.05, .008), (.40, -.02, .008), (.40, .03, .008), (-.02, .05, .008), 'strap', STEEL); k.sheet((-.02, .05, .004), (.40, .03, .004), (.40, -.02, .004), (-.02, -.05, .004), 'strap', STEEL); k.round([(-.02, -.045, .01), (-.12, -.05, .012), (-.14, 0, .012), (-.12, .05, .012), (-.02, .045, .01)], .013, 'beam1', 6)
@kind('rope cord twine coil string')
def rope(k, i): [k.rope([((.14-.012*(j % 2))*math.cos(a), (.14-.012*(j % 2))*math.sin(a), .013+.022*(j+a/T)) for a in np.linspace(0, T, 13)], .013, 1., 5, False) for j in range(4)]; k.rope([(.13, 0, .10), (.17, .06, .06), (.21, .12, .012)], .013, 1., 5)
@kind('net')
def net(k, i): [k.rope([(.30*math.cos(a+j)*(.4+.6*chance(j, 2)), .24*math.sin(a+j)*(.4+.6*chance(j, 3)), .012+.09*chance(j)*(1-abs(math.cos(a)))) for a in np.linspace(0, T, 9)], .006, .8, 4, False) for j in range(9)]
@kind('lute drum flute instrument')
def lute(k, i): k.turned((0, 0, 0), Z, [(0, .10), (.03, .16), (.075, .17), (.08, .155)], 'board1', 14, 1.1, (True, True)); k.bar((.14, 0, .07), (.55, 0, .06), .035, .02, 'beam1', .7); [k.round([(-.08, y, .085), (.5, y*.6, .076)], .0012, 'bone', 3) for y in (-.012, 0, .012)]
@kind('doll cushion_ statue figure figurine idol')
def doll(k, i): k.turned((0, 0, 0), Z, [(0, .05), (.02, .06), (.10, .035), (.13, .045), (.17, .018)], 'cloth', 9, k.dye[i % 5], grain=False); ball(k, (0, 0, .20), .035, 1., 'cloth', 9); [k.round([(0, 0, .15), (s*.07, 0, .10)], .012, 'cloth', 5, k.dye[i % 5]) for s in (-1, 1)]
@kind('box_ casket')
def box(k, i): dress.box(k, i)
@kind('torch')
def torch(k, i): k.round([(-.25, 0, .02), (.20, 0, .025)], [.014, .022], 'beam0', 7); k.turned((.18, 0, .026), (1, 0, 0), [(0, .028), (.05, .036), (.12, .034), (.16, .012)], 'cloth', 9, .35, grain=False)
@kind('crab mudcrab insect bee beetle butterfly wing centipede snail_ frog toad')
def crab(k, i):
    c = (.62, .34, .22); k.turned((0, 0, .01), Z, [(0, .05, .7), (.02, .075), (.045, .05), (.055, .004)], 'shell', 10, c, (True, False), .75, False)
    for s in (-1, 1):
        for j in range(3): k.round([(s*.05, .03*(j-1), .025), (s*.10, .045*(j-1), .045), (s*.125, .055*(j-1), .002)], [.008, .006, .003], 'shell', 5, c)
        k.round([(s*.05, -.05, .028), (s*.07, -.10, .03), (s*.03, -.13, .028)], [.009, .015, .003], 'shell', 6, c)


# ---- furniture and stores ----
@kind('chair armchair throne')
def chair(k, i):
    for x in (-.21, .21): k.bar((x, -.21, 0), (x, -.21, .44), .045); k.bar((x, .20, 0), (x, .25, 1.0), .045); k.bar((x, -.20, .22), (x, .20, .22), .03)
    k.board(-.24, .24, -.24, .23, .43, .465, 'board0'); [k.board(-.20, .20, .215+.02*j, .235+.02*j, .60+.16*j, .70+.16*j, 'board1') for j in range(3)]; k.bar((-.21, -.21, .3), (.21, -.21, .3), .03)
@kind('stool')
def stool(k, i): dress.stool(k, i)
@kind('bench settle pew')
def bench(k, i, W=1.5): k.board(-W/2, W/2, -.17, .17, .41, .455, 'board0'); [k.board(s*W*.38-.03, s*W*.38+.03, -.15, .15, 0, .41, 'board1') for s in (-1, 1)]; k.bar((-W*.38, 0, .2), (W*.38, 0, .2), .05)
@kind('back')
def backbench(k, i): bench(k, i); [k.bar((s*.70, .16, .0), (s*.70, .22, 1.), .05) for s in (-1, 1)]; [k.board(-.74, .74, .17+.02*j, .195+.02*j, .62+.17*j, .75+.17*j, 'board1') for j in range(2)]
@kind('table desk counter workbench')
def table(k, i): dress.table(k, i)
@kind('round')
def roundtable(k, i): k.turned((0, 0, .70), Z, [(0, .56), (.02, .60), (.045, .60), (.055, .58)], 'board0', 20); k.round([(0, 0, .1), (0, 0, .70)], [.09, .06], 'beam0', 9); [k.bar((0, 0, .12), (.42*math.cos(a), .42*math.sin(a), .03), .06, .06) for a in (0, T/4, T/2, T*3/4)]
@kind('bed bunk cot')
def bed(k, i):
    dress.bed(k, i); k.slab(-.42, .42, -1.88, -.08, .36, .50, 'cloth', 'cloth', (.80, .74, .62)); k.pad(0, -.26, .50, .62, .34, .13, (.86, .82, .74)); k.slab(-.44, .44, -1.86, -.55, .49, .535, 'cloth', 'cloth', k.dye[i % 5]); k.slab(-.445, .445, -.75, -.55, .535, .55, 'cloth', 'cloth', (.86, .80, .68))
@kind('bedroll pallet mattress hammock')
def bedroll(k, i):
    [k.round([(x, -1.92, .06), (x, .02, .06)], .05, 'beam1', 7) for x in (-.40, .40)]; [k.round([(-.44, y, .10), (.44, y, .10)], .035, 'beam0', 6) for y in (-1.80, -1.2, -.6, -.06)]; k.slab(-.39, .39, -1.88, 0, .12, .15, 'mat', 'braid')
    k.pad(0, -.94, .145, .78, 1.86, .075, (.80, .73, .58)); k.pad(0, -1.18, .185, .82, 1.36, .055, np.array(k.dye[i % 5])*.8); k.pad(0, -.24, .215, .50, .28, .085, (.86, .80, .68))
@kind('shelf shelves rack bookcase stand_')
def shelf(k, i, W=1.1, D=.34, H=1.75):
    for x in (-W/2+.025, W/2-.025): k.board(x-.022, x+.022, -D/2, D/2, 0, H, 'board1')
    n = max(2, round(H/.42)); [k.board(-W/2+.04, W/2-.04, -D/2+.01, D/2-.01, z, z+.028, 'board0') for z in np.linspace(.10, H-.05, n)]; k.panel(-W/2+.05, W/2-.05, .05, H-.05, D/2-.012, .010, frame=False)
@kind('cupboard wardrobe cabinet sideboard dresser drawers closet')
def cupboard(k, i, W=1.05, D=.46, H=1.5):
    k.board(-W/2, W/2, -D/2+.02, D/2, .08, H-.04, 'board0'); k.board(-W/2-.03, W/2+.03, -D/2-.01, D/2+.01, H-.045, H, 'board1'); [k.bar((x, y, 0), (x, y, .1), .06) for x in (-W/2+.04, W/2-.04) for y in (-D/2+.05, D/2-.04)]
    for s in (-1, 1):
        x0, x1 = sorted((s*.012, s*(W/2-.05))); k.board(x0, x1, -D/2, -D/2+.02, .14, H-.10, 'paint'); k.board(x0+.05, x1-.05, -D/2-.012, -D/2, .22, H-.18, 'board1', .85); k.turned((s*.05, -D/2, H*.52), (0, -1, 0), [(0, .012), (.02, .016), (.03, .010)], 'strap', 7, BRASS, grain=False)
@kind('chest strongbox coffer trunk container')
def chest(k, i, W=.95, D=.52, H=.55):
    k.board(-W/2, W/2, -D/2, D/2, .03, H*.62, 'board0'); A = np.linspace(0, math.pi, 8); S = k.S; G = np.array([[(x, -math.cos(a)*D/2*1.01, H*.62+math.sin(a)*H*.38) for x in (-W/2, W/2)] for a in A]); k.m.grid(S.mat, G, np.stack((G[..., 0]/S.metres, S.v('board1', np.abs((np.repeat(A[:, None], 2, 1)*D/2/S.tall('board1')) % 2-1))), -1), k.tone(1.), True, flip=True)
    for s in (-1, 1): E = np.array([(s*W/2, *q[0][1:]) for q in G]); k.cap(E, np.array((s, 0, 0.)), 'board1', .85)
    for x in (-W*.34, W*.34): k.round([(x, -D/2-.003, .03), (x, -D/2-.003, H*.62)]+[(x, -math.cos(a)*(D/2+.006), H*.62+math.sin(a)*(H*.38+.006)) for a in A]+[(x, D/2+.003, .03)], .020, 'strap', 4, IRON, (False, False), .35)
    k.board(-.05, .05, -D/2-.022, -D/2, H*.50, H*.70, 'strap', BRASS, .003); k.board(-W/2-.01, W/2+.01, -D/2-.01, D/2+.01, 0, .05, 'board1', .8)
@kind('barrel cask keg barrels casks')
def barrel(k, i):
    k.turned((0, 0, 0), Z, [(0, .235), (.10, .27), (.40, .30), (.70, .27), (.82, .235), (.82, .215, .6), (.80, .21, .6)], 'board0', 18, 1., (True, True)); [k.turned((0, 0, z), Z, [(0, r), (.035, r2)], 'strap', 18, IRON, (False, False), grain=False) for z, r, r2 in ((.05, .259, .268), (.24, .289, .294), (.54, .294, .289), (.73, .268, .259))]
@kind('crate crates')
def crate(k, i, W=.72, D=.52, H=.48):
    k.board(-W/2+.02, W/2-.02, -D/2+.02, D/2-.02, .02, H-.03, 'board1', .7)
    for z in (0, H*.35, H*.70): [k.board(-W/2, W/2, *sorted((s*D/2, s*(D/2-.022))), z+.01, z+H*.31, 'board0') for s in (-1, 1)]; [k.board(*sorted((s*W/2, s*(W/2-.022))), -D/2+.022, D/2-.022, z+.01, z+H*.31, 'board0') for s in (-1, 1)]
    for x in (-W/2+.035, W/2-.035): [k.board(x-.03, x+.03, *sorted((s*(D/2+.016), s*D/2)), 0, H, 'board1') for s in (-1, 1)]
    [k.board(-W/2-.005, W/2+.005, y-.055, y+.055, H-.03, H-.005, 'board0') for y in np.linspace(-D/2+.06, D/2-.06, 4)]
@kind('sack sacks bag grain flour')
def sack(k, i): c = ((.78, .68, .50), (.66, .56, .42))[i % 2]; k.turned((0, 0, 0), (.04, .02, 1), [(0, .19, .8), (.04, .245), (.20, .26), (.38, .215), (.48, .11), (.52, .05, .8), (.56, .055), (.61, .085, .9)], 'cloth', 14, c, (True, True), .84, False); k.tie((.02, .01, .515), (0, 0, 1), .11, .10, 3, .007)
@kind('jar_ urn vat amphora')
def storejar(k, i): c = ((.80, .46, .30), (.62, .42, .30), (.72, .66, .56))[i % 3]; k.pot((0, 0, 0), [(.12, 0), (.20, .12), (.26, .34), (.24, .54), (.14, .70), (.12, .75), (.15, .79)], c, 18, band=(.38, .46, .55)); k.round([(.118*math.cos(a), .118*math.sin(a), .735) for a in np.linspace(0, T, 15)], .009, 'rope', 5, 1., (False, False))
@kind('bigbasket creel')
def bigbasket(k, i): k.turned((0, 0, 0), Z, [(0, .17), (.05, .20), (.30, .25), (.42, .24), (.42, .22, .6), (.12, .19, .35), (.12, .003, .3)], 'mat', 16, 1., (True, False), grain=False); k.round([(.24*math.cos(a), .24*math.sin(a), .425) for a in np.linspace(0, T, 17)], .015, 'braid', 6, 1., (False, False)); k.turned((0, 0, .40), Z, [(0, .22), (.03, .235), (.06, .14), (.085, .03), (.10, .02)], 'mat', 16, .95, (False, True), grain=False)
@kind('firewood wood logs')
def firewood(k, i):
    n = 0
    for r in range(4):
        for j in range(6-r): k.round([(-.27+.03*chance(n), (j-(5-r)/2)*.105, .05+.09*r), (.27-.03*chance(n, 2), (j-(5-r)/2)*.105+.01, .05+.09*r)], .046+.008*chance(n, 3), 'bark' if n % 3 else 'beam0', 7, 1., cap='end'); n += 1
@kind('charred')
def charred(k, i):
    for j in range(7): a = j*2.4+i; r = .10+.05*chance(j, i); k.round([(-math.cos(a)*r*2.6, -math.sin(a)*r*2.6, .035), (math.cos(a)*r, math.sin(a)*r, .07+.10*chance(j, 3))], [.036, .024], 'bark', 7, np.array((.30, .24, .21))*(.5+.6*chance(j, 5)), cap='end', capcol=.35)
    for j in range(16): a = j*2.4; r = .26*math.sqrt(chance(j, 7)); ball(k, (r*math.cos(a), r*math.sin(a), .03), .03, .16, 'dust', 6)
@kind('rug mat_ carpet runner')
def rug(k, i, W=1.8, D=1.15):
    c = np.array(k.dye[i % 5]); k.slab(-W/2, W/2, -D/2, D/2, 0, .012, 'mat' if i % 2 else 'cloth', 'braid', 1. if i % 2 else c, 'b'); q = k.dye[(i+2) % 5]
    if not i % 2: [k.sheet((-W/2+a, -D/2+a, .0135), (W/2-a, -D/2+a, .0135), (W/2-a, -D/2+a+.06, .0135), (-W/2+a, -D/2+a+.06, .0135), 'cloth', q) for a in (.07,)]; k.sheet((-W/2+.07, D/2-.13, .0135), (W/2-.07, D/2-.13, .0135), (W/2-.07, D/2-.07, .0135), (-W/2+.07, D/2-.07, .0135), 'cloth', q); [k.sheet((x, -.09, .0135), (x+.13, 0, .0135), (x, .09, .0135), (x-.13, 0, .0135), 'cloth', q) for x in np.linspace(-W/2+.32, W/2-.32, 5)]
@kind('hanging tapestry banner painting panel mirror woven')
def hanging(k, i): dress.hanging(k, i)
@kind('pegs hooks rail rails')
def pegs(k, i, W=.9): k.board(-W/2, W/2, .09, .12, -.05, .05, 'board1'); [k.round([(x, .09, 0), (x, .02, .03)], .010, 'beam1', 6) for x in np.linspace(-W/2+.1, W/2-.1, 5)]; [dress.cloak(_at(k, x), i+j) if False else None for j, x in enumerate((-.2,))]
@kind('brazier')
def brazier(k, i): [k.round([(.30*math.cos(a), .30*math.sin(a), 0), (.16*math.cos(a), .16*math.sin(a), .35), (.34*math.cos(a), .34*math.sin(a), .78)], .016, 'strap', 6, IRON) for a in (.3, .3+T/3, .3+T*2/3)]; k.turned((0, 0, .58), Z, [(0, .08), (.04, .22), (.16, .36), (.18, .37), (.17, .34, .5), (.09, .24, .4), (.09, .003, .4)], 'strap', 16, IRON, (True, False), grain=False); [ball(k, (.20*math.sqrt(chance(j))*math.cos(j*2.4), .20*math.sqrt(chance(j))*math.sin(j*2.4), .70), .05, .22, 'dust', 6) for j in range(12)]
@kind('cookpot')
def cookpot(k, i): k.pot((0, 0, .25), [(.10, 0), (.22, .06), (.28, .18), (.25, .32), (.23, .35), (.27, .38)], IRON, 18, row='strap'); [k.round([(.23*math.cos(a), .23*math.sin(a), .30), (.31*math.cos(a), .31*math.sin(a), 0)], .018, 'strap', 6, IRON) for a in (.5, .5+T/3, .5+T*2/3)]
@kind('anvil')
def anvil(k, i): k.turned((0, 0, 0), Z, [(0, .24), (.42, .22), (.46, .21)], 'bark', 14, .9, (True, True), grain=True); k.board(-.14, .14, -.10, .10, .46, .52, 'strap', IRON, .01); k.board(-.08, .08, -.055, .055, .52, .62, 'strap', IRON, .01); k.board(-.20, .20, -.07, .07, .62, .74, 'strap', np.array(IRON)*1.3, .006); k.turned((.20, 0, .69), (1, 0, .08), [(0, .055), (.12, .040), (.24, .008)], 'strap', 9, IRON, grain=False)
@kind('forge smelter')
def forge(k, i): k.board(-.8, .8, -.5, .5, 0, .75, 'clay', (.52, .46, .42), .02); k.board(-.8, .8, .2, .5, .75, 1.5, 'clay', (.50, .44, .40), .02); k.turned((-.1, -.12, .76), Z, [(0, .34), (.05, .36), (.05, .30, .4), (.01, .003, .3)], 'clay', 14, (.4, .36, .34), grain=False); [ball(k, (-.1+.22*math.sqrt(chance(j))*math.cos(j*2.4), -.12+.22*math.sqrt(chance(j))*math.sin(j*2.4), .80), .045, .2, 'dust', 6) for j in range(16)]
@kind('loom')
def loom(k, i): [k.bar((x, y, 0), (x, y*.6, 1.7), .07) for x in (-.6, .6) for y in (-.35, .3)]; [k.round([(-.64, y, z), (.64, y, z)], .04, 'beam1', 9) for y, z in ((-.22, 1.62), (-.30, .75), (.24, .9))]; [k.round([(x, -.22, 1.60), (x, -.30, .78)], .0022, 'cloth', 3, .95, (False, False)) for x in np.linspace(-.5, .5, 34)]; k.sheet((-.5, -.335, .72), (.5, -.335, .72), (.5, -.30, 1.05), (-.5, -.30, 1.05), 'cloth', k.dye[i % 5]); k.board(-.55, .55, -.60, -.45, .42, .46, 'board0'); [k.bar((x, -.52, 0), (x, -.52, .42), .05) for x in (-.45, .45)]
@kind('tanning frame')
def tanning(k, i): [k.bar((x, 0, 0), (x*.94, .08, 1.7), .06) for x in (-.6, .6)]; [k.bar((-.68, .01+.06*(z > 1), z), (.68, .01+.06*(z > 1), z), .05) for z in (.18, 1.58)]; q = [(-.40, .02, .42), (.42, .02, .38), (.36, .07, 1.36), (-.38, .07, 1.40)]; k.sheet(*q, 'cloth', (.74, .58, .40)); k.sheet(*q[::-1], 'cloth', (.60, .44, .30)); [k.rope([p, r], .004, 1., 4, False) for p, r in zip(q, ((-.6, .02, .2), (.6, .02, .2), (.58, .07, 1.56), (-.58, .07, 1.56)))]
@kind('grindstone wheel')
def grindstone(k, i): k.turned((-.05, 0, .62), (1, 0, 0), [(0, .32), (.10, .32)], 'bone', 22, (.62, .60, .56), grain=False); k.round([(-.28, 0, .62), (.36, 0, .62)], .022, 'strap', 7, IRON); [k.bar((x, y, 0), (x, 0, .64), .06) for x in (-.18, .20) for y in (-.32, .32)]; k.bar((-.18, -.30, .08), (.20, -.30, .08), .05); k.round([(.36, 0, .62), (.36, 0, .45), (.46, 0, .45)], .014, 'strap', 6, IRON)
@kind('block stump chopping')
def block(k, i): k.turned((0, 0, 0), Z, [(0, .27), (.10, .25), (.50, .24)], 'bark', 14, 1., (True, True), grain=True)
@kind('cart handcart wheelbarrow')
def cart(k, i): k.board(-.5, .5, -.8, .7, .55, .60, 'board0'); [k.board(*sorted((s*.5, s*.53)), -.8, .7, .60, .85, 'board1') for s in (-1, 1)]; [k.bar((s*.45, -1.5, .62), (s*.45, .7, .52), .06) for s in (-1, 1)]; [(k.round([(s*.62, .1+.42*math.cos(a), .43+.42*math.sin(a)) for a in np.linspace(0, T, 19)], .032, 'beam1', 5, 1., (False, False)), [k.bar((s*.62, .1, .43), (s*.62, .1+.42*math.cos(a), .43+.42*math.sin(a)), .035) for a in np.linspace(0, T, 9)[:-1]]) for s in (-1, 1)]; k.round([(-.68, .1, .43), (.68, .1, .43)], .035, 'beam0', 7); [k.bar((s*.42, -.7, 0), (s*.42, -.7, .55), .05) for s in (-1, 1)]
@kind('candlestick candelabra')
def candlestand(k, i): k.turned((0, 0, 0), Z, [(0, .13), (.02, .12), (.04, .03)], 'strap', 10, IRON, grain=False); k.round([(0, 0, .03), (0, 0, 1.25)], .013, 'strap', 7, IRON); k.turned((0, 0, 1.25), Z, [(0, .02), (.02, .07), (.03, .07)], 'strap', 10, IRON, grain=False); k.turned((0, 0, 1.28), Z, [(0, .022), (.13, .020), (.135, .012)], 'cloth', 9, (.95, .9, .75), grain=False)
@kind('dummy straw target')
def dummy(k, i): [k.bar(a, b, .09, .07) for a, b in (((-.38, 0, .035), (.38, 0, .035)), ((0, -.38, .035), (0, .38, .035)))]; [k.bar((x, 0, .05), (x*.1, 0, .42), .045) for x in (-.3, .3)]; k.bar((0, 0, 0), (0, 0, 1.2), .08); k.bar((-.5, 0, 1.3), (.5, 0, 1.3), .06); k.turned((0, 0, .70), Z, [(0, .10, .7), (.06, .20), (.22, .175), (.24, .17, .7), (.26, .18), (.50, .23), (.52, .22, .7), (.54, .23), (.70, .17), (.78, .06)], 'mat', 14, (1.25, 1.05, .66), grain=False); [k.round([(.19*math.cos(j*2.4), .19*math.sin(j*2.4), .74), (.25*math.cos(j*2.4+.2), .25*math.sin(j*2.4+.2), .56)], .010, 'reed', 4, (1.2, 1., .6), (False, False)) for j in range(18)]; k.turned((.015, 0, 1.47), (.05, .04, 1), [(-.04, .10, .8), (0, .045, .7), (.05, .10), (.13, .125), (.20, .10), (.235, .05, .9), (.25, .03, .7), (.29, .055, .9)], 'cloth', 12, (.66, .54, .36), (False, True), .9, False); k.tie((.015, 0, 1.47), (0, 0, 1), .10, .10, 4, .008); k.tie((.02, 0, 1.715), (0, 0, 1), .07, .07, 3, .006); [k.tie((0, 0, z), (0, 0, 1), .38, .38, 3, .008) for z in (.92, 1.2)]


@kind('shieldstand')
def shieldstand(k, i):
    c = k.dye[i % 5]; [k.bar((x, .22, 0), (x*.5, .02, 1.25), .05) for x in (-.36, .36)]; k.bar((0, -.30, 0), (0, .0, 1.2), .05); k.bar((-.36, .0, .42), (.36, .0, .42), .06)
    n = np.array((0, -1, .22)); k.turned((0, -.09, .80), n, [(0, .36, .7), (.015, .37), (.04, .33), (.07, .18), (.078, .10)], 'paint', 20, c, (True, True)); k.turned((0, -.16, .815), n, [(0, .10), (.035, .075), (.05, .003)], 'strap', 12, BRASS, grain=False)
@kind('armourstand')
def armourstand(k, i):
    k.bar((-.3, 0, .03), (.3, 0, .03), .07); k.bar((0, -.25, .03), (0, .25, .03), .07); k.bar((0, 0, 0), (0, 0, 1.55), .06); k.bar((-.26, 0, 1.36), (.26, 0, 1.36), .05); c = ((.62, .60, .58), LEATHER)[i % 2]; row = ('strap', 'cloth')[i % 2]
    k.turned((0, 0, .82), Z, [(0, .22), (.06, .185), (.22, .172), (.40, .215), (.52, .19), (.58, .10)], row, 16, c, (False, False), .64, False); [k.turned((s*.20, 0, 1.30), (s, 0, .4), [(-.02, .10), (.04, .095), (.085, .02)], row, 10, c, (False, False), .8, False) for s in (-1, 1)]; k.turned((0, 0, 1.46), Z, [(0, .115), (.12, .112), (.19, .08), (.23, .004)], 'strap', 14, IRON, (False, False), .9, False)
@kind('weaponrack')
def weaponrack(k, i):
    for x in (-.55, .55): k.bar((x, 0, 0), (x, .12, 1.5), .06); k.bar((x, -.28, 0), (x, .1, 0), .06)
    for z, y in ((.28, -.02), (1.25, .05)): k.board(-.62, .62, y-.05, y+.05, z, z+.05, 'board1')
    for j, x in enumerate(np.linspace(-.42, .42, 5)): k.round([(x, -.10, .03), (x, .04, 1.72 if j % 2 else 1.5)], .014, 'beam0', 6); blade(k, (x, .04, 1.70 if j % 2 else 1.48), (x, .06, 2.0 if j % 2 else 1.72), .06, .05, .012, up=(0, 1, 0))


# ---- plants ----------------------------------------------------------------------------------------------------------------------
LEAF = 'explorer\\leaves'
CELL = dict(fern=(0, 0), broad=(1, 0), palm=(2, 0), spray=(3, 0), grass=(0, 1), sword=(1, 1), bloom=(2, 1), reed=(3, 1))


def leaves(n=1024):
    """Our own sheet of leaves, drawn here: (colour 0..1 with its cut-out, height). Eight cells, each leaf growing up its cell."""
    from PIL import Image, ImageDraw, ImageFilter
    s = 2; q = n//4*s; im = Image.new('RGBA', (n*s, n*s//2), (70, 92, 40, 0)); D = ImageDraw.Draw(im); H = Image.new('L', im.size, 90); E = ImageDraw.Draw(H); R = np.random.default_rng(7)
    def strip(cell, path, w, c, rib=True):
        ox, oy = CELL[cell]; P = np.array(path, float); d = np.gradient(P, axis=0); m = np.stack([-d[:, 1], d[:, 0]], 1); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-6); w = np.asarray(w)[:, None]*np.ones((len(P), 1)); to = lambda X: [((ox+x)*q, (oy+1-y)*q) for x, y in X]
        c = np.clip(np.array(c)*(.8+.4*R.random()), 0, 255); D.polygon(to(np.r_[P+m*w, (P-m*w)[::-1]]), fill=(*c.astype(int), 255)); D.polygon(to(np.r_[P, (P-m*w)[::-1]]), fill=(*np.clip(c*.80, 0, 255).astype(int), 255)); E.polygon(to(np.r_[P+m*w, (P-m*w)[::-1]]), fill=int(110+90*R.random()))
        if rib: D.line(to(P), fill=(*np.clip(c*1.35+12, 0, 255).astype(int), 255), width=max(2, int(q*.006))); E.line(to(P), fill=240, width=max(2, int(q*.008)))
    t = np.linspace(0, 1, 9); taper = lambda w: w*np.sin(np.pi*np.clip(t*.93+.07, 0, 1))**.7
    G, Y, O = (74, 104, 40), (112, 128, 52), (52, 84, 44)
    for cell, pairs, long, wide, col in (('fern', 26, .44, .017, G), ('palm', 24, .47, .013, O)):
        for j in range(pairs):
            y = .06+.88*j/pairs; L = long*math.sin(math.pi*min(1, .16+.84*(1-j/pairs)**.8*.62))
            for sg in (-1, 1): strip(cell, np.stack([.5+sg*L*t, y+.13*t+(.02*t*t if cell == 'fern' else .06*t-.10*t*t)], 1), taper(wide), col, cell == 'palm')
        strip(cell, np.stack([.5+0*t, .01+.97*t], 1), .008*(1-t)+.002, (96, 88, 46), False)
    u = np.linspace(0, 1, 90); torn = 1-.16*(np.sin(u*61)**8)-.24*(np.sin(u*23+1)**24); strip('broad', np.stack([.5+0*u, .02+.96*u], 1), .34*np.sin(np.pi*np.clip(u, 0, 1)**.8)**.8*torn, (66, 92, 38)); 
    for j in range(9):
        for sg in (-1, 1): y = .12+.085*j; L = .30*math.sin(math.pi*(y**.8))**.8; strip('broad', np.stack([.5+sg*L*t, y+.10*t], 1), .004*(1-t)+.001, (98, 128, 58), False)
    for j in range(62): a = R.uniform(-1.25, 1.25)+math.pi/2; r = R.uniform(.08, .42); c = np.array((.5+r*math.cos(a)*1.05, .10+r*1.75*math.sin(a)*.98)); b = a+R.uniform(-.7, .7); L = R.uniform(.09, .15); strip('spray', c+np.stack([np.cos(b)*L*t, np.sin(b)*L*t], 1), taper(L*.26), (G, Y, O)[j % 3])
    for j in range(64): x = .5+(R.beta(2, 2)-.5)*.92; h = R.uniform(.30, .97)*(1-1.1*abs(x-.5)); b = (x-.5)*.5+R.uniform(-.14, .14); strip('grass', np.stack([x+b*t*t, .10*abs(x-.5)+h*t], 1), .008*(1-t)+.0012, ((96, 112, 48), (124, 126, 62), (78, 100, 42))[j % 3], False)
    strip('sword', np.stack([.5+0*t, .0+.99*t], 1), .085*(1-t**3)*(.55+.45*np.minimum(1, t*3)), (86, 112, 58))
    for j in range(34): a = j*2.4; r = .43*math.sqrt((j+.5)/34); c = np.array((.5+r*math.cos(a), .5+r*math.sin(a))); [strip('bloom', c+np.stack([np.cos(b)*.075*t, np.sin(b)*.075*t], 1), taper(.026), ((214, 74, 58), (232, 150, 70), (226, 196, 120))[(j//5) % 3], False) for b in np.linspace(0, T, 6)[:-1]+j]
    for j in range(9): x = .1+.8*j/8; b = R.uniform(-.06, .06); h = R.uniform(.7, .97); strip('reed', np.stack([x+b*t*t, h*t], 1), .012*(1-t)+.004, (128, 128, 66), False); strip('reed', np.stack([x+b+.0*t, h-.16+.16*t], 1), taper(.018), (116, 84, 50), False) if j % 2 else None
    im = im.resize((n, n//2), Image.LANCZOS); H = H.filter(ImageFilter.GaussianBlur(1.4*s)).resize((n, n//2), Image.LANCZOS)
    a = np.asarray(im, 'f4')/255; rgb, al = a[..., :3], a[..., 3]
    for _ in range(12):                                                       # colour grown out past each leaf's edge, so no light rim shows from afar
        m = al > .5; w = m.astype('f4'); s_ = sum(np.roll(rgb*w[..., None], d, x) for d in (-1, 1) for x in (0, 1)); c = sum(np.roll(w, d, x) for d in (-1, 1) for x in (0, 1)); g = ~m & (c > 0); rgb = np.where(g[..., None], s_/np.maximum(c, 1)[..., None], rgb); al = np.where(g, .5001, al)
    al = a[..., 3]; return np.dstack((rgb, al)), np.asarray(H, 'f4')/255


class Leaves:
    """Cards of leaf: each a strip bent along a curve, its normals turned up and out so that it takes light as foliage does."""
    def __init__(self): self.P, self.U, self.N, self.C, self.I = [], [], [], [], []

    def card(self, cell, path, w, side, col=1., mid=None, fold=.12):
        P = np.asarray(path, float); n = len(P); s = np.asarray(side, float); w = np.broadcast_to(w, n); ox, oy = CELL[cell]; t = np.linspace(.01, .99, n); at = sum(len(p) for p in self.P)
        if not fold:                                                             # a plain card, for what grows by the thousand
            q = np.tile([0., 0., 1.], (n, 1)); c = np.broadcast_to(np.asarray(col, float), 3)*(np.linspace(.62, 1.05, n)[:, None])
            for e in (-1, 1): self.P.append(P+s*(e*w[:, None]/2)); self.U.append(np.stack([np.full(n, (ox+.5+e*.49)/4), (oy+1-t)/2], 1)); self.N.append(q); self.C.append(c)
            self.I += [f for j in range(n-1) for f in ((at+j, at+n+j, at+n+j+1), (at+j, at+n+j+1, at+j+1))]; return
        dip = np.cross(s, np.gradient(P, axis=0)); dip /= np.maximum(np.linalg.norm(dip, axis=1, keepdims=True), 1e-6); dip *= np.sign(dip[:, 2:]+1e-9); fold = fold*w[:, None]
        for e in (-1, 0, 1): self.P.append(P+s*(e*w[:, None]/2)+dip*fold*(abs(e)-.5)); self.U.append(np.stack([np.full(n, (ox+.5+e*.49)/4), (oy+1-t)/2], 1))      # folded a little along its rib
        q = P-(P.mean(0) if mid is None else np.asarray(mid)); q = q/np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)*.7+[0, 0, .8]; q /= np.linalg.norm(q, axis=1, keepdims=True); q = np.tile([0., 0., 1.], (n, 1)) if cell in ('grass', 'reed') else q; k = s*.45; self.N += [q-k, q, q+k]
        c = np.broadcast_to(np.asarray(col, float), 3)*(np.linspace(.62, 1.05, n)[:, None]); self.C += [c*.94, c*.86, c]
        for m in (0, 1):
            for j in range(n-1): a, b = at+m*n+j, at+(m+1)*n+j; self.I += [(a, b, b+1), (a, b+1, a+1)]

    def arch(self, cell, at, a, L, rise, w, droop=1., col=1., n=6, twist=0.):
        """A frond from `at` out along the heading a: up, then over."""
        t = np.linspace(0, 1, n); d = np.array((math.cos(a), math.sin(a), 0)); P = np.asarray(at, float)+d*(L*t)[:, None]*(.55+.45*t[:, None])+Z*(rise*np.sin(t*math.pi*.62*droop))[:, None]; self.card(cell, P, w, (-math.sin(a)*math.cos(twist), math.cos(a)*math.cos(twist), math.sin(twist)), col, np.asarray(at)-Z*.3)

    def clump(self, at, r, n, seed, cell='spray', col=1., size=1.):
        for j in range(n):
            u, v = chance(j, seed), chance(j, seed, 3); a = j*2.4; z = 1-1.7*u; q = math.sqrt(max(0, 1-z*z)); o = np.array((q*math.cos(a), q*math.sin(a), z*.75)); c = np.asarray(at)+o*r*(.55+.4*v); d = o*.6+Z*.35; d /= np.linalg.norm(d); s = np.cross(d, (math.cos(a*3), math.sin(a*3), .3)); s /= np.linalg.norm(s); h = r*.95*size*(.8+.4*v); self.card(cell, [c-d*h*.45, c+d*h*.1, c+d*h*.55], h, s, np.asarray(col)*(.72+.4*(z*.5+.5)), at)

    def shape(self):
        if not self.P: return []
        return [dict(P=np.concatenate(self.P), UV=np.concatenate(self.U), N=np.concatenate(self.N), C=np.clip(np.concatenate(self.C), 0, 1), I=np.array(self.I, 'i4'), sheet=LEAF, cut=.45, two=True, glow=0., gloss=20., spec=.12, tint=(1, 1, 1))]


def grow(kind_, i, k):
    """A plant about one metre high (or its own height for a tree), as leaves and wood."""
    L = Leaves(); c = lambda *p: chance(i, *p)
    if kind_ == 'fern': [L.arch('fern', (0, 0, .02), j*2.4+c(j), .75+.3*c(j, 2), .55+.5*c(j, 3)*(1-j/16), .34, 1.1, (.95, 1., .8)) for j in range(13)]
    elif kind_ == 'leafy': [L.arch('broad' if i % 2 else 'sword', (0, 0, 0), j*2.4, .55+.25*c(j), .75+.5*c(j, 3)*(1-j/14), .17 if i % 2 else .11, 1.3, (.78, .86, .74), 9) for j in range(16 if i % 2 else 20)]
    elif kind_ in ('shrub', 'flowering'):
        for j in range(5): a = j*T/5+i; p = np.array((.22*math.cos(a), .22*math.sin(a), .50+.12*c(j))); k.round([(0, 0, 0), p*.6, p], [.018, .012, .006], 'bark', 5, .8, (False, False)); L.clump(p, .34, 9, i*7+j)
        L.clump((0, 0, .72), .34, 10, i*5)
        if kind_ == 'flowering': [L.clump((.30*math.cos(j*2.4), .30*math.sin(j*2.4), .55+.4*c(j, 4)), .15, 3, j, 'bloom', 1.) for j in range(7)]
    elif kind_ in ('palm', 'banana'):
        n = 'palm' if kind_ == 'palm' else 'broad'; h = 0. if kind_ == 'palm' else .42
        if h: k.round([(0, 0, 0), (.01, 0, h*.6), (0, .01, h)], [.055, .045, .030], 'reed', 9, (.72, .74, .5), (False, False))
        [L.arch(n, (0, 0, h), j*2.4, .42+.15*c(j), (.62-.35*(j/14))*(1-h)*1.1, .30 if h == 0 else .125, 1.2+.4*c(j, 2), (.80, .88, .78), 9) for j in range(13 if h == 0 else 13)]
        if h: [k.round([(0, 0, h-.10), (.03*math.cos(j*2.4), .03*math.sin(j*2.4), h+.03), (.09*math.cos(j*2.4), .09*math.sin(j*2.4), h+.13)], [.020, .012, .004], 'reed', 5, (.62, .72, .36), (False, False)) for j in range(13)]
    elif kind_ == 'tallpalm':
        X = [(.05*math.sin(z*2.2), .03*z*z, z*.80) for z in np.linspace(0, 1, 9)]; k.round(X, [.030, .022, .019, .018, .017, .017, .016, .016, .018], 'bark', 9, (.95, .88, .78), (False, False)); [L.arch('palm', X[-1], j*2.4, .30+.05*c(j), .20-.018*j+.05, .15, 1.3, .95, 7) for j in range(17)]
    elif kind_ in ('tree', 'slim'):
        slim = kind_ == 'slim'; w = .11 if slim else .24; k.round([(0, 0, 0), (.01, .005, .06), (.015, 0, .30), (0, .02, .62)], [.045, .030, .022, .012], 'bark', 10, .95, (False, False))
        for j in range(4): a = j*T/4+c(j); k.round([(0, 0, .02), (.05*math.cos(a), .05*math.sin(a), .004), (.09*math.cos(a), .09*math.sin(a), -.01)], [.022, .014, .004], 'bark', 6, .9, (False, False))
        for j in range(9):
            a = j*2.4; z = .42+.50*(j+.5)/9; r = w*(1.05-abs(z-.60)*1.4); p = np.array((r*math.cos(a), r*math.sin(a), z)); k.round([(.01, .01, z-.16), p*[.6, .6, 1]-[0, 0, .05], p], [.010, .007, .003], 'bark', 5, .9, (False, False)); L.clump(p, .15 if not slim else .10, 13, i*11+j)
        L.clump((0, 0, .90), .12 if not slim else .09, 12, i)
    elif kind_ == 'reed': [L.card('reed', [(x, y, -.04), (x+.02, y, .5), (x+.09+.22*c(j), y+.16*(c(j, 2)-.4), 1.-.35*c(j, 3))], .34, (math.cos(a), math.sin(a), 0), .8, fold=.2) for j, (x, y, a) in enumerate(((0, 0, 0), (.12, .16, 1.1), (-.14, .08, 2.2), (.02, -.17, 2.9), (-.10, -.12, .6)))]
    elif kind_ == 'grass': [L.card('grass', [(.3*c(j)*math.cos(j*2), .3*c(j)*math.sin(j*2), -.05), (.04*math.cos(a+1), .04*math.sin(a+1), .45), (.16*math.cos(a+1), .16*math.sin(a+1), .95-.35*c(j, 7))], 1.25, (math.cos(a), math.sin(a), 0), (.50, .56, .46), fold=0) for j, a in enumerate((0, 1.05, 2.1))]
    elif kind_ == 'hist':                                                     # a stand-in for the held Hist: one great bole, its roots, a broad crown
        k.round([(0, 0, -.02), (.01, 0, .06), (.02, .01, .20), (0, .02, .42), (-.01, .01, .60)], [.115, .075, .058, .052, .045], 'bark', 16, (.92, .84, .74), (False, False))
        for j in range(9): a = j*T/9+.3*c(j); r = .20+.10*c(j, 2); k.round([(.02*math.cos(a), .02*math.sin(a), .12), (.09*math.cos(a), .09*math.sin(a), .035), (.16*math.cos(a+.2), .16*math.sin(a+.2), .02), (r*math.cos(a+.1), r*math.sin(a+.1), -.02)], [.035, .026, .015, .006], 'bark', 7, .85, (False, False))
        for j in range(12): a = j*2.4; e = .30+.13*c(j, 3); z = .66+.24*c(j, 5); p = np.array((e*math.cos(a), e*math.sin(a), z)); k.round([(0, .01, .50+.008*j), p*[.5, .5, .92], p], [.026, .016, .006], 'bark', 7, .9, (False, False)); L.clump(p, .15, 26, j, size=.75); L.clump(p*[.55, .55, 1.08], .13, 18, j+40, size=.75)
        L.clump((0, 0, .90), .16, 30, 99, size=.75)
    return L.shape()


def _shape(m, sheet):
    """A Mesh as one shape: corners joined, UV the way the game keeps them."""
    out = []
    for mat, (P, UV, C, N) in m.merged().items():
        P, UV, N, C = P.reshape(-1, 3), UV.reshape(-1, 2), N.reshape(-1, 3), np.clip(C.reshape(-1, 3), 0, 1.6); q = np.round(np.column_stack((P*2000, UV*4000, N*40, C*60))).astype('i8'); _, a, b = np.unique(q, axis=0, return_index=True, return_inverse=True); I = b.reshape(-1, 3)
        out.append(dict(P=P[a], UV=np.column_stack((UV[a, 0], 1-UV[a, 1])), N=N[a], C=C[a], I=I.astype('i4'), sheet=sheet, cut=None, two=False, glow=0., gloss=35., spec=.3, tint=(1, 1, 1)))
    return out


def box(shape): P = np.concatenate([s['P'] for s in shape]); return P.min(0), P.max(0)
def tokens(t): return re.findall('[a-z]+', str(t).lower())


FURNITURE = {'store': 'crate', 'shelf': 'shelf', 'hung': 'hanging', 'table': 'table', 'seat': 'stool', 'container': 'chest', 'bed': 'bed', 'station': 'table', 'small': 'box', 'rug': 'rug', 'hearth': 'cookpot'}
SAID = {'sleeping pallet': 'bedroll', 'work table': 'table', 'round table': 'roundtable', 'long bench': 'bench', 'back bench': 'backbench', 'tall jar': 'storejar', 'wide jar': 'storejar', 'murk jar': 'storejar', 'iron cooking pot': 'cookpot', 'cooking pot': 'cookpot', 'rope coil': 'rope', 'chopping block': 'block', 'straw post': 'dummy', 'armour stand': 'armourstand', 'weapon rack': 'weaponrack',
        'shield stand': 'shieldstand', 'candle stand': 'candlestand', 'lidded basket': 'bigbasket', 'deep basket': 'bigbasket', 'wide basket': 'bigbasket', 'fish basket': 'bigbasket', 'net basket': 'bigbasket', 'wicker basket': 'bigbasket', 'hide frame': 'tanning', 'fish frame': 'tanning', 'cloak pegs': 'pegs', 'wall map': 'hanging', 'cloth rack': 'loom', 'strongbox': 'chest', 'counter': 'table',
        'wood burner': 'forge', 'enchanting set': 'table', 'armour bench': 'table', 'washstand': 'table', 'table candle': 'candle', 'small rug': 'rug', 'mirror': 'hanging', 'painting': 'hanging', 'wind chimes': 'hanging', 'resin strings': 'herbs', 'candle lantern': 'lantern', 'spinning wheel': 'grindstone', 'handcart on its legs': 'cart', 'leaf tray': 'plate', 'drying net': 'net'}
THING = dict(chain='rope', skeleton='bone', shackle='rope', shackles='rope', hinge='coin', clay='ore', ing='herbs', slime='bowl', loot='bone', resin='gem', milkof='jug', sa='bottle', lel='bottle', pot='kettle', crocodile='hide', bell='herbs', sap='gem', flower='herbs', gourd='fruit', cushion='cloth', soap='ingot', bark='hide', board='plate', stone='ore', rock='ore', iron='ingot', spider='crab', lamp='lantern', table='box')
WALLED = {'hanging', 'pegs'}


FINE = {'roundtable', 'cupboard', 'hanging', 'rug', 'book'}       # what a Dunmer scene has in red lacquer; its casks and carts are grey wood
def sheet_of(make): return 'explorer\\'+paint.MAKES[make].lower()


BOOK = [0.26, 0.32, 0.06]


SYNONYM = dict(swords='sword', helm='helmet', gloves='gauntlets', gauntlets='gloves', arrows='arrow', ledger='book', ledgers='book', papers='paper', keys='key', nails='ingot', belts='belt')


class Shop:
    def __init__(self, make='imp'):
        self.make, self.sheet, self.made, self.unknown, self.used = make, 'explorer\\'+paint.MAKES[make].lower(), {}, {}, {}
        self.table = json.loads((FURNISH/'table.json').read_text())['pieces']
        for p in sorted((FURNISH/'made').glob('*.json')): self.table.update(json.loads(p.read_text())['pieces'])
        self.held = json.loads((FURNISH/'held.json').read_text())['things']; self._all = None; self.mine = {}; self.standing = set()
        self.library = library.given(); self.real, self.plain = {}, {}              # {what stands as its own model, or as a plain block: how often}

    def own(self, kind, name, size, middle=(0, 0), foot=0.):
        """The thing itself from the library, as it is: no fit but its place. What the library lacks stands as a plain block of its size."""
        k = self.library.key(kind, name)
        if k: self.made.setdefault(k, self.library.shapes(k)); self.real[name] = self.real.get(name, 0)+1; return k, np.eye(4)
        k = 'plain:'+':'.join(f'{v:.3f}' for v in size); self.made.setdefault(k, library.block(size)); self.plain[name] = self.plain.get(name, 0)+1; M = np.eye(4); M[:3, 3] = (*middle, foot); return k, M

    def find(self, words):
        """The held thing that words speak of, by its id: the last of them that one goes by."""
        for w in reversed(words):
            for v in (w, w[:-1] if w.endswith('s') else w, SYNONYM.get(w)):
                got = v and next((i for i, h in self.held.items() if (h['name'].split()[-1] == v or v in h.get('words', [])) and self.library.key('item', i)), None)
                if got: return got
        return None

    def measure(self, id_):
        """The name, the kind and the size of a loose thing, by its id."""
        if id_ in self.held: return self.held[id_]
        if id_ in self.mine: return dict(words=[], **{k: self.mine[id_][k] for k in ('name', 'kind', 'size')})
        if self._all is None: self._all = {r['id']: r for r in map(json.loads, (FURNISH/'measures.jsonl').read_text().splitlines())}
        r = self._all.get(id_)
        if not r:                                                                  # a title of books.jsonl, whose model was not measured by itself: a book's middling size
            self._books = getattr(self, '_books', None) or {q['id'] for q in map(json.loads, (FURNISH/'books.jsonl').read_text().splitlines())}
            return dict(name='book', kind='book', size=BOOK, words=[]) if id_ in self._books else None
        return dict(name=r['name'], kind=r['kind'], size=[max(.01, b-a) for a, b in zip(r['lo'], r['hi'])], words=[])

    def draw(self, name, i=0):
        """A prop by its kind, drawn once; three of each kind, so that no shelf is a row of one."""
        rough = self.make == 'dun' and name not in FINE; i = i % (6 if name == 'gem' else 3 if name not in ('book', 'cloth', 'bowl') else 7); key = f'prop:{name}:{i}'
        if key not in self.made:
            k = K('poo' if rough else self.make); k.n = sum(map(ord, name))+31*i; KINDS[name]['make'](k, i); big = np.ptp(k.m.bounds(), axis=0).max() if hasattr(k.m, 'bounds') else 1.
            shade.place({name: k.m}, [(name, (0, 0, 0), 0., 1., None)], [], low=.50, reach=.30 if big > .5 else .08, near=.004); self.made[key] = _shape(k.m, sheet_of('poo') if rough else self.sheet)
        return key

    def fit(self, key, size, middle=(0, 0), foot=0., loose=True):
        """The 4 x 4 that lays a prop in a box of that size: turned a quarter when that is nearer its own shape."""
        lo, hi = box(self.made[key]); own = np.maximum(hi-lo, 1e-3); s = np.maximum(np.asarray(size, float), 4e-3); M = np.eye(4); c = (lo+hi)/2; quarter = loose and (own[0] > own[1]) != (s[0] > s[1]) and abs(math.log(s[0]/s[1])) > .15
        t = s[[1, 0, 2]] if quarter else s; f = t/own; g = float(np.exp(np.log(f).mean())); f = np.clip(f, g*.45, g*2.2) if loose else f
        M[:3, :3] = (np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]) if quarter else np.eye(3))@np.diag(f); M[:3, 3] = np.array((*middle, foot))-M[:3, :3]@np.array((c[0], c[1], lo[2])); return M

    def name(self, words, size=None, otherwise='box'):
        for w in reversed(words):                                                # the last word says what a thing is, the first what sort
            for n, q in KINDS.items():
                if w in THING: return THING[w]
                if w in q['words'] or w == n or w.endswith('s') and w[:-1] in q['words']: return n
        self.unknown[' '.join(words)] = otherwise; return otherwise

    def loose(self, id_, i=0):
        r = self.measure(id_)
        if not r: self.unknown[id_] = 'nothing'; return None, None
        if id_ in self.mine:                                                       # the kit's own thing, once: where it stands by a row of the room it is not laid again
            q = self.mine[id_]; k = f'mine:{id_}'
            if q['stem'] in self.standing: return None, None
            if k not in self.made: self.made[k] = q['shapes']()
            lo, hi = box(self.made[k]); M = np.eye(4); M[:3, 3] = (-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, -lo[2]); return k, M
        if self.library: return self.own('item', id_, r['size'])
        W = tokens(r['name']); size = r['size']; weapon = r.get('kind') in ('weapon', 'armour', 'book', 'food or potion')
        flat = min(size) < .05 and max(size) > .2; n = self.name(W, size, dict(weapon='sword', armour='cuirass', book='book').get(r.get('kind'), 'bottle' if r.get('kind') == 'food or potion' else 'hide' if flat else 'purse'))
        if r.get('kind') == 'armour' and n not in ('helmet', 'boots', 'gloves', 'shield', 'cuirass', 'hide', 'cloth'): n = 'cuirass'
        if n in ('gem', 'coin') and max(size) > .16: n = 'jar'                    # sap and amber by the crock, not a jewel as large as a head
        key = self.draw(n, i+sum(map(ord, id_))); size = list(size)
        lo, hi = box(self.made[key])
        if n in ('spear', 'sword', 'axe', 'bow', 'knife', 'broom', 'arrows', 'hammer', 'quill') and np.argmax(size) == 2: size = [size[2], max(size[:2]), min(size[:2])]     # it lies, however its own model stands
        self.used[n] = self.used.get(n, 0)+1; return key, self.fit(key, size)

    def piece(self, word, i=0):
        """A piece of furniture by its word: the dressing kit's own shape where the word is one of its, else the nearest prop in the piece's box."""
        r = self.table.get(word)
        if not r: self.unknown[str(word)] = 'left out: not in the table'; return None, None
        s = np.array(r['size'], float); mid = r.get('middle', (0, 0)); foot = min([q['z'][0] for q in r.get('layers', [])] or [0.]); bare = re.sub(r'^(fort|dunmer|saxhleel|fine|narrow|wide|small|coldbrine) ', '', word)
        if self.library: return self.own('piece', word, s, mid, foot)
        if word in shapes.load():
            key = f'shape:{word}'
            if key not in self.made: self.made[key] = _shape(shapes.build(word, self.make).m, self.sheet)
            return key, self.fit(key, s, mid, foot, False)
        W = tokens(word); n = SAID.get(word) or SAID.get(bare) or next((q for w in reversed(W) for q in KINDS if w == q or w in KINDS[q]['words'] and q in ('chair', 'stool', 'bench', 'table', 'bed', 'bedroll', 'shelf', 'cupboard', 'chest', 'barrel', 'crate', 'sack', 'firewood', 'rug', 'hanging', 'brazier', 'anvil', 'forge', 'loom', 'grindstone', 'lantern', 'storejar', 'bigbasket', 'basket', 'rope', 'fish', 'meat', 'mushroom', 'herbs', 'cart', 'pegs')), None)
        if not n and {'drying', 'bunch', 'garlic'} & {*word.split()}: n = 'herbs'                    # a hung bunch, harvested where it hangs
        if not n: n = FURNITURE.get(r.get('kind'), 'crate'); self.unknown[word] = n
        if n == 'basket': n = 'bigbasket'
        if n == 'bedroll': s[2] = min(s[2], .36)
        key = self.draw(n, i); self.used[n] = self.used.get(n, 0)+1; return key, self.fit(key, s, mid, foot, False)

    def plant(self, row):
        """A plant by its kind and height; four of each."""
        n = row['kind'] if row['kind'] in ('fern', 'leafy', 'shrub', 'flowering', 'palm', 'banana', 'slim', 'tree', 'tallpalm', 'reed', 'grass', 'hist') else None
        if not n: W = tokens(row['kind']); n = next((b for a, b in (('hist', 'hist'), ('palm', 'palm'), ('fern', 'fern'), ('reed', 'reed'), ('rice', 'grass'), ('sedge', 'grass'), ('cane', 'reed'), ('grass', 'grass'), ('tree', 'tree'), ('mangrove', 'tree'), ('cypress', 'tree'), ('willow', 'tree'), ('flower', 'flowering'), ('vine', 'shrub'), ('bush', 'shrub')) if a in W), 'leafy'); self.unknown[f"plant {row['kind']}"] = n
        i = sum(map(ord, str(row.get('id', '')))) % (4 if n != 'hist' else 1); key = f'plant:{n}:{i}'
        if key not in self.made: k = K(self.make); k.n = 5*i; L = grow(n, i, k); self.made[key] = (_shape(k.m, self.sheet) if k.m.parts else [])+L
        lo, hi = box(self.made[key]); f = float(row.get('tall') or 1.)/hi[2]; M = np.diag([f, f, f, 1.]); return key, M


def sheets(make):
    """The sheets the props wear, as pictures of ours: {name: (colour RGBA 0..255, normal with green down 0..255)}."""
    from PIL import Image
    from sheets import field
    paint.OUT.mkdir(parents=True, exist_ok=True); out = {}
    for m in {make, 'poo'} if make == 'dun' else {make}:
        paint.one(m); n = paint.MAKES[m]; c = np.asarray(Image.open(paint.OUT/f'{n}.png').convert('RGBA')); q = np.asarray(Image.open(paint.OUT/f'{n}_n.png').convert('RGBA')).copy(); q[..., 1] = 255-q[..., 1]; out[sheet_of(m)] = (c, q)
    a, h = leaves(); s = np.asarray(field.normal(np.vstack((h, h))*.004, 1.))[:len(h)]; s = s if s.max() > 1.5 else np.rint((s if s.min() >= 0 else s*.5+.5)*255); s = np.dstack((s[..., 0], 255-s[..., 1], s[..., 2], np.full(h.shape, 60.)))
    out[LEAF] = (np.rint(a*255).clip(0, 255).astype('u1'), s.clip(0, 255).astype('u1')); return out


if __name__ == '__main__':                                                       # python viewer/explorer/props.py : each kind, its triangles
    S = Shop(sys.argv[1] if len(sys.argv) > 1 else 'imp')
    for n in KINDS: print(f"{n:12}{sum(len(s['I']) for s in S.made[S.draw(n)]):6}", end='\n' if list(KINDS).index(n) % 5 == 4 else '')
    for n in ('fern', 'leafy', 'shrub', 'flowering', 'palm', 'banana', 'slim', 'tree', 'tallpalm', 'reed', 'grass', 'hist'): k, _ = S.plant(dict(kind=n, tall=1.)); print(f"{n:12}{sum(len(s['I']) for s in S.made[k]):6}", end='')
    print(); bad = [w for w in S.table if S.piece(w)[0] is None]; print(len(S.table), 'pieces', S.unknown); S.unknown.clear(); [S.loose(i) for i in S.held]; print(len(S.held), 'held', S.unknown)
