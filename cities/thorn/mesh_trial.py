"""Emit isolated clean diagnostic scopes with the workshop writer. No game writes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys


def build(site, root, writer, workers):
    if not __debug__:
        raise RuntimeError('Enable export assertions')
    # export.py reads the atlas via cwd and caches its model and mesh streams.
    # Use a fresh interpreter and a private folder for every scope.
    root.mkdir(parents=True,exist_ok=False)
    atlas=site/'atlas'
    jobs=[('Exterior',atlas)]+[(p.parent.name,p) for p in sorted((atlas/'rooms').glob('*/atlas'))]
    def emit(pair):
        name,folder=pair
        dest=root/name
        dest.mkdir()
        (dest/'survey').mkdir()
        (dest/'Review').mkdir()
        (dest/'atlas').symlink_to(folder,target_is_directory=True)
        env=dict(os.environ,SOILING='0',NIF_WRITER=str(writer),KIT_PROFILE='game')
        for key in ('MESH_OUT','SOIL_PLAN','PYTHONOPTIMIZE'):
            env.pop(key,None)
        with (dest/'export.log').open('w') as log:
            subprocess.run([sys.executable,str(site/'src/export.py'),'--namespace',
                            'thorn-'+name],env=env,cwd=dest,
                           stdout=log,stderr=subprocess.STDOUT,check=True)
        print(name,flush=True)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(emit,jobs))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path)
    parser.add_argument('root',type=Path)
    parser.add_argument('writer',type=Path)
    parser.add_argument('--jobs',type=int,default=2)
    args=parser.parse_args()
    build(args.site.resolve(strict=True),args.root.resolve(),args.writer.resolve(strict=True),args.jobs)
