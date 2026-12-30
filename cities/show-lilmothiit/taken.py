"""python cities/show-lilmothiit/taken.py FILE     Answers a reader's list of what a player would take (one JSON a line: picture, thing | none) and writes takeable.json.
An answer that names a held thing must name one that a goods row of that very room or space lays; an answer that names a thing of items.json must name a piece that hangs or lies there. Anything else stops it."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = json.loads((HERE.parents[1]/"kits/core/furnish/held.json").read_text(encoding="utf-8"))["things"]
OUT = {"den-village": "DenField", "kite-hall": "KiteLee", "shell-pits": "SmugglersYard", "lake-tavern": "LakeLandingSpace", "mould-halls": "HollowLip"}
S = json.loads((HERE/"scenes.json").read_text(encoding="utf-8"))["scenes"]
WHERE = {f"{s['id']}--{v['name'].replace(' ', '-')}.jpg".replace("'", ""): (v.get("room") or s["id"]) for s in S for v in s["views"]}


def laid(w):
    f = HERE/"draft"/("outdoors/"+OUT[w] if w in OUT else "rooms/"+w)/"furnish.json"
    return {H[i]["name"].lower(): i for t in json.loads(f.read_text(encoding="utf-8"))["things"] for i in t.get("items", ())}


def hung(w):
    """The kit's own items that stand in a room, or by a scene."""
    if w in OUT:
        k = {"den-village": "den", "kite-hall": "kites", "shell-pits": "shell", "lake-tavern": "lake", "mould-halls": "mould"}[w]
        rows = [json.loads(x) for x in (HERE/"draft/refs.jsonl").read_text().splitlines()]
        return {r["item"] for r in rows if r.get("item") and r["section"].endswith("/"+k)}
    return {r["item"] for r in json.loads((HERE/"draft/rooms"/w/"room.json").read_text())["refs"] if r.get("item")}


F, L, K = "fixed", "laid", "kit"
JAR, WALLED, BASKET = "a store jar as high as a man's hip, bedded where it stands: too big to carry", "a jar walled in to its shoulders", "a store basket of the furniture's own table: it stands where it is and is opened"
# picture (part of its name, "" for any), words, kind, answer. The first that fits holds
R = [
    ("along-the-room|from-the-counter", r"on the bench", F, "the wood burner, and its embers in their dish"),
    ("from-the-counter", r"meat", L, "eelfin meat cooked"), ("from-the-counter|along-the-room", r"round woven dish|flat dish", L, "dish"),
    ("from-the-landing", r"bowl or lid", L, "hat"), ("from-the-landing", r"on the stool", F, "the stool's own woven seat"),
    ("the-kitchen", r"yellow discs", F, "dead leaves on the floor"),
    ("from-the-bank", r"on the big hut", F, "the clay foot of a smoke pipe, built into the roof"), ("from-the-bank", r"on the stump", F, "a clay pipe bedded in the turf to its rim"),
    ("kite-hall", r"at the foot of the poles|under the hanging cords", F, "a clay pipe bedded in the turf to its rim: a kite's line runs down it"),
    ("from-the-hollow-way", r"staff", F, "a pole of the door's own frame"),
    ("half-dome", r"hides", F, "a skin laced into its hoop and nailed to the wall"),
    ("lake-tavern--from-the-(back|door)", r"on the table|table by the plank", L, "crocodile pelt"), ("from-the-door", r"lower shelf", L, "swamp leviathan claws"), ("from-the-door", r"bone lying", L, "tusk"),
    ("from-the-back", r"under the table", L, "leather strips"), ("from-the-back", r"plant", L, "glazed pot"), ("from-the-(back|door)", r"candle", L, "candle"), ("from-the-(back|door)", r"small jug", L, "crock"), ("from-the-back", r"jug on the floor", F, JAR),
    ("", r"hide|pelt", F, "a skin laced into its frame"),
    ("den-village--(from-the-path|across)", r"hanging on the line", F, "paper charms knotted along a cord from post to post"), ("den-village--(from-the-path|across)", r"small items", L, "beaker"),
    ("the-school", r"upper rail", K, "fox-mask-0"), ("the-school", r"orange cloths", F, "strips of dyed cloth knotted to their pegs"), ("the-school", r"coil of rope", F, "a round seat of coiled straw, too big for a bag"),
    ("the-school", r"clay pots", L, "ink"), ("the-school", r"sticks", L, "pen"), ("the-school", r"scroll", L, "chart"),
    ("elders", r"cloth", F, "a strip of dyed cloth knotted to its peg"), ("elders", r"small items", L, "candle"),
    ("at-the-hearth", r"pouch", F, "a net with its floats, hung as gear"), ("at-the-hearth", r"bowls on the wall bench", K, "cushion-orange"), ("from-the-door", r"red bowl", K, "cushion-orange"),
    ("den-village--at-the-hearth", r"niches", L, "bowl"), ("den-village", r"jug", F, JAR),
    ("sleeping-holes", r"red item", L, "shell"), ("behind-the-fire", r"purple", L, "gem amethyst"),
    ("", r"round beds|heads of the beds|sleeping bed", F, "a bolster of straw sewn into the bed"),
    ("scholars", r"candle", L, "candle"), ("scholars", r"scroll", L, "certificate"), ("scholars", r"pots", L, "ink"),
    ("sickroom", r"bottle", L, "bottle"), ("the-kitchen", r"food items", L, "root"), ("the-kitchen", r"utensils", L, "ladle"), ("the-kitchen", r"jug", F, JAR),
    ("smugglers-door", r"net or bag", F, "part of the handcart"), ("smugglers-door|from-the-lake", r"coil", F, "the furniture table's rope coil: gear of the landing"),
    ("smugglers-pit", r"candle", L, "candle"), ("smugglers-pit", r"bowl", L, "moon sugar"), ("smugglers-pit", r"paper", L, "pen"),
    ("first-pit", r"green bottle", L, "bottle"), ("first-pit", r"grey-white", L, "bottle"),
    ("last-pit", r"scallop", F, "a wheel of folded paper pinned over each bed"),
    ("foxs-house", r"pillow", L, "shell"), ("foxs-house", r"on the round low table", L, "ladle"), ("foxs-house", r"utensil", L, "ladle"),
    ("", r"potsherd", F, "broken pieces of a jar, trodden into the floor: nothing whole is left"), ("", r"shells", F, "the bank's own shell, one slope of it"),
    ("", r"clay pots", F, WALLED), ("the-stores", r"jars", F, WALLED+", and beside them jars too big to carry"),
    ("", r"fungi", K, "mould-shelf-0"), ("from-the-(landing|lake)|a-boat|counter|along-the-room", r"garlic|gourd", K, "hung-gourd"), ("", r"eels|dried fish", K, "hung-eel"),
    ("", r"herbs on the walls|moss", F, "weed grown on wet stone"), ("dry-room", r"herbs", K, "hung-tuft"), ("", r"leaves hanging|herbs", K, "hung-fern"),
    ("", r"flowers|mushroom|cattails", F, "a plant that grows there: a row of plants.json, picked as the game's own"),
    ("", r"hoop|coil of rope", F, "rope hung from a peg, as gear"),
    ("mould", r"stones", F, "stones of the floor, half sunk"), ("mould", r"bones", F, "a giant's backbone and ribs, set in the hill"),
    ("mould", r"green bottles", L, "bottle"), ("mould", r"orange bowl", L, "mushroom"), ("mould--the-second", r"cup", L, "beaker"), ("mould--the-coast", r"bowl and cups", L, "bowl"), ("mould--the-dry", r"small items", L, "iron dagger"),
    ("mould-halls--the-second", r"cup", L, "beaker"), ("mould-halls--the-coast", r"bowl and cups", L, "bowl"), ("mould-halls--the-dry", r"small items", L, "iron dagger"),
    ("lake", r"bottle, candles|candle on", L, "candle"), ("lake", r"bottle", L, "bottle"), ("lake", r"bowl", L, "bowl"), ("lake", r"cup", L, "beaker"), ("lake", r"small items", L, "coin"),
    ("", r"jar", F, JAR), ("", r"basket|drum", F, BASKET),
]

if __name__ == "__main__":
    out, bad = [], []
    for x in Path(sys.argv[1]).read_text().splitlines():
        r = json.loads(x)
        w = WHERE[r["picture"]]
        row = dict(picture=r["picture"], where=w)
        if r.get("none"):
            out.append(dict(row, none=True))
            continue
        hit = next((q for q in R if re.search(q[0], r["picture"]) and re.search(q[1], r["thing"])), None)
        if hit is None:
            bad.append(f"no answer: {r}")
        elif hit[2] == F:
            out.append(dict(row, thing=r["thing"], fixed=hit[3]))
        elif hit[2] == L:
            i = laid(w).get(hit[3])
            bad += [] if i else [f"{w} lays no {hit[3]}: {r['picture']}: {r['thing']}"]
            out.append(dict(row, thing=r["thing"], item=i))
        else:
            i = "lilmothiit-den:"+hit[3]
            bad += [] if i in hung(w) else [f"{w} hangs no {hit[3]}: {r['picture']}: {r['thing']}"]
            out.append(dict(row, thing=r["thing"], item=i))
    print("\n".join(bad) or f"{len(out)} answers")
    if not bad:
        (HERE/"takeable.json").write_text("[\n"+",\n".join(json.dumps(q, ensure_ascii=False) for q in out)+"\n]\n", encoding="utf-8")
    sys.exit(bool(bad))
