"""Thorn's signs and banners are the game's own, each by the door of the trade or the faction it stands for."""
import json
import unittest
from pathlib import Path
SITE = Path(__file__).resolve().parents[1]/'cities/thorn'


class Signs(unittest.TestCase):
    def setUp(self): self.rows = [r for r in json.loads((SITE/'draft/reservations.json').read_text()) if r['role'] in ('sign', 'banner')]

    def test_each_trade_has_its_sign(self): self.assertEqual(sorted(r['trade'] for r in self.rows if r['role'] == 'sign'), ['alchemist', 'general trader', 'hunter', 'inn', 'smith', 'spell seller'])

    def test_a_banner_is_a_factions(self):
        """No town has a mark of its own: only the two houses the authority page allows."""
        self.assertEqual({r['owner'] for r in self.rows if r['role'] == 'banner'}, {'Archwardens', 'House Cardruhn'})
        self.assertEqual(sum(r['owner'] == 'Archwardens' for r in self.rows if r['role'] == 'banner'), 5)

    def test_the_quiet_house_has_none(self): self.assertFalse([r for r in self.rows if r.get('door', '').startswith('TwoLanterns')])


if __name__ == '__main__': unittest.main()
