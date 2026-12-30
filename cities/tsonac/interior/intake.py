"""python cities/tsonac/interior/intake.py SKYRIM_ARGONIA EXTERIOR_DRAFT [DRAFT]   Read the exported rooms with the mod's own code.

Runs the mod's `kit_intake` (models as statics, rooms as rows with their door pair) and `budgets kit` on the draft that export.py
wrote, with the door leaves from the exterior's own draft beside them, without touching the mod's files. Prints one line a room and every piece over Skyrim's limits; exits 1 on a fault.
"""
import json, os, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

WORK = Path(os.environ.get('TSONAC_WORK', '/home/user/work/tsonac'))


def main(repo, exterior, draft=WORK / 'draft'):
    repo, draft = Path(repo).resolve(), Path(draft).resolve()
    for f in Path(exterior).glob('Data/meshes/Argonia/Tsonac/ARGTsoLeaf*.nif'):
        shutil.copy2(f, draft / 'Data/meshes/Argonia/Tsonac' / f.name)
    tmp = Path(tempfile.mkdtemp(prefix='tsonac-intake-'))
    cost = subprocess.Popen([sys.executable, '-m', 'tools.kits.budgets', 'kit', str(draft / 'Data/meshes'), '--json', str(tmp / 'cost.json')], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    sys.path.insert(0, str(repo))
    from tools.places import kit_intake
    bad = 0
    table = {}
    (tmp / 'statics.json').write_text('{}')
    for room in sorted((draft / 'rooms').iterdir()):
        if not (room / 'room.json').exists():
            continue
        data = room / 'Data'
        if not data.exists():
            data.symlink_to(os.path.relpath(draft / 'Data', room))
        try:
            table = kit_intake.room_statics(room, 'tsonac', tmp / 'statics.json')
            rows, door = kit_intake.room_rows(room, 'tsonac', room.name, 'outside-door', 'tsonac', table)
            print(f'{room.name:18}', dict(Counter(r['kind'] for r in rows)), 'arrives', door['to_pos'])
        except (SystemExit, Exception) as e:
            bad += 1
            print(f'{room.name:18} NOT TAKEN IN: {type(e).__name__} {e}')
    print(len(table), 'models as statics')
    out = cost.communicate()[0]
    print(out[-3500:])
    return bool(bad or cost.returncode)


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
