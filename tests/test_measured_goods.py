"""The selected loose inventory and the full set of measured loose items."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
import furnished


def test_check_uses_only_loose_measurements():
    items = ["Skyrim.esm:0139A6", "Skyrim.esm:109112", "Skyrim.esm:01ACB9"]
    room = {"things": [{"piece": "table"}, {"role": "goods", "id": "papers", "items": items}]}
    assert not furnished.bare(room)
    # The caller's explicit inventory is still authoritative.
    assert len(furnished.bare(room, known={items[0]})) == 2
    for bad in ("Valenwood.esp:0C63EF", "Dragonborn.esm:03B011", "absent"):
        items.append(bad)
        assert len(furnished.bare(room)) == 1
        items.pop()
