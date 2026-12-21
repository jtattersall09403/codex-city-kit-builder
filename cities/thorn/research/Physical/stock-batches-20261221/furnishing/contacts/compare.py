"""Compact the three packed readbacks for inspection and verify probe identity."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
probe = hashlib.sha256((root / 'probe.py').read_bytes()).hexdigest()
for name in ('initial', 'second', 'third'):
    report = json.loads((root / f'{name}.json').read_bytes())
    if report['probe'] != probe:
        raise ValueError(f'{name} measured with a different probe')
    print(name, report['failures'])
    for level in ('0', '1'):
        rows = [item['levels'][level] for item in report['pieces'].values()]
        dock, canal, keep, hide, skid, grain = rows
        cord = [b for b in dock['bodies'] if 'cord' in b['materials']]
        gaps = [g for foot in grain['feet'] for g in foot['gapsMm']]
        cuts = [c for r in rows for c in r['contact']['cutEdges']]
        pins = [s for r in rows for s in r['socketResults'] if s['kind'] == 'wall-pin']
        print('level',level,'triangles',sum(r['triangles'] for r in rows),
              'shapes',sum(r['shapes'] for r in rows),
              'components',sum(len(r['bodies']) for r in rows),
              'pins',sum(s['pin'] for s in pins),'of',len(pins),
              'inverted hooks',len(keep['topology']['reversedClosed']),
              'rear cord mm',round(max(b['bounds'][1][1] for b in cord)*1000,4),
              'uncovered',sum(c['uncovered'] for c in cuts),'of',sum(c['samples'] for c in cuts),
              'lift',sum(g>0 for g in gaps),'of',len(gaps),
              'range mm',round(min(gaps),4),round(max(gaps),4))
    if name == 'third' and report['failures']:
        raise SystemExit(1)
