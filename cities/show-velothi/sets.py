"""Regenerate the kit's furnishing sets from finished rooms: python cities/show-velothi/sets.py.

Add a space below. Each string is one bundle of source ids, split on spaces.
Keep goods with their support. take is an inclusive range of optional bundles.
The generator refuses omitted and duplicate ids, or goods separated from a top.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
KITS = HERE.parents[1] / "kits"
CORE = KITS / "core/furnish"


def group(habit, always, optional=(), take=(0, 0)):
    return dict(habit=habit, always=[s.split() for s in always],
                optional=[s.split() for s in optional], take=list(take))


def burial(person):
    """The low bowl and high gifts belong to the same urn, even across floors."""
    return f"{person}-urn {person}-foot-goods {person}-crown-goods"


SPACES = {
    "ReedGate": ("outdoors", {"stone": "charcoal", "canopy": "dust grey", "basket": "reed yellow"}, {
        "watch": group("Leave the approach clear for a bow. Keep payment behind the seat under the silk.",
                       ["case seat", "drink"], ["food", "box"], (1, 2)),
        "salvage": group("Work on a web slab against the wall. Stand the clean lengths clear of the pitch.",
                         ["cutting-goods", "basket pitch"], ["cord", "sack"], (1, 2)),
    }),
    "FeedingPit": ("rooms", {"metal": "rusty iron", "glass": "ruby", "wool": "oxblood"}, {
        "keepers": group("Give each keeper a gift by the lamp. Empty a niche where someone has passed first.",
                         ["keeper-2-goods", "keeper-15-goods"],
                         [f"keeper-{i}-goods" for i in (5, 7, 9, 11, 13)], (2, 5)),
        "vow": group("Bring the two keeper urns together below the ramp. Set a cup on the altar above them.",
                     ["first last", "vow-goods"], ["salt"], (0, 1)),
        "apprentice": group("Put the ledger near the bed and the locked case behind it. Keep firewood off the rug.",
                            ["writing list", "bed case", "water food"], ["clothes", "fuel", "rug"], (1, 3)),
    }),
    "HighHome": ("rooms", {"wood": "red saltrice stain", "weave": "madder red", "pottery": "warm ash"}, {
        "window": group("Put the archer between red glass and table, facing the door. Leave the feathers beside the food.",
                        ["table chair table-top"], ["chair2", "rug", "south-wall"], (1, 3)),
        "driver": group("Save one side of the recess for a travelling urn. Keep the driver's horn and hide above the water.",
                        ["driver-urn urns-low-goods urns-high-goods"]),
        "pantry": group("Keep provisions below the pay slips. Stand the heavy vessels together at the stair foot.",
                        ["low-low-goods low-high-goods"], ["k-jar", "k-basket", "k-urn", "k-sack", "k-crate"], (2, 5)),
        "sleep": group("Keep the previous family’s boots beside the child’s story on the short shelf. Give the new occupant the bed and a lock.",
                       ["bed chest shelf b-west"], ["night night-top", "rug2", "b-basket", "b-jar"], (1, 4)),
        "stitching": group("Put the strap oil beside the spare buckles where the light reaches the needle.",
                           ["stitching strap-oil"], ["remnants"], (0, 1)),
    }),
    "HarnessHall": ("rooms", {"metal": "rubbed bronze", "cloth": "greyed red", "hide": "smoke brown", "inlay": "garnet"}, {
        "tally": group("Keep a clear view of the stair from the desk. Keep The Apprentice’s Assistant above the meal.",
                       ["desk desk-top desk-chair", "cap-b-low-goods cap-b-high-goods"],
                       ["cap-rug", "cap-table cap-table-top cap-chair", "cap-urn", "cap-jar"], (1, 4)),
        "drove": group("Keep feed below the charts, in the same recess as the horn. Box the reins dry.",
                       ["cap-grain cap-a-low-goods cap-a-high-goods"], ["cap-box"], (0, 1)),
        "porters": group("Leave room for a laden porter to swing round the stair. Put the bench beyond the turn.",
                         ["f-crates f-bench f-pegs"], ["f-crate", "f-sack", "f-jars", "f-nails f-straps",
                                                     "carrier ties", "f-south"], (2, 6)),
        "packing": group("Wipe the bronze at one cabinet and nail the boxes at another. Seat the workers out of the aisle.",
                         ["h-tableA h-tableA-top h-out1", "h-tableB h-tableB-top h-out3"],
                         ["h-stackA", "h-boxA", "h-boxB2", "h-sackA", "h-crateC", "h-out0 wrapping-goods h-wadding h-bedding h-binding", "h-out2"], (3, 7)),
        "armour": group("Lay a helm and its smaller piece side by side on a low board, ready for wrapping.",
                        [], ["rack-0-0 rack-0-1", "rack-1-0 rack-1-1"], (1, 2)),
        "mender": group("Give the good hide the low ledge. Put scrap above it and tools on the shelf within reach.",
                        ["h-shelfB h-shelfB-top mending salvage"],
                        ["h-boxC", "h-wax", "h-urnC", "h-jarC", "h-basketC", "h-hung1"], (2, 6)),
        "drinking": group("Store casks by the water barrel. Hang spare clothes out of the wet.",
                          ["h-stackC h-barrelC"], ["h-out4", "h-urnB", "h-hung2"], (1, 3)),
        "crypt": group("Leave the captain's last cup by the damaged lid. Pair each family urn with its trade on the ledge above.",
                       ["grave-bowl-goods prised-loose-goods"],
                       [f"family-{i} gifts-{i}-goods" for i in (1, 3, 5, 7)], (1, 4)),
        "guard": group("Keep the pay box within arm's reach of the pallet, clear of the mourners' way.",
                       ["bed coin"], ["c-stool", "c-lampstand", "c-basket"], (1, 3)),
    }),
    "StreetCamp": ("outdoors", {"cloth": "unbleached flax", "wood": "dark red", "metal": "sooty bronze"}, {
        "watch": group("Turn the borrowed bench to the fire. Keep the wages in sight of the players.",
                       ["table table-top seat chest"], ["stool", "tarp"], (0, 2)),
        "cart": group("Set nailed cases along the cart edge. Leave an open box beside the ties.",
                      ["crates"], ["crate-b crate-d", "crate-c", "cases lamp-oil twine", "cloth brass pegs"], (2, 4)),
        "water": group("Keep water close to the fire and the drink at the far end of the row.",
                       [], ["urn", "barrel"], (1, 2)),
        "stores": group("Raise meal and salt off the mud on the dry lip of the street.",
                        [], ["sacks", "casks"], (1, 2)),
    }),
    "FirstTomb": ("rooms", {"glass": "ruby red", "flowers": "nightshade violet", "metal": "salt-dulled bronze"}, {
        "ashes": group("Face the family recesses towards the lord’s ash pit. Leave a bowl of nightshade beside each urn.",
                       [burial("wife")], [burial("kin"), burial("guard"), burial("sailor")], (1, 3)),
        "crossing": group("Set salt and pouring water together by the door, within reach before stepping up to the ashes.",
                          ["salt pour"]),
        "loft": group("Keep the tutor’s horn or the pilot’s book on the high ledge. Stand the boatman’s plain urn opposite.",
                      ["boatman"], [burial("tutor"), burial("pilot")], (1, 2)),
        "levy": group("Lock the levy upstairs. Store the keeper’s linen beside the chest and keep scented oil across the room.",
                      ["heirloom"], ["robes", "oil"], (1, 2)),
    }),
    "SecondTomb": ("rooms", {"shell": "pearl grey", "weave": "faded madder", "glass": "sea blue", "metal": "old gold"}, {
        "navigator": group("Lay the horn between two bowls on the altar. Line the opposite wall with the three oarsmen.",
                           ["port-goods horn-goods starboard-goods"], ["oar-0 oar-1 oar-2"], (0, 1)),
        "family": group("Put the father’s horn above his cup. Give each son a shell. Leave The Wispmother upstairs with the elder.",
                        [burial("father")], [burial("son"), burial("sister"), burial("son2")], (1, 3)),
        "charts": group("Keep the captain’s seal above the tide line. Spread the woven coast before the boxes.",
                        ["heirloom"], ["box", "rug"], (1, 2)),
        "tribute": group("Set the wash jar on the way to the roof, beside whatever grain the family left.",
                         ["water"], ["grain"], (0, 1)),
    }),
    "Catchers": ("outdoors", {"rope": "straw yellow", "leather": "oiled brown", "metal": "blue grey iron"}, {
        "mending": group("Put knife and wax on a dry board under the fallen house. Stow the nets out of the spray.",
                         ["board hooks", "nets"], ["twine", "strap"], (0, 2)),
        "bait": group("Keep fish heads at the beach end, across the carrying gap from the wash barrel.",
                      ["bait"], ["wash"], (0, 1)),
        "watch": group("Face the stool towards the fire. Tuck the stolen box behind the watcher, clear of the net path.",
                       ["watch"], ["box"], (0, 1)),
    }),
    "BarredHall": ("rooms", {"stone":"salt white", "glass":"blood red", "water":"deep teal"}, {
        "offerings": group("Keep urn and bowl above the wet line. Only heavy things are left on the drowned shelf.",
                           ["urn-0w bowl-0w-goods tide-0w"],
                           [f"urn-{k} bowl-{k}-goods tide-{k}" for k in ("0e","1w","1e","2w","2e","3w","3e")], (2,7)),
        "salvage": group("The heavy box has sunk. The broken offerings lie against the opposite wall.",
                         ["heirloom"], ["lost lost2"], (0,1)),
    }),
    "Mound": ("outdoors", {"stone": "wet basalt", "flowers": "nightshade violet", "fruit": "apple red"}, {
        "visitors": group("Leave fresh fruit and a beaker on the lip of the niche. Stand the old flowers below it.",
                          ["fruit-goods salt-goods cup-goods cakes-goods harvest-goods vase"], ["alms", "seat"], (0, 2)),
        "lamps": group("Stand the oil by the lamp. Keep the tapers dry across the path with the next offering.",
                       ["oil case"], ["bag"], (0, 1)),
    }),
    "AshWalk": ("rooms", {"ash": "dove grey", "metal": "warm brass", "water": "peat brown", "light": "leaf green"}, {
        "digging": group("Leave one burial half cleared. Lay the pick flat on the dry landing, clear of the descent.",
                         ["opened-goods pick"], ["pail", "tools"], (1, 2)),
        "packing": group("Lock the first sale away from the damp. Keep the new beakers wrapped for the journey to Archon.",
                         ["robbery bag haul-goods wrap-goods reserve sift-goods"], ["leather", "drink"], (0, 2)),
        "tideline": group("Give each family a beaker on both ledges. A sealed lower grave takes gifts only above its lid.",
                          [], ["g-street-4w-low g-street-4w-high", "g-street-4e-low g-street-4e-high",
                               "g-street-5w-high"], (1, 3)),
        "oldest": group("Offset the urn on the upper shelf to leave room for its bowl. Keep the heavy bronze below.",
                        [], ["urn0 g-street-6w-low g-street-6w-high", "urn1 g-street-6e-low g-street-6e-high"], (1, 2)),
        "oil": group("Set sealed oil jars in pairs on opposite sides of the drowned road, leaving the middle open.",
                     [], ["jar0 jar1", "jar2 jar3", "jar4 jar5"], (1, 3)),
    }),
    "Founders": ("rooms", {"silk": "faded madder", "metal": "honey gold", "stone": "sooty charcoal", "glass": "ruby red"}, {
        "passage": group("Set a bowl for each shore. Lay the two rolls between them under the star, facing the names.",
                         ["west-cup-goods passage-goods east-cup-goods"]),
        "voyage": group("Keep the crossing chart above the pilot’s urn. Give each traveller a beaker beside the ashes.",
                        [burial("pilot")], [burial("shipwright"), burial("scribe")], (0, 2)),
        "household": group("Leave fresh gifts on the low board. Put each person’s possessions high in the arch.",
                           [], [burial("guard"), burial("healer"), burial("child")], (1, 3)),
        "plunder": group("Set the chief’s box by the side aisle where the robbers can see the stair without crossing the table.",
                         ["plunder helm sort-goods chain garnet pearl first-coin second-coin third-coin fourth-coin fifth-coin"], ["tools"], (0, 1)),
    }),
    "RiceBank": ("outdoors", {"reed": "straw gold", "hide": "amber", "stone": "wet charcoal"}, {
        "ditch": group("Give the picker a stool beside the ditch. Leave the dropped hide on the bank within reach.",
                       ["picking bench skins"], ["water"], (0, 1)),
        "sorting": group("Keep the blade on the sorting board with the binding. Separate the bark from the fresh jelly.",
                         ["table knife", "barrel"], ["basket rush", "salt tray skinsack"], (1, 2)),
    }),
    "FarmHouse": ("rooms", {"weave": "russet", "hide": "honey gold", "enamel": "garnet", "wood": "dark brown"}, {
        "hearth": group("Set the iron pot over its own low cooking fire under the smoke vent. Leave room for the cook.",
                        ["pot kindling"], ["red", "rush"], (1, 2)),
        "breakfast": group("Set four places, including one for the son who sleeps above the calves. Keep rice by the pot.",
                           ["meal breakfast her-seat his-seat old-seat loft-seat", "pantry pantry-top tableware cups salt-board season"],
                           ["eggs", "catch", "seed"], (1, 3)),
        "family": group("Follow the curve of the dry wall with three beds. Put the mother’s remedies beside her pillow.",
                        ["farmer wife mother", "remedy remedy-top"], ["drink drink-top", "mat"], (1, 2)),
        "weaving": group("Keep the wearer’s collar on the sewing table. Set the loom across the fire from breakfast.",
                         ["sew mending sew-seat", "loom wool bolts"], ["dyes", "oil", "fibre"], (1, 3)),
        "shrine": group("Put flowers and a garnet beside the first farmer’s bowl. Keep spare wicks under a lid.",
                        ["shrine garnet dyework"], ["wick"], (0, 1)),
    }),
    "CuringHouse": ("rooms", {"hide": "amber", "jelly": "violet blue", "metal": "dark bronze", "salt": "chalk white"}, {
        "brine": group("Keep dry salt on the shelf above the vats. Leave a pail by the frames for dosing the brine.",
                       ["salt pickling flasks", "brine pail"], ["lime", "bark"], (1, 2)),
        "scraping": group("Spread the hide at the edge of the table. Keep a second pail at the blade end for rinsing.",
                          ["scrape knife rinse"], ["offcuts", "straps", "wax", "sand"], (2, 4)),
        "medicine": group("Keep samples and bottles together on the small table, apart from the scraps and rinse water.",
                          ["cure samples"]),
    }),
    "CalfShed": ("rooms", {"wood": "oiled brown", "glass": "ruby", "rope": "flax gold"}, {
        "watch": group("Keep the bed and clothes above the pen with a clear route to the stair.",
                       ["bed chest night late"], ["basket linen"], (0, 1)),
        "stores": group("Tuck grain sacks against the far wall with an empty carrying basket beside each supply.",
                        ["grain-2 grain-3 spare carry"], ["grain-1", "grain-4", "grain-5 grain-6"], (1, 3)),
        "feed": group("Put a day’s feed close to each gate and leave the approach to the troughs clear.",
                      ["grain-0 grain-8 grain-9", "lick-goods lick-west-goods"], ["grain-7", "grain-10", "grain-11"], (1, 3)),
    }),
    "StoneBarn": ("rooms", {"stone": "ash grey", "wood": "smoke brown", "rope": "straw yellow"}, {
        "door": group("Hang the broom and the door rope on opposite sides of the entrance. Keep the swept floor empty.",
                      ["rail-0 rail-1"], ["rail-2"], (0, 1)),
        "threshing": group("Give the flail and fans opposite walls. Stow all ties high on rails.",
                           ["rail-4 rail-5"], ["rail-3", "rail-6"], (1, 2)),
        "haul": group("Keep the long rope between the rake pegs on the wall opposite the door.",
                      ["rail-7 rail-8 rail-9"]),
    }),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def collect(name, folder, palette, groups, pieces, items):
    path = HERE / "draft" / folder / name
    room, source = read(path / "room.json"), read(path / "furnish.json")
    reserves = {q["id"]: q for q in room["reserves"]}
    things = {}
    for q in source["things"]:
        key, put = q["id"], q["put"]
        row = {k: v for k, v in q.items() if k not in ("pose", "form", "put")}
        if "piece" in q:
            row["size"] = pieces[q["piece"]]["size"]
        if "fills" in put:
            row["extent"] = reserves[put["fills"]]["extent"]
            if "head" in put:
                row["head"] = put["head"]
        elif "at" in put:
            row["at"], row["side"] = put["at"], put["side"]
        elif "on" in put:
            row["on"] = put["on"]
            if "board" in put:
                row["board"] = put["board"]
            if row["on"] in reserves:
                row["extent"] = reserves[row["on"]]["extent"]
                if "head" in reserves[row["on"]]:
                    row["head"] = reserves[row["on"]]["head"]
        else:
            row["wall"] = next(k for k in ("hung", "against") if k in put)
            row["side"] = put[row["wall"]]
            for field in ("height", "along"):
                if field in put:
                    row[field] = put[field]
        things[key] = row
    for q in room.get("held", []):
        things[q["id"]] = dict(id=q["id"], role=q["role"], individual=True, items=q["items"], why=q["why"])
    seen = set()
    for title, spec in groups.items():
        lo, hi = spec["take"]
        if not 0 <= lo <= hi <= len(spec["optional"]):
            raise ValueError(f"{name}/{title}: invalid optional range")
        for bundle in spec["always"] + spec["optional"]:
            for key in bundle:
                if key in seen:
                    raise ValueError(f"{name}/{title}: repeated {key}")
                seen.add(key)
                row = things[key]
                support = row.get("on", row.get("at"))
                if support and "extent" not in row and support not in bundle:
                    raise ValueError(f"{name}/{title}: missing support for {key}")
                for item in row.get("items", []):
                    items.add(item)
    if seen != things.keys():
        raise ValueError(f"{name}: unassigned {sorted(things.keys() - seen)}")
    return dict(kind=source["kind"], palette=palette, leave_free=[q["why"] for q in source["left_free"]],
                groups=groups, things=things)


def build():
    pieces = read(CORE / "table.json")["pieces"]
    held = read(CORE / "held.json")["things"]
    used = set()
    spaces = {name: collect(name, *spec, pieces, used) for name, spec in SPACES.items()}
    items = {k: {field: held[k][field] for field in ("name", "kind", "size")} for k in used if k in held}
    with (CORE / "measures.jsonl").open(encoding="utf-8") as rows:
        for line in rows:
            q = json.loads(line)
            if q["id"] in used and q["id"] not in items:
                items[q["id"]] = {k: q[k] for k in ("name", "kind", "lo", "hi")}
    if used != items.keys():
        raise ValueError(f"unknown held ids {used - items.keys()}")
    return dict(units="metres", spaces=spaces, items=dict(sorted(items.items())))


if __name__ == "__main__":
    path = KITS / "velothi-stone/furnish.json"
    path.write_text(json.dumps(build(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
