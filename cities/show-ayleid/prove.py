"""Run the shared checks on one complete export, isolated from inherited draft rooms.

    python cities/show-ayleid/prove.py theatre

Include every scene in refs.jsonl, even when checking only one new room. For
the full handover run the repository-wide commands directly on draft as well.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import ground
import record
from lite import cost, fire, plants, walked


def verify(root, names):
    rooms = {record.ROOMS[n] for n in names}
    for table, field, expected in [('refs.jsonl', 'section', set(names)),
                                    ('rooms/placements.jsonl', 'section', rooms)]:
        sections = {json.loads(line)[field] for line in (root/table).read_text().splitlines()}
        if sections != expected:
            raise ValueError(f"{table}: found {sections}, expected {expected}")
    with TemporaryDirectory() as folder:
        stage = Path(folder)/'draft'
        (stage/'rooms').mkdir(parents=True)
        for f in root.iterdir():
            if f.is_file() or f.name == 'Data':
                (stage/f.name).symlink_to(f)
        for f in (root/'rooms').iterdir():
            if f.is_file() or f.name in rooms:
                (stage/'rooms'/f.name).symlink_to(f)
        for room in rooms:
            if not (stage/'rooms'/room/'room.json').is_file():
                raise FileNotFoundError(room)
        faults = cost.faults('show-ayleid', stage)
        for check in (fire.export, plants.export):
            for space, problems in check(stage):
                faults.extend(f"{space}: {q}" for q in problems)
        for name, rows, starts, missing in [('outside', *walked.exported(stage)), *walked.rooms(stage)]:
            if missing:
                faults.append(f"{name}: missing {sorted(missing)}")
            if walked._told(name+' ', rows, starts):
                faults.append(f"{name}: walk needs attention")
        if faults:
            raise SystemExit('\n'.join(faults))
        print('Checked costs, emitters, plants and exported walks for', ', '.join(names))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenes", nargs="+", choices=ground.AT)
    parser.add_argument("--build", action="store_true",
                        help="build only the named scenes in their own draft before checking")
    args = parser.parse_args()
    source = ground.HERE/'draft'
    if args.build:
        import export_ay
        target = ground.HERE.parents[1]/'work'/'scratch'/'ayleid-trial'/'draft'
        # Keep the DDS cache for the next iteration. Room records are read-only links.
        rooms = target/'rooms'
        rooms.mkdir(parents=True, exist_ok=True)
        for path in rooms.iterdir():
            if path.is_symlink() and path.is_dir():
                path.unlink()
        for scene in args.scenes:
            name = record.ROOMS[scene]
            (rooms/name).symlink_to(source/'rooms'/name, target_is_directory=True)
        export_ay.build(target, args.scenes)
        verify(target, args.scenes)
    else:
        verify(source, args.scenes)
