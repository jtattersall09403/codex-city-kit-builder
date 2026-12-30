"""python cities/show-woven-floating/takeable.py LINES.jsonl     A reader's list of what they would put in their bag, each answered: the item that is there, or what holds it.
LINES: {"picture", "thing", "how"} a line. Writes takeable.json, which tools/loose.py check reads. A thing no rule answers stops it."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
S, K, B, L, R = "Skyrim.esm:", "King of the Murkmire.esp:", "Here There Be Monsters - Curse of Cipactli.esp:", "ArgonianLakeHouse.esl:", "_ResourcePack.esl:"
RULES = [                                                   # the first that fits; (words, how or None, item or fixed)
    (r"lily", None, "fixed", "a living leaf and flower on the water; where a place wants it picked, the held swamp pad is planted"),
    (r"crop|broad-leaved plants", None, "fixed", "growing plants: a place plants its own crop there, which is harvested as the game's is"),
    (r"scallop shells covering|set in the brown wall", None, "fixed", "set in the wall's clay"),
    (r"mask", None, "item", "woven-reed:face-0"),
    (r"written and painted pages", None, "fixed", "hides as large as an arm, pegged wet to their line; what can be read lies on the desk"),
    (r"fish(?! trap| net|ing)", "hangs", "item", "woven-reed:hung-split"),
    (r"herb", "hangs", "item", "woven-reed:hung-marshmerrow"),
    (r"ham|meat", "hangs", "item", "woven-reed:hung-haunch"),
    (r"strips of cloth or leather", "hangs", "item", "woven-reed:hung-strips"),
    (r"dried leaves or hides hung between", None, "item", "woven-reed:hung-split"),
    (r"dyed cloth|woven patterned cloth", None, "fixed", "washing and hangings tied to their line and wall, hung up as a net is"),
    (r"dried goods or charms|necklace|shells (strung|hung)|scallop shells strung|shells hung|small dried fish or shells", None, "fixed", "charms tied to their cords and hung under the roof to rattle"),
    (r"hides?.*(wall|frame|rail)|furs or dried hides|hide on the small|hide pinned|small hides", "hangs", "fixed", "pegged to the wall or laced to its frame with a dozen ties"),
    (r"hides?|papers and animal hide", None, "fixed", "the bed's own cover, tied at its foot; over the crates it is roped down"),
    (r"coils? of rope on the floor|coil of rope lying|rope basket", None, "fixed", "the held piece `rope coil`, which the game has as a container or a fitting"),
    (r"coil|cords|nets?|lines|hooks", None, "fixed", "gear hung up on its peg, as the owner allows of rope and nets"),
    (r"fish(ing)? trap|trap", None, "fixed", "an eel trap a metre high, wet and heavy"),
    (r"paddle|poles|spear", None, "fixed", "paddles and poles taller than a man, stood where they are kept"),
    (r"eggs|white bulbs|shell-like goods|cage basket|buckets of shellfish|basket or trap hung", None, "fixed", "a net or basket of live clams as heavy as a man can lift, hung wet"),
    (r"gourd|pot (slung|hung)|pots hung|hanging pots|small pot hanging|bucket hung", None, "fixed", "water gourds and pots tied to their peg, hung up as gear is; on the inn's sign it is the sign"),
    (r"iron pot with a spoon|cooking pots with handles", None, "fixed", "a cauldron as wide as two hands' span, full; on the store's bench it is the held one"),
    (r"book|sheet", None, "item", S+"01ACB9"),
    (r"roll of paper|rolled paper|roll of", None, "item", K+"0F26BF"),
    (r"scroll tubes|rolled (bolts|reed mats|rods)|rods", None, "fixed", "hides rolled for painting and bedrolls, a metre and more long, roped in threes"),
    (r"ink", None, "item", S+"04C3C6"),
    (r"candle", None, "item", S+"0B9BE0"),
    (r"bread|flat plate", None, "item", K+"005C43"),
    (r"knife|small dark tool", None, "item", S+"01397E"),
    (r"red discs|coloured gems|tokens", None, "item", S+"0EBA03"),
    (r"shellfish|scallop|white shells|round white", None, "item", S+"0EBA03"),
    (r"large bone|bone shards", None, "item", S+"03ADA4"),
    (r"sheaves of green", None, "item", S+"057F91"),
    (r"arrows or sticks|reeds or sticks|bundle of sticks|sticks or (reeds|tools)|loose sticks", None, "fixed", "reed: litter trodden into the mat, or a bundle of it standing in its tub"),
    (r"stoneware bottle|bottle", None, "item", S+"0F2012"),
    (r"(jugs?|pots?|jars?|bowl|basket)\b.*(on the (deck|ground|floor|central|round)|deck|foreground|hut door|crates|right corner|corner)", None, "fixed", "stores near half a metre high and full, too heavy to carry off; the lidded and tied ones are held containers, which are opened where they stand"),
    (r"(cups?|mugs?|dish|jug|bowls?|paint pots|small clay pots?|small clay jars|tokens)", None, "item", L+"00000B"),
    (r"jars?|pots?|sacks?|baskets?|grain|meal", None, "fixed", "stores near half a metre high and full; the lidded and tied ones are held containers, which are opened where they stand"),
]


def main(lines):
    views = {f"{s['id']}-{i+1}.jpg": v.get("room") or s["id"] for s in json.loads((HERE/"scenes.json").read_text())["scenes"] for i, v in enumerate(s["views"])}
    out, lost = [], []
    for l in Path(lines).read_text().splitlines():
        if not l.strip().startswith("{"):
            continue
        q = json.loads(l)
        row = dict(picture=q["picture"], where=views[q["picture"]])
        if q.get("none"):
            out.append(dict(row, none=True))
            continue
        for words, how, kind, says in RULES:
            if re.search(words, q["thing"], re.I) and how in (None, q.get("how")):
                out.append(dict(row, thing=q["thing"], **{kind: says}))
                break
        else:
            lost.append(q)
    if lost:
        raise SystemExit("\n".join(f"no answer for {q['picture']}: {q['thing']}" for q in lost))
    (HERE/"takeable.json").write_text("[\n"+",\n".join(json.dumps(r) for r in out)+"\n]\n")
    print(len(out), "rows,", sum("item" in r for r in out), "of them items")


if __name__ == "__main__":
    main(sys.argv[1])
