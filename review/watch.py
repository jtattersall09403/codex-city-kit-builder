"""Re-read current goal criteria on every change. Does not create threads or bypass a suspended host."""
from pathlib import Path
import time,sys,subprocess
r=Path(__file__).resolve().parents[1];stamp=0
while True:
 newest=max(p.stat().st_mtime_ns for name in ('src','plans','atlas','survey','materials','Data','Review','skills','ProjectDraft') for p in (r/name).rglob('*') if p.is_file() and p.name!='status.json' and '__pycache__' not in p.parts)
 if newest!=stamp:
  stamp=newest
  code=subprocess.run([sys.executable,'src/goal.py'],cwd=r).returncode
  if code==0:break
 time.sleep(30)
