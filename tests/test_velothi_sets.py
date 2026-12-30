"""Draw from the actual kit without relying on a city build or external files."""
import json
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1] / "kits/velothi-stone"
sys.path.insert(0, str(KIT))
from vs_furnish import furnish, furnish_many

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


CITY = KIT.parents[1]/"cities/show-velothi"
DRAFT = CITY/"draft"


def test_every_complete_space_is_reusable():
    made = {p.parent.name for p in DRAFT.glob("*/*/furnish.json")}
    history = json.loads((CITY/"order.json").read_text())
    assert sorted(made) == sorted(SPACES) == sorted(r["space"] for r in history)


def test_scene_place_ids_and_return_routes():
    import re

    atlas = (KIT.parents[1]/"docs/identities/velothi/places.md").read_text()
    places = set(re.findall(r"^### .*?\(`([a-z0-9-]+)`\)", atlas, re.M))
    scenes = json.loads((CITY/"scenes.json").read_text())["scenes"]
    outside = json.loads((DRAFT/"interactions.json").read_text())
    pairs = {}
    for scene in scenes:
        assert set(scene["stands_for"]) <= places
        assert 6 <= len(scene["views"]) <= 8
        assert set(scene["rooms"]) == {v["room"] for v in scene["views"] if v.get("room")}
        for room in scene["rooms"]:
            record = json.loads((DRAFT/"rooms"/room/"room.json").read_text())
            for door in record["doors"]:
                pairs[door["partner"]] = (door["slot"], room)
    street = {d["slot"] for d in outside}
    for slot, (other, room) in pairs.items():
        if slot not in street:
            assert pairs[other][0] == slot and pairs[other][1] != room
    for door in outside:
        assert pairs[door["slot"]] == (door["partner"], door["building"])


def test_outdoor_flames_share_light_only_where_needed():
    import itertools
    import math
    fires = json.loads((DRAFT/"fires.json").read_text())
    for fire in fires:
        assert not fire.get("shadow")
        if not fire.get("light"):
            assert fire["why"]
    for a, b in itertools.combinations((f for f in fires if f["light"]), 2):
        assert math.dist(a["at"], b["at"]) >= 8.4*70, (a["id"], b["id"])


def test_published_groups_match_the_furnished_examples():
    import runpy
    source = runpy.run_path(str(CITY/"sets.py"))
    assert source["build"]() == json.loads((KIT/"furnish.json").read_text())


def test_farm_residents_and_breakfast():
    home = furnish("FarmHouse")
    loft = furnish("CalfShed", groups="watch")
    sleepers = [x["user"] for x in home["things"] + loft["things"] if x["role"] == "bed"]
    seats = [x["user"] for x in home["things"] if x.get("at") == "meal"]
    assert len(set(sleepers)) == 4
    assert sorted(seats) == sorted(sleepers)
    pot, = (x for x in home["things"] if x["role"] == "station")
    assert pot["on"] == "light-hearth"
    assert all(a <= b for a, b in zip(pot["size"][:2], pot["extent"][:2]))


def test_barn_floor_stays_clear():
    for row in furnish("StoneBarn", complete=True)["things"]:
        assert row["wall"] == "hung"
        assert row["side"] in ("n", "e", "s", "w")
        assert row["height"] > row["size"][2] / 2


@pytest.mark.parametrize("name", ["HighHome", "FarmHouse", "HarnessHall", "AshWalk"])
def test_hundred_arrangements(name):
    # Ignore differences of order. Show that we can select a hundred
    # different inventories even before placing them around the room.
    draws = {frozenset(row["id"] for row in plan["things"]) for plan in furnish_many(name, 100)}
    assert len(draws) == 100


def test_small_group_reports_repetition():
    with pytest.raises(ValueError, match="distinct selections"):
        furnish_many("StoneBarn", 2, groups="haul")
