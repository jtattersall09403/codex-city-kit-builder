"""python cities/show-velothi/requirements.py     Writes docs/identities/velothi/requirements.md: every part the places ask for, who asks, where it comes from, which scene shows it."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]
P = dict(kar="Bala Karag", bal="Balormaak", net="Crooked Causeway", kao="Kaochalit", kor="Kornakim", ove="Ovezza", ten="Tenmal", vor="Vorannuhl", dra="Dralas Tomb", and_="Andalas Manor",
         set_="Ald Sethan", mar="Maren Tomb", vir="Virtluush", yin="Yina", kha="Kharraluhl", lun="Luntoc", tse="Tselan")
S = dict(street="High doors", sea="Sea tombs", ash="Ash street", farm="Netch farm", silk="Silk courts")
ALL = list(P)
# part, places, from, scenes that show it, how
R = [
 ("*Building, outside*",),
 ("Black tower in storeys that taper by one step, three to nine storeys high", "kar bal kao kor vor set_ and_ yin", "make", "street sea silk", "`tower.stack`: one series of storeys; a small tower is the upper part of a great one"),
 ("Storey faces: plain, blind arch, slit, window, door, niche", "kar bal kao kor vor set_ and_ yin vir dra mar ten", "make", "street sea silk", "a letter for each side of a storey"),
 ("Claw buttress at a corner or on a wall", "kar bal kao kor vor set_ and_ vir ove ten", "make", "street sea silk", "`tower.claw`, foot, run and hooked tip"),
 ("Tower heads: stepped dome under claws, scalloped terrace, unfinished with stacked stone, fallen in", "kar bal kao kor vor set_ and_", "make", "street sea silk", "`tower.head`"),
 ("Egg-headed doorway with carved surround and bronze door", "kar bal kao kor ove ten vor dra and_ set_ mar vir kha tse lun", "make", "street sea ash silk", "one opening shape in four widths; one leaf"),
 ("Door high in a wall, with its lip, brackets and planks to it", "bal kar set_", "make", "street sea", "`tower.lip`"),
 ("Arch from a roof to a door, and the arch of a quay", "kar ove set_ ten", "make", "sea", "`tower.span`: any span and fall"),
 ("Free wall in runs, thick, coursed, with a cap: whole, worn, broken, stub", "kar kao ove ten vor and_ vir yin kha tse dra lun", "make", "silk sea street ash", "`wall.run` with a top line you draw or that breaks from a seed"),
 ("Gate in a free wall", "vir yin kha kao vor", "make", "street sea silk", "`wall.run` with a doorway"),
 ("Stepped dome on the ground: whole, split, sunk, broken", "kor dra kao kha", "make", "ash silk", "`tomb.shell`, with a crack or a bite"),
 ("House of stone ribs with a shell roof: whole, ribs alone", "kha kao vor", "make", "silk", "`tomb.ribs`"),
 ("Low black tomb: upright, leaning, open", "dra kao mar kar kor vor", "make", "ash sea", "`tomb.low`"),
 ("Tomb front cut in a face, lintel for a name", "mar dra kar tse kha", "make", "ash silk", "`tomb.front`; stands on any cliff of the rocks kits"),
 ("Black paving in slabs: court, street, causeway, kerb", "kar bal net kao kor ove ten vir kha tse vor set_", "make", "street sea farm silk ash", "`wall.paving` over any outline, with stones missing"),
 ("Outdoor stair and stepped block", "bal ove ten tse yin mar vir set_", "make", "street sea silk", "`wall.stair`, `wall.stepped`"),
 ("Rubble and fallen blocks", "kao vor kha and_ vir kor ove kar mar tse", "make", "street silk sea ash", "`wall.fall`"),
 ("Chimney in black stone, any height", "yin lun and_ bal", "make", "street", "`tower.chimney`"),
 ("Low-pitched slab roof, whole and holed", "yin lun kao tse net", "make", "farm", "`hide.barn` roof"),
 ("Square stone barn or farmhouse", "net lun yin", "make", "farm", "`hide.barn`"),
 ("Dome of netch hide sewn over hoops, three sizes, lit through", "net", "make", "farm", "Thorn's Dunmer have no light house in their kit; a farm and a camp both use it"),
 ("Round pit with a ramp down its side", "vir kao kha vor", "make", "silk", "`pit.well` with a landing and keeper niches, `wall.pit` for an open shaft"),
 ("Still plank bridge and gangplank", "bal mar kor set_ ove", "make", "street", "`made.planks`"),
 ("*Below ground and inside*",),
 ("Hall in bays of three metres, three widths, ribbed egg vault", "kar bal kao kor ove ten vor dra set_ vir kha mar and_ tse", "make", "street sea ash silk", "`hall.build`"),
 ("Bay sides: plain, urn shelves, tomb shelf, ash alcove, panelled, doorway, broken through", "kar bal kao ove vor dra set_ vir kha mar and_ yin", "make", "street sea ash silk", "a letter for each side of a bay"),
 ("Tower room, square, with its stair to the next floor", "kar bal kao kor set_ yin and_", "make", "street sea", "`hall.tower_room`"),
 ("Round room under a dome", "kor and_ net kao", "make", "street ash farm", "`hall.round_room`"),
 ("Ash pit with a name over it", "kar kao dra vor", "make", "sea ash", "`tomb.ash_pit`"),
 ("Ash drift: dry, deep, turned to mud; the same shape in sand or silt", "dra kao kor bal kar", "make", "ash street", "`hall.drift` over any ground, any sheet"),
 ("Water standing in a hall: ankle, knee, waist", "kar set_ ove yin dra vir and_ lun", "make", "sea ash", "a level given to `hall.build`"),
 ("Bars and barred gate", "kar set_ vir ten vor", "make", "sea silk", "`made.grille`"),
 ("Bronze door, inside and out", "kar bal kao kor ove ten vor dra and_ set_ mar vir kha tse", "make", "street sea ash silk", "`made.leaf`"),
 ("Stone stair between levels", "kar bal kao kor ove dra and_ set_ mar vir yin kha tse", "make", "street sea ash", "`hall.flight`"),
 ("Roots through a crack or a wall", "dra and_ kha vor", "root-and-sap's; a joint here", "ash", "the broken bay and the split dome leave the hole; a few plain roots stand in it"),
 ("Raw rock passage and cave", "kor vor mar kha", "wild-deep", "", "the broken bay is the joint"),
 ("Sloping floors of a tipped house", "and_", "left for the place", "", "the tower rooms, turned by the placing: a room is one unit"),
 ("Painted crowd on plaster", "ten", "left for the place", "", "its one great thing; the plain bay takes any painted panel"),
 ("*Furnishing and dressing*",),
 ("Shelves and niches sized for urns", "kar kao dra mar set_ and_ kor vor kha vir", "make", "street sea ash", "0.92 m clear, for the held urn (0.73 wide) and jars"),
 ("Burial urns, bowls, beakers", "kar kao dra and_ kor mar kha tse", "held", "street sea ash", "`dunmer urn`, `ashlander urn`, bowls and beakers of held.json"),
 ("Ancestor altar with its web or ship, offering ledge", "kor vir kao dra ove kha set_", "make", "sea ash silk", "`made.altar`"),
 ("Hanging lamp of bronze and red glass; star lamp; bracket lamp; post lamp", "kar bal kao dra ten ove vir tse net", "make", "street sea ash silk farm", "`made.lamp`; the held lanterns are paper and hide, not this people's"),
 ("Fire bowl of stone or bronze", "kar mar kor kao vir", "make", "street sea ash", "`made.bowl`"),
 ("Dunmer beds, tables, chairs, shelves", "bal kao kor and_ net yin ove vir ten lun", "held", "street farm silk", "the `dunmer` words of table.json"),
 ("Stone bench and stone table of the hall", "kar bal kao dra vir set_ kor", "make", "sea ash silk", "`made.bench`, `made.slab`"),
 ("Arms rack and armour stand of bronze", "bal ove kor set_ kar", "make", "street", "`made.rack`; held racks are Nordic timber"),
 ("Hanging shell of a strider with benches", "bal", "make", "street", "asked by one place, and used as a hung seat, a boat and a cradle for goods by others"),
 ("Banner and hanging of red silk", "bal kao vir set_ kor vor ten", "make", "street ash", "plain cloth of the household: no faction's sign"),
 ("Old spider silk: sheet between walls, ceiling, hanging", "vir vor kao bal", "make", "silk", "`made.silk`"),
 ("Hung cage", "vir ten kao", "make", "silk", "`made.cage`"),
 ("Frame with a pulley, and chain rings", "vir set_ kao ove tse", "make", "silk sea", "`made.gallows` by the library's hoist method"),
 ("Tablets with names", "vir and_ kor set_ mar kar", "make", "sea silk", "a row of the carved sheet"),
 ("Crates, sacks, chests and bedrolls of robbers and hired men", "bal kao kor ove dra mar vir kha vor kar", "held", "street sea ash silk", "table.json"),
 ("Bronze armour, bonemold, ebony and elven blades", "bal kor ove kha dra kar set_ vir mar", "held", "street ash", "measures.jsonl"),
 ("Hides on racks, vats of jelly, netch leather", "net", "make", "farm", "racks and vats made; hides, jelly and leather held"),
 ("Farm things: saltrice, baskets, tools", "net ten lun tse", "held", "farm", "table.json and the library's wares"),
 ("Raft, reed ground, boats", "ove yin lun set_ kar", "floating, wreck-timber", "", "their kits; the tower's foot in water is the joint"),
]

SPACES = [
 ("Tomb hall, stair hall, vault of a founder", "kar kao dra mar set_ and_ vor kha tse", "the dead; whoever robs them", "ash pits, urns with a bowl before each, one chest worth the way"),
 ("Family house in a tower", "bal kao yin and_", "hired men, squatters, the first household's things still there", "bed, table, a high door with the wind in it"),
 ("Work and store hall", "bal ove net lun vir", "a harness maker once; packers now", "racks, crates, a bench to work at"),
 ("Shrine and ancestor room", "kor vir kao kha ten", "the family, a priestess", "altar, tablets, offerings, red light"),
 ("Den of a leader", "bal ove kao dra vir mar", "a necromancer, a robbers' chief", "desk or slab, bed, soul gems, a letter, a locked chest"),
 ("Farmhouse, curing house, barn", "net lun", "a Dunmer family and those who married in", "hearth, vats, hides, stores"),
 ("Flooded floor", "kar set_ yin ove dra", "slaughterfish, eels, crocodiles", "what sank and what was put above the water"),
 ("Street, court, causeway, tomb yard, landing", "bal kar kao kor ove vir vor kha tse ten net dra", "guards, packers, visitors with offerings", "lamps, planks, a fire, goods waiting"),
]


def count():
    rows = [r for r in R if len(r) > 1 and not r[2].startswith("left") and r[2] not in ("wild-deep", "floating, wreck-timber")]
    return len([r for r in rows if r[3]]), len(rows)


def main():
    _, k = count()
    path = Path(__file__).with_name("scenes.json")
    scenes = json.loads(path.read_text())["scenes"] if path.exists() else []
    by_id = {scene["id"]: scene["covers"] for scene in scenes}
    shown = {part for scene in scenes for part in scene.get("covers", [])}
    kinds = [r[0] for r in R if len(r)>1 and r[3] and r[0] in shown]
    label = "One scene lists" if len(scenes) == 1 else f"{len(scenes)} scenes list"
    progress = f"{label} {len(kinds)} of {k} parts ({round(100*len(kinds)/k)}%)."
    todo = [r[0] for r in R if len(r)>1 and r[3] and r[0] not in shown]
    L = ["# What the places ask of the Velothi kit", "", "*Written by `python cities/show-velothi/requirements.py`. Change that, not this page.*", "",
         "Read from all 18 records of [places.md](places.md). Coldbrine Mine is built already and is left out, so 17 places are counted.", "",
         "## Parts", "", "| Part | Places | Which | Where it comes from | Shown in | How |", "| --- | --- | --- | --- | --- | --- |"]
    for r in R:
        if len(r) == 1:
            L.append(f"| **{r[0].strip('*')}** | | | | | |")
            continue
        q = r[1].split()
        names = [S[i] for i in r[3].split() if r[0] in by_id.get(S[i].lower().replace(" ", "-"), [])]
        L.append(f"| {r[0]} | {len(q)} | {', '.join(P[i] for i in q)} | {r[2]} | {', '.join(names) or 'none'} | {r[4]} |")
    L += ["", f"**{progress}** The count covers what the kit makes or chooses. It excludes work assigned to another kit or to a single place.", "",
          *(["Still to show", "", *["- "+t for t in todo], ""] if todo else []),
          "## Rooms and spaces", "", "| Kind | Places | Who uses it | What makes it |", "| --- | --- | --- | --- |"]
    L += [f"| {a} | {', '.join(P[i] for i in b.split())} | {c} | {d} |" for a, b, c, d in SPACES]
    L += ["", "## Left for the place", "", "- Tenmal's painted crowd, its leader with amethyst eyes and its painted meadow.", "- Andalas Manor's lean, and the heap of wedged furniture (held pieces, piled by the builder of the place).",
          "- Kornakim's railed beam and fire basket at the tip of its hooked tower: `made.planks`, `made.bowl` and the hooked head are the parts.", "- Tselan's houses of pale stone (the xanmeer kit) and its quay crane (the library's `hoist`).",
          "- Ovezza's log raft and hulls (the wreck timber kit)."]
    (ROOT/"docs/identities/velothi/requirements.md").write_text("\n".join(L)+"\n")
    print(len(kinds), "of", k)


if __name__ == "__main__":
    main()
