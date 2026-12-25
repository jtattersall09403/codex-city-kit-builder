"""Historical registration and local shape helpers for isolated regression tests."""
import hashlib
import json
from pathlib import Path
import shapely as sh
from shapely.affinity import rotate, translate

def load(path):
    return json.loads(Path(path).read_bytes())


def routes(plan,source):
    # Keep the original wet endpoint on the survey. Stop paving at the dry landing.
    return dict(plan['roads'],Coldbrine=[3,source['road335'][3:44]])


def footprint(b):
    w,d=b['w']*1.6,b['d']*1.6
    edge=1.04 if b["style"]=="reed" else .96
    porch=2.30 if b['style'] in ('palace','temple','dres') else edge
    q=sh.box(-w-edge,-d-porch,w+edge,d+edge)
    if b['id'] in ('GuildGranary','Ulvarys'):
        q=q.union(sh.box(-4.37,d,4.37,d+2.30))
    return translate(rotate(q,b['a'],
                            origin=(0,0),use_radians=True),b['x'],b['y'])


def registration(root):
    """Keep the surveyed geometry, registration and source inputs together."""
    def digest(path):
        with path.open('rb') as stream:
            return hashlib.file_digest(stream,'sha256').hexdigest()
    paths=[root/key for key in ('survey/plan.json','survey/roads.json',
           'survey/terrain/coast.json','survey/terrain/source.json','survey/terrain/trial.json',
           'survey/terrain/grading.py','materials/index.json','Review/grade.json',
           'atlas/city.json','atlas/city0.bin','atlas/city1.bin')]
    # Include the actual site and both libraries. Camera-only work does not
    # invalidate geometry. Additional studies are independently versioned.
    for name,origin in sorted(load(root/'sources.json').items()):
        if name.endswith('.py') and (origin.startswith(('kits/core/','kits/blackwood/','kits/materials/','kits/thornmarsh/'))
                or name in ('thorn_site.py','precinct.py')) and name not in ('thorn_walks.py','thorn_lens.py','thorn_study.py'):
            paths.append(root/'src'/name)
    return {str(q.relative_to(root)):digest(q) for q in paths}


def verify_survey(root):
    old=load(root/'Review/registration.json')
    current=registration(root)
    stale=[k for k in sorted(set(old)|set(current)) if old.get(k)!=current.get(k)]
    if stale:raise ValueError('Rebuild survey. Changed inputs or packing',stale)


if __name__=='__main__':
    raise SystemExit('The compact city was retired. Run tools/city.py --site thorn plan.')
