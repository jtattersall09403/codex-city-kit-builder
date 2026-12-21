"""Plan and receipt fixtures. No asset files or game session needed."""
import json
import unittest
if __package__:
    from . import check_container_stock as stock
else:
    import check_container_stock as stock


class Containers(unittest.TestCase):
    def setUp(self):
        doc = json.loads((stock.ROOT / "cities/thorn/items.json").read_text())
        obj = {t["id"]: t for t in doc["spaces"][stock.ROOM]["things"]}
        bases = ["Example.esm:000011", "Example.esm:000012"]
        refs = ["LAYD6BD55A73FPLACE", "LAY24F1288C8CPLACE"]
        binds = [dict(obj[k], ref=refs[i]) for i, k in enumerate(("letters", "gold"))]
        self.receipt = dict(source=stock.digest(doc), place="thorn",
                            spaces=[dict(space=stock.ROOM, ops=[], bindings=binds)],
                            assets=dict(correspondence=dict(base=bases[0]), cash=dict(base=bases[1])))
        self.owner, self.books = "Example.esp:000024", ["Story.esp:000033", "Story.esp:000034"]
        self.rows, self.copies = [], []
        for i in range(2):
            fk, base = f"Example.esp:00000{i+1}", f"Example.esp:00001{i+1}"
            self.rows.append(dict(id=refs[i], space=stock.ROOM, kind="container", fk=fk,
                                  base=base, stock_base_from=bases[i], owner=self.owner))
            items = ([dict(item=x, count=1) for x in self.books] if i == 0
                     else [dict(item=stock.GOLD, count=400)])
            self.copies.append(dict(fk=base, ref=fk, row=True, items=items, **{"from": bases[i]}))
        self.plan = dict(place_id="thorn", refs=self.rows, stock=dict(containers=self.copies))

    def check(self):
        targets = stock.handoff(self.receipt)
        stock.audit(targets, self.plan, self.owner, self.books)
        return targets

    def test_rerun_no_edits(self):
        self.assertEqual(self.check()["gold"]["contents"], {stock.GOLD: 400})

    def test_failures(self):
        cases = [
            lambda: self.receipt.update(source="stale"),
            lambda: self.receipt["spaces"][0]["bindings"].pop(),
            lambda: self.receipt["spaces"][0]["bindings"][1].update(ref="wrong"),
            lambda: self.plan.update(stock=None),
            lambda: self.rows[1].update(owner=None),
            lambda: self.rows[0].update(disabled=True),
            lambda: self.rows[1].update(base=self.rows[0]["base"]),
            lambda: self.rows.append(dict(self.rows[0], id="duplicate")),
            lambda: self.copies[0].update(row=False),
            lambda: self.copies[0].update({"from": "changed"}),
            lambda: self.copies[0]["items"].pop(),
            lambda: self.copies[0]["items"].append(dict(item=stock.GOLD, count=1)),
            lambda: self.copies[1]["items"].append(dict(item=stock.GOLD, count=400)),
            lambda: self.copies[1]["items"][0].update(count=399),
            lambda: self.books.clear(),
        ]
        for i, mutate in enumerate(cases):
            with self.subTest(i=i):
                self.setUp()
                mutate()
                with self.assertRaises(ValueError):
                    self.check()


if __name__ == "__main__":
    unittest.main()
