"""Check the reconstructed window survey, retaining every emission hold."""
import json
from pathlib import Path
import sys
import daylight

base = Path(sys.argv[1])
record = daylight.generate(base/'band/atlas',base/'stock')
assert record['totals']==dict(rooms=1,openings=4,states={'paired':4})
rows = record['rooms']['HomeThorn_Canal25']['openings']
for row in rows:
    candidate, = row['exteriorCandidates']
    assert row['pane']['material']==candidate['material']=='amber'
    assert not row['emit'] and abs(row['standOffM']-.213)<.001
    assert candidate['offAxisM']<.001 and abs(candidate['depthM'])<.001
print(json.dumps(record,indent=1))
