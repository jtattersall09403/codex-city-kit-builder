"""A sheet is painted again only when its rows, the sheets it is drawn from or its code changed."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import paint_sheets as P


def test_a_sheet_is_left_until_something_it_is_made_of_changes(tmp_path):
    rows = {'oak': np.ones((3, 8), 'f4')}
    (tmp_path/'oak.png').write_bytes(b'a'); (tmp_path/'rooftile.png').write_bytes(b'x')

    def ask(r=rows, painter=P.rooftile):
        return P.same(tmp_path, 'rooftile', r, P, painter)
    assert not ask()                                                       # never painted by this rule
    (tmp_path/'rooftile.painted').write_text(P.KEYS['rooftile'])
    assert ask()
    assert not ask({'oak': rows['oak']*2})
    assert not ask(painter=P.thatch)
    (tmp_path/'oak_n.png').write_bytes(b'b')
    assert not ask()
    (tmp_path/'oak_n.png').unlink(); (tmp_path/'rooftile.png').unlink()
    assert not ask()                                                       # its key is there and the sheet is not
