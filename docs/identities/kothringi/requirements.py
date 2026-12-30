"""python docs/identities/kothringi/requirements.py     Writes requirements.md from the rows below and counts what the scenes cover."""
from pathlib import Path
N = dict(Or='Orestheia', Ko='Korydon', To='Toklea', Kh='Kharaxos', Bu='Bucalos', Ki='Khariton', Ky='Kyrenos', Mo='Moonstone Hill', Bo="Boatbuilders' Slip", Ri='Ring Cairn', Qu='Quarry of Faces', Sh='Shard Hills', Le='Leafstone Shrine', Eu='Eurydike', Oe='Oeneas', Cr='Creel Ford', Kn='Knocking Gate', Hi='Hide Masts', My='Myroleon', Na='Nacydes', Ne='Nemeon', Fo='Four Smokes', Au='Aunike Crown', Ty='Tydeos', Rw='Ropewalk')
S = dict(hill='The hill of chimes', deep='The gallery and the cairn hall', pool="The Chime-Keepers' pool", knights='The hall of raised swords', seam='The street in the seam')
# part | places | held already | library or another kit | what the kit makes | scenes
R = """
Round fieldstone house wall in four sizes, whole, worn and broken|Or To Oe Cr Kn My Ne Ty Mo Na Bu|none|masonry.stone|stone.drum|hill pool
Inside of a round house, with its bench, hearth and niches|Or To Oe Kn My Ne Ty Fo Cr Ko|chests, stools, mats|masonry.stone|rooms.round_room|hill pool seam
Domed thatch with a chimney through it, whole, patched and rotted to its poles|Or To Oe My Ty Kn|none|cover.thatch|stone.dome|hill pool
Round-headed doorway with a carved ring and a plank or hide leaf|Or To Oe My Ty Kn Na Eu Bo Qu Fo Mo Ri|none|wood.timber|stone.doorway, stone.leaf|hill pool knights seam
Glass beads set in a wall, giving points of light|Or Ko Au To Le Kn|loose gems|glass.window|stone.beads|hill deep pool
Chimney standing free, in any height|Fo To My Kn Oe|none|masonry.stone|stone.chimney|pool seam
Chime-tower with iron arms, whole, snapped and fallen|Or Kn Ky To|none|metal.pair|stone.tower|hill
Copper chimes in six lengths: a ring of them, a rail of them, one alone|Or Ko Ky Oe Na Fo Eu To Kn|wind chimes (small, shell)|metal.pair|metal.chime|hill deep pool knights seam
Metal rope in any length, taut, slack and snapped, with its eye and tie|Or Ko To Ky Sh Au Ty Ne Rw Oe Ki Le|rope coil|metal.pair|metal.wire|hill deep pool seam
Beads strung on a wire or as a curtain, whole and torn|Le Au Or Ko Ne Bu Oe|none|glass.window|metal.beads|hill deep pool
Triskelion carved in a slab, a lintel, a boulder and a floor|Or Ri Cr Kn Mo Bo Le Eu|none|sheets/trim|carve.triskelion|hill deep pool knights
Ring of standing stones, whole and leaning|Or Mo Bo Au Le|none|lite/rock|stone.menhir|hill
Flat altar stone and offering shelf|Or Mo Le Ko Eu|none|masonry.stone|stone.altar|hill deep
Curved terrace or bank wall and its coping|Or To Mo Bu Bo Ty Kn|none|masonry.stone|stone.terrace|hill pool seam
Broad curved steps and straight steps|Or To Mo Ko Au Bo Le Kn Eu|none|masonry.stone|stone.steps|hill pool deep knights
Wide drum floor over a hollow, boarded, that sounds underfoot|Or To Ky|none|cover.boards_over|stone.drumfloor|hill
Great round hall with a wide dome, whole or broken open|Or To Ky|none|cover.thatch|stone.drum, stone.dome|hill
Round-headed gate in a wall, open, barred or walled up|Or Kn Eu Au|none|masonry.stone|stone.gate|hill knights
Round quay and causeway in steps into water|To Ki Bo Ko|none|works.jetty|stone.terrace, stone.steps|pool
Half-drowned and drowned house|To Ne Cr Or|none|weather.apply|stone.drum with a waterline|pool
Leaning pillar, plain and with a stair winding up it|Ko To|none|masonry.stone|stone.pillar|pool
Column in any height with an eye for a rope|Ky Or Eu Le To|none|masonry.stone|stone.column|deep
Deck hung on metal rope, level and sloping|Ko Ty Na|none|cover.boards|metal.deck|pool
Foot-bridge of metal rope and plank over a gap|Sh Ko To Rw|none|cover.boards|metal.deck|pool
Reed mending: cap, screen and patch on an old wall|To Ko Oe My Na Ty Ne|reed fences|cover.reed_wall, cover.mat|stone.mend|pool seam
Dyed mats and cloth of the Chime-Keepers|Ko To Oe My Na Ty Fo Ne|rugs, tapestries|wares.cloth, cover.mat_over|furnish.json|pool seam
Curved stone blade in any size, whole and broken|Eu|none|masonry.stone|stone.blade|knights
Long hall or barracks front, low and round-ended|Eu Or|none|masonry.stone|stone.long_wall|knights
Stone bunk, sick-bed and rack along a wall|Eu Or Bo Fo|sleeping pallet, weapon rack|masonry.stone|gear.bunk, gear.rack|knights
Curved gallery with a round vault, in runs, bends and spirals|Or Ri Mo Qu Bo Na Ko Rw Fo Kh Eu|none|masonry.stone|deep.gallery|deep knights seam
Shaft with a ledge or a gallery round it, and openings in|Or Mo Rw Qu|none|masonry.stone|deep.shaft|deep
Niche or grave in a gallery wall, closed and opened|Ri Qu Or Eu Le|urns|masonry.stone|deep.niche|deep knights
Small dry-stone dome of rings drawing in|Ri Mo Ko Fo Qu My|none|masonry.stone|deep.corbel|deep seam
Cavern hall with a round wall and a rough roof|Or Au Kn Sh Qu Mo|none|lite/cliff, lite/rock|deep.cavern|deep
Cairn set with beads, four shapes and any height, whole and opened|Or Au Qu Ri Mo|none|lite/rock|stone.cairn|deep hill
Bier and stone coffin|Au Eu Or Ri Bo|none|masonry.stone|gear.bier|deep knights
Joint where fieldstone meets white Ayleid wall or black Argonian stone|Or Sh Eu|the held Ayleid set|masonry.stone|deep.joint|deep knights
Fallen stretch of vault with rubble|Or Rw Mo Eu Ri Kh Ki Bo|none|lite/rock|deep.fall|deep seam
Flooded run and water's edge|Or To Kh Ki Bo Kn Rw Oe Bu|none|none needed|a gallery with a water line|deep pool
Statue of moonstone, half out of the rock and finished|Mo Or Qu Eu|none|none|carve.figure|deep
Carved face|Qu Eu Or|none|none|carve.face, carve.face_stone|deep
Moonstone and copper veins in a wall|Mo Na Ki Oe Kh|ore the game holds|lite/cliff|deep.vein|seam deep
House front that closes a gap in rock, any width|Na Ty Qu Bo Sh Fo|none|masonry.stone|stone.front|seam
Kiln or oven, domed, with a door|Sh My To Oe Na|none|masonry.stone|stone.kiln|seam
Open casting forge with its floor of moulds|Na Ko Oe To Ty Or|anvil, smith's tool board|metal.pair|gear.forge, gear.moulds|seam
Casting pit with a great bell over it|Or Ko Oe|none|metal.pair|metal.bell, stone.pit|seam
Leaning hoist with a hook and drum|Au Na Mo Or|none|lite/hoist|gear.hoist|deep
Crooked pit prop and lintel|Na Ki Kh|none|craft.member|gear.prop|seam
Mine gallery in ore rock|Na Ki Kh Mo Hi|none|lite/cliff|deep.gallery with a rock skin|seam
Clay wall printed with palms, whole and broken|Na Kn|none|plaster.plaster|deep.claywall|seam
Bank of potsherds or slag against a wall|Sh Oe Na|none|lite/rock|base.heap in slag or shards|seam
Frame of chimes that a tune is played on|Or Ky Na|none|metal.pair|metal.frame|hill deep
Door of chimes, bronze gate and barred wicket|Or Au Kn Eu|none|metal.pair|metal.gate|hill deep
Shelf for jars and grave gifts|Le To My Qu Kn Ko|jars, urns|masonry.stone|gear.shelf|pool deep
Workshop bench of the bead-setter, the relic-smith, the healer|Ko To My Na Ty Oe|work table, tool boards|craft.member|gear.workbench|pool seam
Kothringi arms and armour on racks and pegs|Or To Eu Au Rw Ty|weapon rack, held arms|craft.member|gear.rack|knights pool
Hearth in the middle of a floor with its pot|Or To Oe Cr Kn My Fo Ty Na Ko Ne|iron cooking pot|masonry.stone|gear.hearth|hill pool seam
Lamp: a copper bowl on metal rope, and a niche lamp|Ko To Na My Or Kn Rw Fo|lanterns|wares.lantern|metal.lamp|pool knights seam deep
Eel pen, jar cellar and wet cellar under a house|To Ne My|jars, fish baskets|works.screen|rooms.round_room with a water line|pool
Boat at a quay|To Ne Ko Bu Ki|none|works.boat|the library's boat|pool
Tents and packs of those who camp in a ruin|Or Mo Bu Eu Le Sh|bedrolls, the game's tents|works.canopy|furnish.json|hill
Rope hook wall and long rope floor|Rw Bo|rope coils|craft.pin|dress.pegs|pool
Vault with a boat slip in it|Bo Ki|none|masonry.stone|deep.gallery, stone.steps|
Ship's hull ashore|Ki Bo Hi Ne||the wreck-timber lane||
Planted copper gutter and spout|My||||
Glazed shard cone|Sh||||
Stair of harpoons|Ty||||
Silver-blue horn on a stand|Or||||
Eye-window gallery behind faces|Qu|none|masonry.stone|deep.gallery with openings, carve.face|
""".strip().split('\n')
ALONE = ('Planted', 'Glazed', 'Stair of harpoons', 'Silver-blue')
def main():
    rows, left, got = [], [], 0
    for r in R:
        p, w, held, lib, make, sc = (r.split('|') + ['']*6)[:6]; w = w.split()
        if p.startswith(ALONE): left.append(f'- {p} ({N[w[0]]})'); continue
        got += bool(sc.strip()); rows.append(f"| {p} | {len(w)} | {', '.join(N[x] for x in w)} | {held or 'none'} | {lib or 'none'} | {make or 'nothing: it is theirs'} | {', '.join(S[x] for x in sc.split()) or 'not shown'} |")
    n = len(rows); wt = sum(len(r.split('|')[1].split()) for r in R if not r.startswith(ALONE)); wg = sum(len(r.split('|')[1].split()) for r in R if not r.startswith(ALONE) and r.split('|')[5].strip())
    t = (Path(__file__).parent/'requirements.head.md').read_text()
    t = t.replace('{COVER}', f'{got} of {n} parts ({100*got//n} in 100), which answer {wg} of the {wt} calls the places make ({100*wg//wt} in 100)')
    t = t.replace('{TABLE}', '| Part | Places | Which | Held already | In the library | What this kit makes | Shown in |\n|---|---|---|---|---|---|---|\n' + '\n'.join(rows)).replace('{LEFT}', '\n'.join(left))
    Path(__file__).with_name('requirements.md').write_text(t); print(got, n, wg, wt)
main()
