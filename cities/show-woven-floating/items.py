"""The loose things of the show, by the lots they lie in: ids of kits/core/furnish/held.json. Nothing here is modelled."""
import json

from stock import ROOT

L, K, S, B, R = "ArgonianLakeHouse.esl:", "King of the Murkmire.esp:", "Skyrim.esm:", "Here There Be Monsters - Curse of Cipactli.esp:", "_ResourcePack.esl:"
DISH, BEAKER, BOWL = L+"000009", L+"00000B", L+"00000C"
ITEMS = dict(
    fish=[K+"08EAE5", B+"85C5A2", S+"01397E", L+"00000C", S+"0EBA03"],
    elder=[S+"0DABA9", BEAKER, B+"0B8A8C"],
    darts=[S+"0F2014", S+"0F2012", K+"0A3262", S+"106E18", "Journey to Baan Malur.esp:0A91A4"],
    cord=[K+"080CB0", S+"0319E3", S+"06BC04", S+"03AD68"],
    bowls=[BOWL, DISH, BEAKER, S+"0B9BDC"],
    dry=[K+"005C43", S+"106E1A", K+"0A3261", K+"005C40"],
    stores=[S+"012FE9", S+"012FE8", R+"000118", S+"0B9BD4", R+"00011A"],
    supper=["Journey to Baan Malur.esp:1E4816", B+"85C5A4", BEAKER, DISH, K+"005C43"],
    home=[K+"19DFC9", K+"098ECC", S+"0B9BE0", K+"0B7A9B"],
    books=[S+"01ACB9", S+"04C3C6", S+"04C3C8", K+"0F26BF", S+"0B9BE0"],
    volumes=[S+"01ACB9", K+"0F26BF"],
    charts=[K+"0F26BF", K+"0F26C3", S+"01ACB9"],
    scholar=[S+"0B9BE0", S+"04C3C6", S+"04C3C8", S+"01ACB9", BEAKER],
    curios=[K+"0B7A9B", K+"0F7AE8", B+"0B8A8C", S+"0319E4", K+"0A3268"],
    meat=[B+"43AECC", K+"000867", S+"01397E", B+"36F368"],
    hunt=[S+"03AD68", S+"06BC02", S+"06BC04", K+"000867", S+"01397E"],
    hides=[K+"000A09", B+"440022", B+"440020", "Journey to Baan Malur.esp:019D0C"],
    salve=[S+"057F91", K+"0A3261", S+"0F2013", "Journey to Baan Malur.esp:0A91A4", B+"70CFB5"],
    inn=[BEAKER, S+"0C5348", BOWL, K+"005C43", B+"36F36A"],
    smuggled=[S+"0F2013", S+"0B9BD2", S+"04C3C6", S+"063B45"],
    pearl=[S+"0EBA03", K+"0B7A9B", BOWL, B+"0FA8E5", S+"01397E"],
    trade=[S+"0F2012", K+"0A3262", S+"01397E", S+"0B9BE0", B+"64C0F6"],
)
_H = json.loads((ROOT/"kits/core/furnish/held.json").read_text())["things"]
bad = [i for v in ITEMS.values() for i in v if i not in _H]
if bad:
    raise SystemExit(f"not held: {bad}")
