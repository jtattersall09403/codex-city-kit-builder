"""The register of kits: whole, and able to see a copy, a borrowed piece and a missing row in code it has never met."""
import importlib.util
import sys
from pathlib import Path
# Loaded by path under its own name: targets/skyrim-argonia has a register.py too, and other tests import that one.
_at = importlib.util.spec_from_file_location('kits_register', Path(__file__).resolve().parents[1] / 'tools/register.py')
R = importlib.util.module_from_spec(_at)
sys.modules['kits_register'] = R
_at.loader.exec_module(R)

ROW = dict(kind='city', state='in work', look='x', by='x', updated='2026-12-23', own=['its tower'], lends=['its walls, for towns like it'], score={'is': 96, 'at': '2026-12-26', 'from': 'its place'})
A = ROW | dict(id='a', name='A', folders=['cities/a'])
B = ROW | dict(id='b', name='B', folders=['cities/b'], family=['fam'])
FAM = ROW | dict(id='fam', name='Fam', kind='family', folders=['kits/fam'], parts=['kits/fam/shared'])


def faults(files, rows=(A, B, FAM)):
    t = R.Tree(files=files)
    return R.faults(list(rows), [(k, R.Look(k, rows, t)) for k in rows])


def test_the_register_itself_is_whole():
    kits = R.load()
    assert R.faults(kits, []) == []
    assert len(kits) >= 29 and {k['kind'] for k in kits} == set(R.KINDS)
    assert all((R.ROOT / 'docs' / k['picture']).exists() for k in kits if k.get('picture'))


def test_a_copy_of_shared_code_fails_and_using_it_does_not():
    own = {'cities/a/m.py': 'class Mesh:\n    pass\n', 'cities/a/w.py': "def write(p):\n    return b'DDS '\n", 'cities/a/n.py': '"""Writes a Gamebryo File Format."""\n'}
    got = faults(own)
    assert [g for g, _ in got] == ['a', 'a'] and 'lite/mesh.py' in got[0][1] + got[1][1]
    assert not faults({'cities/a/m.py': 'from lite.mesh import Mesh\nfrom lite import dds\ndds.pack(1)\n'})
    owed = A | dict(owed=[dict(what='mesh', file='cities/a/m.py', why='x')])
    assert [g for g in faults({'cities/a/m.py': own['cities/a/m.py']}, (owed, B, FAM))] == []
    assert 'no longer' in faults({'cities/a/m.py': 'x = 1\n'}, (owed, B, FAM))[0][1]      # a cured copy comes off the list


def test_another_kits_own_piece_fails_and_a_family_part_does_not():
    base = {'cities/a/crane.py': 'def crane():\n    pass\n', 'kits/fam/shared.py': '', 'kits/fam/keep.py': ''}
    kind, said = faults(base | {'cities/b/quay.py': 'import crane\n'})[0]
    assert kind == 'e' and said.startswith("b: cities/b/quay.py uses cities/a/crane.py, which is a's own")
    lent = A | dict(parts=['cities/a/crane.py'])                  # a city lends a part to a place outside its family
    assert not faults(base | {'cities/b/quay.py': 'import crane\n'}, (lent, B, FAM))
    assert not faults(base | {'cities/b/quay.py': 'import shared\n'})
    assert faults(base | {'cities/b/quay.py': 'import keep\n'})[0][0] == 'e'
    assert not faults(base | {'cities/b/quay.py': 'import crane\n', 'cities/b/crane.py': ''})       # its own file of that name


def test_a_hist_tree_and_an_empty_row_fail():
    assert faults({'cities/a/hist_tree.py': ''})[0][0] == 'f'
    assert any('cost' in s for _, s in R.faults([A | dict(state='exported')], []))
    assert any('own' in s for _, s in R.faults([{k: v for k, v in A.items() if k != 'own'}], []))


def test_a_city_says_what_it_lends_to_other_places():
    assert R.faults([A], []) == []
    assert [g for g, _ in R.faults([A | dict(lends=[])], [])] == ['d']


def test_a_kit_that_is_built_says_how_good_it_is():
    bare = {f: v for f, v in A.items() if f != 'score'}
    assert [g for g, _ in R.faults([bare], [])] == ['score'] and R.faults([bare | dict(state='planned')], []) == []


def test_uptake_and_page_say_what_is_used_and_what_is_not():
    t = R.Tree(files={'cities/a/s.py': 'from sheets import wood\nw = wood.timber(1)\ndef plaster(n):\n    pass\n'})
    l = R.Look(A, [A], t)
    assert l.takes('sheets') == {'wood': {'timber'}}
    assert [j for _, j, _, _ in R.uptake(l)] == ['plaster']
    assert '| A | none | none | wood | none | plaster (1) |' in R.page([A], [(A, l, 'x')])


def test_places_follow_the_designs():
    k = [FAM | dict(places=['old', 'gone'])]
    R.set_places(k, [dict(place_id='gone', method='kit', kit='other'), dict(place_id='new', method='kit', kit='fam (the fort set), other')])
    assert k[0]['places'] == ['new', 'old']


def test_target_module_can_share_a_name_with_city_code():
    files = {'cities/a/make.py': 'import export',
             'cities/b/export.py': 'def other(): pass'}
    assert R.where(R.Tree(files=files), 'export', 'cities/a/make.py') == 'cities/b/export.py'
    files['targets/example/export.py'] = 'def bake(): pass'
    tree = R.Tree(files=files)
    assert R.where(tree, 'export', 'cities/a/make.py') is None
    assert R.where(tree, 'export', 'cities/b/make.py') == 'cities/b/export.py'
