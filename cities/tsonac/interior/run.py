"""python cities/tsonac/interior/run.py look [Room[/view]...] [--fast]   Paint what is stale, lay the rooms and render them."""
import argparse, sys, time
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / 'kits/core'), str(HERE.parents[1])]
WORK = ROOT.parent / 'work/tsonac'


def main():
    a = argparse.ArgumentParser()
    a.add_argument('what', choices=['look', 'cost', 'prove'])
    a.add_argument('rooms', nargs='*')
    a.add_argument('--fast', action='store_true')
    a.add_argument('--first', action='store_true')
    a.add_argument('--one', action='store_true')
    a.add_argument('--bare', action='store_true')
    a.add_argument('--exposure', type=float, default=0.)
    o = a.parse_args()
    from interior.rooms import ROOMS
    pick = [r.split('/') for r in o.rooms] or [[k] for k in ROOMS]
    if o.what != 'look' and len(pick) > 1 and not o.one:                 # several rooms are worked side by side
        import subprocess
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(4) as ex:
            for q in ex.map(lambda k: subprocess.run([sys.executable, str(HERE), o.what, *k, '--one'], capture_output=True, text=True), [[p[0] for p in pick[i::4]] or ['-'] for i in range(4)] if len(pick) > 4 else [[p[0]] for p in pick]):
                print(q.stdout + q.stderr[-1500:], end='')
        return
    for name, *view in pick:
        t = time.time()
        try:
            r = ROOMS[name.removesuffix('+other')]()
            if name.endswith('+other'):                    # the room in its other state, e.g. Xanmeer+other/cut
                r.items = [i for i in r.items if i[0].split('-')[0] not in r.other['gone']] + r.other['put']
        except (ValueError, KeyError) as e:
            print(name, 'NOT LAID', type(e).__name__, e)
            continue
        print(name, r.cost(), flush=True)
        if o.what == 'prove':
            from roomcell.prove import lights, prove
            from roomcell.prove import standards
            f, R = standards(r)
            print('   ', len(lights(r)[0]), 'lights, most at one spot', lights(r)[1], '|', '; '.join(prove(r)) or 'walks')
            print('    furnishing:', '; '.join(f) or 'meets the page')
        if o.what == 'look':
            from roomcell.look import Look
            s = Look(WORK / 'tex', (720, 405) if o.fast else (1280, 720), 12 if o.fast else 24)
            s.room(r)
            from interior import export, furnish, needs, standins
            if name in furnish.ROOMS and not o.bare:       # its furniture and loose things, in plain stand-ins
                rec = export.record(name, r, [], {})
                needs.mark(name, rec)
                f, _, laid, _ = furnish.furnish(name, r, rec)
                s.piece(standins.loose(standins.furniture(laid, rec), f['things'], laid, rec))
            (WORK / 'shots').mkdir(parents=True, exist_ok=True)
            for v, (e, aim, lens) in r.meta['views'].items():
                if view and v not in view or o.first and v != list(r.meta['views'])[-1 if r.above else 0]:
                    continue
                s.shoot(WORK / 'shots' / f'{name}-{v}.jpg', e, aim, lens, o.exposure)
        print(name, round(time.time() - t, 1), 's', flush=True)


if __name__ == '__main__':
    main()
