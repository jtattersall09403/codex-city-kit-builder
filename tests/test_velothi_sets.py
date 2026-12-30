"""Draw from the actual kit without relying on a city build or external files."""
import json
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1] / "kits/velothi-stone"
sys.path.insert(0, str(KIT))
from vs_furnish import furnish

SPACES = json.loads((KIT / "furnish.json").read_text())["spaces"]


@pytest.mark.parametrize("name", SPACES)
def test_draw_keeps_goods_with_support(name):
    source = SPACES[name]
    full = furnish(name, complete=True)
    assert sorted(x["id"] for x in full["things"]) == sorted(source["things"])
    for seed in range(6):
        plan = furnish(name, seed=seed)
        separate = [x for group in source["groups"]
                    for x in furnish(name, seed=seed, groups=group)["things"]]
        assert separate == plan["things"]
        ids = {x["id"] for x in separate}
        for row in separate:
            if "on" in row:
                assert row["on"] in ids or min(row["extent"]) > 0
            if "at" in row:
                assert row["at"] in ids
            for item in row.get("items", []):
                assert item in plan["items"]


def test_navigator_keeps_bowls_with_horn():
    plan = furnish("SecondTomb", groups="navigator")
    assert [x["on"] for x in plan["things"] if "on" in x] == ["port", "horn", "starboard"]
