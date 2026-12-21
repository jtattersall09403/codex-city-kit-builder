"""Same lens, same room lighting, near/mid + clay/finished views.
Blender is the existing workshop room renderer. Mid alias points to exact
mid atlas byte stream; no geometric reconstruction or substitute scene.
"""
import sys, json, hashlib
from pathlib import Path
from types import SimpleNamespace
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/"src"))
import roomview,film
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(root,out,selected=None):
    out.mkdir(parents=True,exist_ok=True)
    receipt=json.loads((out/"views.json").read_text()) if (out/"views.json").exists() else {}
    args=SimpleNamespace(spp=20,res=800,clay=False,graze=None,raw=True)
    for host in ['HomeThorn_Ulvarys','HomeThorn_Riana']:
        folder=root/host;room=json.loads((folder/'room.json').read_text())
        for level in (0,1):
            if host.endswith('Riana') and level:continue
            if selected and (host,level)!=selected[:2]:continue
            a=folder/'atlas';target=folder
            if level:
                target=out/(host+'-mid');mid=target/'atlas';mid.mkdir(parents=True,exist_ok=True)
                d=json.loads((a/'city.json').read_text())
                for p in d['pieces'].values():p['0']=p['1']
                (mid/'city.json').write_text(json.dumps(d,indent=1))
                if not (mid/'city0.bin').exists():(mid/'city0.bin').symlink_to((a/'city1.bin').resolve())
            for grey in (False,True):
                if selected and len(selected)>2 and int(grey)!=selected[2]:continue
                args.clay=grey
                s=roomview.scene_for(target,room,args)
                cam=s.camera
                for name in ([selected[3]] if selected and len(selected)>3 else ['LedgerShelf','ShelfJoints'] if host.endswith('Ulvarys') and not level else ['LedgerShelf']):
                    eye,aim,lens=room['views'][name]
                    cam.location=eye;cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
                    cam.data.lens=lens
                    f=out/(host.split('_')[1]+'-'+name+('-mid' if level else '')+('-grey' if grey else '')+'.jpg')
                    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.filepath=str(f.resolve())
                    bpy.ops.render.render(write_still=True)
                    receipt[f.name]=dict(camera=room['views'][name],sceneRevision=room['revision'],atlasSHA256=sha(a/('city'+str(level)+'.bin')),sceneSHA256=sha(a/'city.json'),lights=room['lights'],level=level,grey=grey,scene=s.render.engine,resolution=[args.res,args.res*3//4],exposure=s.view_settings.exposure,image=sha(f))
                    (out/'views.json').write_text(json.dumps(receipt,indent=1)+'\n')
                # Free the texture/mesh caches before switching pass.
                bpy.ops.wm.read_factory_settings(use_empty=True)
    (out/'views.json').write_text(json.dumps(receipt,indent=1)+'\n')
if __name__=='__main__':
    argv=sys.argv[sys.argv.index('--')+1:];a,b=map(Path,argv[:2]);main(a.resolve(),b.resolve(),(argv[2],int(argv[3]),int(argv[4]),argv[5]) if len(argv)>5 else (argv[2],int(argv[3]),int(argv[4])) if len(argv)>4 else None)
