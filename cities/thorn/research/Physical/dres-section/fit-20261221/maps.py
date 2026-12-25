"""Diagnostic colour and normal maps only. No production texture or cut acceptance."""
from pathlib import Path
import os, shutil, subprocess, sys

source = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=False)
shutil.copytree(source/'src', out/'src')
shutil.copytree(source/'plans', out/'plans')
(out/'materials').mkdir()
(out/'atlas').mkdir()
shutil.copyfile('kits/materials/scales.json', out/'materials/index.json')
for name in ('surface_core', 'material_cuts', 'heartwood'):
    p = out/'src'/(name+'.py')
    text = p.read_text().replace('(2048,4096)', '(512,2048,4096)')
    if name == 'surface_core':
        text = ''.join(line for line in text.splitlines(True) if '.save(\'atlas/' not in line)
        signature = 'def out(k,rgb,h,tint,scale=2,spec=34,color=None):'
        text = text.replace(signature, signature+'\n if Path("materials/"+k+".png").exists(): return')
    p.write_text(text)
for recipe in ('exposure', 'glazier', 'kiln', 'heartwood', 'ancient'):
    subprocess.run([sys.executable,'src/'+recipe+'.py'],cwd=out,
                   env=dict(os.environ, SIZE='512'), check=True)
