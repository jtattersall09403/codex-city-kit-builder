"""Check the preview actually finds room for each bundle, including built tops."""
import json
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
sys.path.insert(0, str(here.parents[1]/"viewer/explorer"))
import props
from viewer.explorer import goods


class Count:
    def add(self, key, shapes, transform):
        self.n += 1


def main():
    shop = props.Shop("dun")
    counter = Count()
    wrong = []
    for f in sorted((here/"draft").glob("*/*/furnish.json")):
        room = json.loads(f.with_name("room.json").read_text())
        tops = {q["id"]: q for q in room.get("reserves", [])}
        rows = json.loads(f.read_text())["things"]
        stood = {q["id"]: (q, np.eye(4)) for q in rows if q.get("piece") and q.get("pose")}
        total = 0
        for q in rows:
            if q["role"] != "goods" or q.get("amount") == "none":
                continue
            counter.n = 0
            goods.lay(shop, counter, [q], stood, tops, np.eye(4), wrong, f.parent.name)
            if not counter.n:
                wrong.append(f"{f.parent.name}: no room for {q['id']}")
            total += counter.n
        print(f.parent.name, total)
    if wrong:
        raise SystemExit("\n".join(wrong))


if __name__ == "__main__":
    main()
