"""python kits/woven-reed/write_sets.py     Writes furnish.json of both kits: how each people furnishes each kind of room and space, as groups. sets.py draws from it."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = json.loads((ROOT/"kits/core/furnish/held.json").read_text())["things"]
T = json.loads((ROOT/"kits/core/furnish/table.json").read_text())["pieces"]
L, K, S, B, R, J = "ArgonianLakeHouse.esl:", "King of the Murkmire.esp:", "Skyrim.esm:", "Here There Be Monsters - Curse of Cipactli.esp:", "_ResourcePack.esl:", "Journey to Baan Malur.esp:"
LOTS = {
    "bowls": [L+"00000C", L+"000009", L+"00000B", S+"0B9BDC", S+"03199A"], "raw fish": [K+"08EAE5", B+"85C5A2", B+"445196", S+"106E18", S+"0EBA03"], "supper": [J+"1E4816", B+"85C5A4", K+"005C43", B+"36F36A", B+"800BD9"],
    "dry food": [K+"005C43", S+"106E1A", K+"005C40", S+"064B41"], "drink": [S+"0C5348", S+"03133C", B+"64C0F6", J+"23631B"], "darts and poison": [S+"0F2014", S+"0F2012", K+"0A3262", J+"0A91A4", B+"440029"],
    "reed craft": [K+"080CB0", S+"03AD68", S+"06BC04", S+"01397E"], "keepsakes": [K+"19DFC9", K+"098ECC", K+"0B7A9B", B+"0B8A8C", K+"0A3268"], "books": [S+"01ACB9", S+"04C3C6", S+"04C3C8", S+"0B9BE0"], "charts": [K+"0F26BF", K+"0F26C3", S+"01ACB9"],
    "colour": [S+"04C3C6", L+"00000C", L+"00000B", J+"0D0B68"], "curios": [S+"0319E4", K+"0F7AE8", K+"0B7A9B", B+"36F366"], "meat": [B+"43AECC", B+"36F368", K+"000867"], "trophies": [S+"03AD68", S+"06BC02", S+"06BC04", K+"000867", B+"0F5791"],
    "pelts": [K+"000A09", B+"440022", B+"440020", J+"019D0C"], "salves": [S+"057F91", K+"0A3261", S+"0F2013", B+"70CFB5", J+"0A91A4"], "pearl": [S+"0EBA03", K+"0B7A9B", B+"0FA8E5", L+"00000C"], "crocks": [R+"000118", R+"000119", R+"00011A", S+"0B9BD4", S+"0B9BD2"],
    "baskets": [S+"012FE8", S+"012FE9", S+"012FDF"], "music": [S+"0DABA9", K+"098ECC", S+"105177"],
}
g = lambda name, *rows, **k: dict(group=name, rows=[r if isinstance(r, dict) else dict(zip(("made" if "." in r[0] else "piece", "lot", "how"), r)) for r in rows], **k)
G = {                                                       # groups: what stands together, and what lies on it. A made thing is a function of this kit; a piece a word of the table
    "hearth": g("hearth", dict(made="fittings.hearth", fire="cook"), dict(made="fittings.bench", count=[2, 3], stands="round it, 1.7 m off")), "great hearth": g("great hearth", dict(made="fittings.hearth", size=.74, fire="hearth"), dict(made="fittings.bench", count=[3, 4], stands="in two rows along the way")),
    "low meal": g("low meal", dict(made="fittings.low_table", round=True, lot="supper", amount="full"), dict(piece="small rug", stands="one side of it")), "long meal": g("long meal", dict(made="fittings.low_table", lot="bowls", amount="full"), dict(piece="rush rug", stands="before it")),
    "bed by the wall": g("bed by the wall", dict(made="fittings.berth"), dict(piece="small lidded basket", stands="at its foot")), "bunk between ribs": g("bunk between ribs", dict(made="fittings.berth", width=.84), dict(made="fittings.curtain", stands="across the room past the last bunk", some=.5)), "hammock": g("hammock", dict(made="fittings.hammock", stands="between two ribs, 1.1 m up"), dict(piece="deep basket", stands="under its foot")),
    "stores": g("stores", dict(piece=["murk jar", "tall jar", "wide jar"], count=[1, 2]), dict(piece=["tied sack", "wicker basket", "deep basket", "wide basket"], count=[2, 3]), stands="along a wall, touching"), "water by the door": g("water by the door", dict(piece="murk jar"), dict(piece="wide basket")),
    "hung shelf": g("hung shelf", dict(made="fittings.hung_shelf", tiers=2, lot=["bowls", "keepsakes", "reed craft", "dry food"], amount="some")), "wall of baskets": g("wall of baskets", dict(piece="flat basket", hung=1.35), dict(piece="woven star", hung=1.5), stands="0.5 m apart on one wall"), "nets on the wall": g("nets on the wall", dict(piece="net and snare rail", hung=1.35), dict(made="fittings.net", posts=False)),
    "smoke overhead": g("smoke overhead", dict(piece=["hanging fish", "drying net", "resin strings"], over="the hearth", foot=2.0, count=[1, 2])), "strings": g("strings", dict(made="fittings.strings", what="shell")), "bell strings": g("bell strings", dict(made="fittings.strings", what="bell")), "bone strings": g("bone strings", dict(made="fittings.strings", what="bone")),
    "well": g("well", dict(made="afloat.well"), dict(made="fittings.creel", stands="beside it")), "dart bench": g("dart bench", dict(made="fittings.counter", lot="darts and poison", amount="full"), dict(piece="deep basket", stands="at its end")), "counter of food": g("counter of food", dict(made="fittings.counter", lot=["dry food", "drink"], amount="full"), dict(piece="wide jar", stands="behind it")),
    "counter of salves": g("counter of salves", dict(made="fittings.counter", lot="salves", amount="full"), dict(piece="tall jar", stands="behind it")), "round shelves": g("round shelves", dict(made="fittings.round_shelf", lot=["books", "charts", "curios"], amount="full")), "reader's place": g("reader's place", dict(made="fittings.round_desk", lot="books", amount="some"), dict(piece="woven chair", stands="at it")),
    "paint bench": g("paint bench", dict(made="fittings.low_table", lot="colour", amount="full"), dict(piece=["tall jar", "wide jar"], count=[2, 3], stands="at its end: colour, ground in oil")), "painted screen": g("painted screen", dict(made="paint.panel", stands="1 m off a wall, a bed or a store behind it")), "rafts of the dead": g("rafts of the dead", dict(made="paint.blade", count=[3, 6], stands="on end against the frame, bow up")),
    "skinning bench": g("skinning bench", dict(made="fittings.low_table", lot="trophies", amount="full"), dict(piece="hide frame", stands="where the light is")), "meat": g("meat", dict(made="fittings.rack", kind="trunk"), dict(piece="tied sack", stands="by a leg: salt")), "skull": g("skull", dict(made="bones.skull", stands="on the end wall, or looking at whoever comes")),
    "great lamp": g("great lamp", dict(made="show: great_lamp", stands="in the middle, and nothing hung on the walls")), "ledge and water": g("ledge and water", dict(made="fittings.ledge"), dict(piece="fish basket", stands="on the lip")), "jeweller's bench": g("jeweller's bench", dict(made="fittings.low_table", h=.66, lot="pearl", amount="full"), dict(piece="small wide basket", stands="at its foot: waste shell")),
    "ring of shelves": g("ring of shelves", dict(made="fittings.ring_shelf", rail=.9), dict(made="fittings.round_stair"), dict(made="fittings.berth", count=[3, 5], stands="on it")), "music": g("music", dict(made="fittings.low_table", round=True, lot="music", amount="few")),
    "drying yard": g("drying yard", dict(made="fittings.rack", count=[1, 3]), dict(made="fittings.drying_mat", count=[1, 2]), dict(piece=["wide basket", "wicker basket"], count=[2, 3])), "reed for the next laying": g("reed for the next laying", dict(made="fields.sheaves"), dict(made="fields.stook", count=[1, 3])), "boat being bound": g("boat being bound", dict(made="afloat.boat", stands="up on the reed"), dict(made="fields.sheaves", small=True)),
    "stall": g("stall", dict(made="fittings.shade"), dict(made="fittings.counter", lot=["darts and poison", "raw fish", "reed craft"], amount="full"), dict(piece=["deep basket", "murk jar", "stack of small casks"], count=[2, 3])), "mending place": g("mending place", dict(made="fittings.net"), dict(made="fittings.bench"), dict(piece=["rope coil", "small wide basket"], count=[1, 2])),
    "moored boats": g("moored boats", dict(made="afloat.boat", count=[1, 3], age=[.1, .7]), dict(made="afloat.moor", count=[1, 2])), "lamps on the water": g("lamps on the water", dict(made="fittings.float_lamp", count=[2, 4], stands="10 m apart, where a boat turns")), "under the floor": g("under the floor", dict(made="afloat.under"), dict(made="afloat.hung_net", count=[2, 5])),
    "smoke pots": g("smoke pots", dict(made="show: smoke_pot", count=[2, 3], stands="in a line, 5 m apart: a lane no fly crosses")), "hides out": g("hides out", dict(made="show: hide_frame", count=[1, 2]), dict(piece="hide frame")), "gardens": g("gardens", dict(made="afloat.bed", count=[1, 4]), dict(made="afloat.plank")),
}
G.update({                                                  # what makes a room somebody's: kits/woven-reed/lived.py
    "gear on pegs": g("gear on pegs", dict(made="lived.pegs", what=["coil", "bag", "teeth", "gourd", "net", "shell", "creel"], stands="on a wall between two ribs, 1.6 to 1.8 m up, clear of the windows", count=[1, 3])),
    "catch on a line": g("catch on a line", dict(made="lived.line", what=["fish", "herb", "both"], stands="from wall to wall over the beds, 2.1 m up or more", count=[1, 3])),
    "net in a swag": g("net in a swag", dict(made="lived.swag", stands="from two pegs under the roof", count=[1, 2])),
    "sheets drying": g("sheets drying", dict(made="lived.line", what=["leaves"], stands="by the window"), dict(made="lived.scrolls", stands="below it"), dict(made="lived.spatter", stands="on the floor between")),
    "raft being painted": g("raft being painted", dict(made="lived.trestle", lot="colour", amount="some"), dict(made="lived.spatter", stands="round it"), dict(piece=["tall jar", "wide jar"], stands="at its end")),
    "masks": g("masks", dict(made="lived.mask", count=[3, 7], stands="in a loose row where a stair or a door passes them")),
    "hide in the making": g("hide in the making", dict(made="lived.scraped", stands="against the wall by the light"), dict(made="lived.rolls", some=.6, stands="on the floor beside it")),
    "hide on the wall": g("hide on the wall", dict(made="lived.on_wall", stands="where the first look from the door falls")),
    "fish over smoke": g("fish over smoke", dict(made="lived.smoker", fire="smoke", stands="under the smoke hole or by a wall")),
    "waste shell": g("waste shell", dict(made="lived.shell_heap", count=[1, 2], stands="under the bench it fell from"), dict(made="lived.clams", count=[2, 4], stands="in the water")),
    "loose reed": g("loose reed", dict(made="lived.litter", stands="over the whole floor, thick along the walls, none under what stands")),
})
for k in ("bed by the wall", "bunk between ribs"):
    G[k]["rows"].insert(1, dict(made="lived.blanket", what=["teal", "red", "ochre", "bark"], stands="over its foot"))
P = {
    "three-waters": dict(kit="floating", colours=["straw gold where it is new", "grey where it is old", "white shell", "one dyed cloth to a mast, red or ochre"], never=["stone", "a chair", "a painted wall"],
        habits=["They sit on the floor or on bundles, and eat from tables a hand and a half high.", "Beds and benches stand along the walls and the middle stays open.", "A well is in the floor of every hall and by every door, with a creel or a lid beside it.", "Each family hangs its own weaving where it sits.", "Lamps hang low, and on the water lower still."],
        rooms={"hall": (["great hearth", "well", "water by the door"], ["wall of baskets", "nets on the wall", "smoke overhead", "strings", "hung shelf", "stores", "long meal", "music"], [5, 7]), "home": (["low meal", "bed by the wall"], ["hearth", "hammock", "hung shelf", "stores", "strings", "well", "wall of baskets", "water by the door"], [3, 5]),
               "inn": (["great hearth", "bunk between ribs", "counter of food"], ["low meal", "stores", "smoke overhead", "hammock", "ring of shelves", "great lamp"], [3, 4]), "shop": (["dart bench", "stores"], ["hung shelf", "strings", "nets on the wall", "water by the door", "low meal"], [2, 3]), "workshop": (["jeweller's bench", "ledge and water"], ["hung shelf", "strings", "bed by the wall", "stores", "reader's place"], [2, 3]),
               "cook-house": (["great hearth", "long meal", "smoke overhead"], ["stores", "hung shelf", "water by the door"], [2, 3]), "yard": (["drying yard", "mending place"], ["stall", "reed for the next laying", "boat being bound", "strings"], [2, 3]), "landing": (["moored boats", "lamps on the water"], ["stall", "mending place", "drying yard", "gardens"], [2, 3]), "under the town": (["under the floor"], ["moored boats"], [0, 1])}),
    "agaceph": dict(kit="floating", colours=["red, teal, ochre, violet, blue and bone in flat planes with a dark line between", "pale boards", "clay"], never=["a sign that tells a stranger what is here", "bare walls", "two screens of one pattern"],
        habits=["Something painted stands across the first view from every door.", "Books go round the wall and one seat stands before them: a room has one reader.", "Clay bells hang where a stranger must brush them.", "Paint and ink are in reach of every table.", "What is worn out is painted again and never thrown away."],
        rooms={"library": (["round shelves", "reader's place"], ["bell strings", "water by the door", "stores", "painted screen"], [2, 3]), "home": (["painted screen", "bed by the wall", "low meal"], ["round shelves", "bell strings", "hung shelf", "paint bench", "stores"], [2, 4]), "hall": (["hearth", "rafts of the dead", "paint bench"], ["ring of shelves", "bell strings", "painted screen", "stores", "bed by the wall", "low meal"], [3, 5]),
               "shop": (["painted screen", "round shelves"], ["reader's place", "bell strings", "low meal", "stores"], [2, 3]), "landing": (["painted screen", "moored boats"], ["stall", "bell strings", "lamps on the water", "rafts of the dead", "gardens"], [2, 3])}),
    "tumnatu": dict(kit="woven-reed", colours=["the grey green of old reed", "bone", "smoked hide"], never=["a field", "a dyed cloth", "a thing that shines where the river could see it"],
        habits=["They live in what they killed: a rib is a post, a skull faces the door.", "A long room is parted by hides drawn half way.", "The way down the middle is clear, for they go out at night with no lamp.", "Meat hangs high and salt stands under it.", "Everything they own can be carried off in one night."],
        rooms={"hall": (["hearth", "bunk between ribs", "skull"], ["skinning bench", "counter of salves", "hung shelf", "bone strings", "stores", "smoke overhead", "low meal"], [4, 6]), "home": (["bed by the wall", "low meal"], ["stores", "bone strings", "skinning bench", "water by the door", "hammock"], [2, 3]), "gallery": (["bunk between ribs", "skinning bench"], ["stores", "hearth", "smoke overhead", "bone strings"], [2, 3]),
               "yard": (["meat", "smoke pots", "hearth"], ["hides out", "drying yard", "skull", "moored boats", "reed for the next laying"], [3, 4])}),
}

MORE = {"three-waters": dict(hall=["catch on a line", "net in a swag"], home=["gear on pegs", "catch on a line", "net in a swag", "fish over smoke"], inn=["gear on pegs", "catch on a line"], shop=["gear on pegs"], workshop=["waste shell", "gear on pegs", "net in a swag"]),
        "agaceph": dict(library=["sheets drying"], home=["sheets drying", "masks", "gear on pegs"], hall=["raft being painted", "masks", "sheets drying"], shop=["sheets drying"]),
        "tumnatu": dict(hall=["gear on pegs", "catch on a line", "hide in the making", "hide on the wall"], home=["gear on pegs", "catch on a line", "hide in the making", "hide on the wall"])}
for n, R in MORE.items():
    for r, q in R.items():
        if r in P[n]["rooms"]:
            a, c, (lo, hi) = P[n]["rooms"][r]
            P[n]["rooms"][r] = ([*a, "loose reed"], [*c, *q], [lo+1, hi+min(2, len(q))])


def main():
    used = {}
    bad = [f"{k}: {i}" for k, v in LOTS.items() for i in v if i not in H]
    for k, q in G.items():
        for r in q["rows"]:
            for w in ([r["piece"]] if isinstance(r.get("piece"), str) else r.get("piece", [])):
                if w not in T:
                    bad.append(f"{k}: no piece {w}")
            for w in ([r["lot"]] if isinstance(r.get("lot"), str) else r.get("lot", [])):
                if w not in LOTS:
                    bad.append(f"{k}: no lot {w}")
    if bad:
        sys.exit("\n".join(bad))
    for kit in ("woven-reed", "floating"):
        W = {n: dict(p, rooms={r: dict(always=a, choose=c, of=n_) for r, (a, c, n_) in p["rooms"].items()}) for n, p in P.items() if p["kit"] == kit}
        g_ = sorted({q for p in W.values() for r in p["rooms"].values() for q in (*r["always"], *r["choose"])})
        used.update({q: 1 for q in g_})
        out = dict(about="How each people of this kit furnishes each kind of room and space. `always` stands in every one; `of` says how many of `choose` go with it. kits/woven-reed/sets.py draws a room from it. Written by kits/woven-reed/write_sets.py.",
                   peoples=W, groups={q: G[q] for q in g_}, lots={q: [dict(id=i, name=H[i]["name"], size=[round(v, 2) for v in H[i]["size"]]) for i in LOTS[q]] for q in sorted({w for k in g_ for r in G[k]["rows"] for w in ([r["lot"]] if isinstance(r.get("lot"), str) else r.get("lot", []))})})
        (ROOT/"kits"/kit/"furnish.json").write_text(json.dumps(out, indent=1)+"\n")
    print(len(G), "groups,", len(set(G)-set(used)), "unused", set(G)-set(used), ",", len(LOTS), "lots")


if __name__ == "__main__":
    main()
