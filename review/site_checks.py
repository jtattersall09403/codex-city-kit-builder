"""Run every generic check a compiled site holds data for. Record each skip with its reason.

    python src/site_checks.py SITE [--out SITE/Review/checks.json]

tools/city.py new-site runs it on the new folder after the pack check. Each check runs in the site
folder with the scripts beside this one. A check runs only when every file it needs exists; otherwise
the report names the missing file. Exits non-zero when a check that ran failed. A site without a
fleet, arena, curtain or open-yard plan therefore reports those checks as skipped, never as passed.
"""
from pathlib import Path
import argparse,json,subprocess,sys
HERE=Path(__file__).resolve().parent
# name, files the check needs (relative to the site), arguments after the script
CHECKS=[
 ('door_pairs',['rooms/index.json','atlas/city.json'],['door_pairs.py','rooms','--out','Review/door-pairs.json','--strict']),
 ('route_walk',['survey/outbound.json','atlas/city.json'],['route_walk.py','--out','Review/route-walk.json']),
 ('seat_reach',['plans/arena.json','survey/district.json'],['seat_reach.py','--strict']),
 ('curtain_gap',['plans/curtain.json','survey/district.json'],['curtain_gap.py','.','--out','Review/curtain-gap']),
 ('open_band',['plans/open-yards.json','survey/district.json'],['open_band.py']),
 ('moorings',['survey/fleet.json','survey/catalogue.json'],['moorings.py','--strict']),
 # new-site writes its rooms beside atlas, not inside it (kits/core/settlement.py).
 ('vesselfit',['survey/fleet.json','survey/catalogue.json','rooms/index.json'],['vesselfit.py','--rooms','rooms','--strict']),
]

def plan(site):
 """[(name, argv or None, missing files)] for one site folder."""
 out=[]
 for name,needs,argv in CHECKS:
  missing=[n for n in needs if not (Path(site)/n).exists()]
  out.append((name,None if missing else argv,missing))
 return out

def run(site,out=None):
 site=Path(site);report={}
 for name,argv,missing in plan(site):
  if argv is None:
   report[name]=dict(status='skipped',missing=missing);print('skip',name+': no',', '.join(missing),flush=True);continue
  print('+',name,flush=True)
  code=subprocess.run([sys.executable,str(HERE/argv[0]),*argv[1:]],cwd=site).returncode
  report[name]=dict(status='passed' if code==0 else 'failed',exit=code)
 (Path(out) if out else site/'Review/checks.json').write_text(json.dumps(report,indent=1)+'\n')
 return report

if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__.split('\n')[0])
 cli.add_argument('site',type=Path);cli.add_argument('--out',type=Path)
 a=cli.parse_args();r=run(a.site,a.out)
 bad=[k for k,v in r.items() if v['status']=='failed']
 if bad:raise SystemExit('failed: '+', '.join(bad))
