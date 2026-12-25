"""Check actual measured shelf/native readback and replay exact support solver.

Run from this folder with --game-path pointing to the game-side tool checkout
at the pinned integration revision, --workshop to the workshop checkout and
--trial to the immutable physical trial directory containing the chosen revised room/native folders.
Creates only a small evidence receipt outside the room. No native record,
game scene edit, binding or runtime claim.
"""
import argparse
import ast
from copy import deepcopy
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

BRANCH="f068089da2c99fcd1776626cef20f05d1c55f7cd"
BLOBS={"tools/places/kit_surfaces.py":"21b259f19859b815ed5585d4cf5f4c5e67559e10",
       "tools/places/layout.py":"84bd41f6e0f0e1084249bea0d934e57d7de5c72f",
       "tools/places/layout_kit.py":"a1b3b17013a5af3b1680e0ffee0f630b1493f654",
       "tools/tests/test_places_kit_shelf.py":"58b94dc8a2c4e75eec4b4b5ca13540c506574885"}
HOSTS=("Riana","Ulvarys")


def read(p):
    return json.loads(p.read_text())


def write(p,d):
    p.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")


def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for q in iter(lambda:f.read(1<<20),b""):h.update(q)
    return h.hexdigest()


def gitblob(p):
    q=p.read_bytes()
    return hashlib.sha1(f"blob {len(q)}\0".encode()+q).hexdigest()


def atlas_hashes(a):
    return {p:digest(a/p) for p in ("city.json","city0.bin","city1.bin")}


def equal_streams(old,isolated,actual):
    # All old bytes and the complete isolated stock bytes must exist in their
    # reported order. Also reject additions, omitted parts or extra EOF data.
    offsets=[old.stat().st_size,isolated.stat().st_size]
    assert actual.stat().st_size==sum(offsets)
    with actual.open("rb") as dest:
        for path in (old,isolated):
            with path.open("rb") as inp:
                for q in iter(lambda:inp.read(1<<20),b""):
                    assert dest.read(len(q))==q
        assert dest.read(1)==b""
    return offsets


def stock_receipt(trial,rooms_name,native_name,baseline_root,out):
    proofs={};rows={};handoffs={}
    native_file=trial/native_name/"native.json";natives=read(native_file)
    # The same local compact stock is now built in two distinct room atlases.
    # Native readback has one export source; prove the other isolated stock
    # identical before bridging its distinct room geometry revision.
    for host in HOSTS:
        room="HomeThorn_"+host
        roomdir=trial/rooms_name/room
        baseline=baseline_root/room/"atlas"
        assembled=roomdir/"atlas";isolated=trial/rooms_name/(room+"-stock")/"atlas"
        old=read(baseline/"city.json");i=read(isolated/"city.json");a=read(assembled/"city.json")
        key=a["layout"][-1][0]
        assert key=="DresLedgerShelfCompact"
        hf,=read(roomdir/"room.json")["fixedFurnishings"]
        assert hf["sourceAtlas"]==digest(baseline/"city.json")
        assert hf["geometry"]=="STAT" and hf["actualForm"] is None and hf["ownerForm"] is None
        assert all(s["nativeReference"] is None for s in hf["surfaces"])
        handoffs[host]=hf
        # Compare unaltered original room layout and piece metadata, the
        # added stock's exact collision hulls/sockets and material definitions.
        assert a["layout"][:-1]==old["layout"] and a["layout"][-1][0]==key
        assert a["layout"][-1][1:5]==hf["pose"] and a["layout"][-1][6:9]==[1,1,1]
        assert set(a["pieces"])==set(old["pieces"])|{key}
        assert all(a["pieces"][k]==v for k,v in old["pieces"].items())
        assert all(a["surfaces"][k]==v for k,v in i["surfaces"].items())
        assert a["pieces"][key]["hulls"]==i["pieces"][key]["hulls"]
        assert a["pieces"][key]["sockets"]==i["pieces"][key]["sockets"]
        isolated_hash=atlas_hashes(isolated);assembly_hash=atlas_hashes(assembled)
        # The compact native export explicitly reads the Ulvarys isolated
        # stock; stock mesh bytes and piece data are the same in both rooms.
        native_source=trial/rooms_name/"HomeThorn_Ulvarys-stock"/"atlas"
        native_stock=read(native_source/"city.json")
        native_export_atlas=atlas_hashes(native_source)
        assert native_export_atlas==natives["fixtures"][key]["atlas"]
        assert all(isolated_hash[p]==native_export_atlas[p] for p in ("city0.bin","city1.bin"))
        assert i["pieces"]==native_stock["pieces"] and i["surfaces"]==native_stock["surfaces"]
        assert [r[:5]+r[6:] for r in i["layout"]]==[r[:5]+r[6:] for r in native_stock["layout"]]
        # Note: host group is the only intended metadata difference.

        offsets={}
        for mode in ("0","1"):
            path=f"city{mode}.bin"
            sizes=equal_streams(baseline/path,isolated/path,assembled/path)
            assert [[mat,off+sizes[0],n] for mat,off,n in i["pieces"][key][mode]]==a["pieces"][key][mode]
            offsets[mode]=dict(prefixBytes=sizes[0],appendedBytes=sizes[1],completeByteComparison=True,
                               triangles=sum(t[2] for t in i["pieces"][key][mode])//3)
        n=natives["fixtures"][key]["native"];near=n["0"];mid=n["1"]
        for mode,z in n.items():
            path=trial/native_name/"meshes"/z["mesh"]
            assert path.stat().st_size==z["bytes"] and digest(path)==z["sha256"]
            assert offsets[mode]["triangles"]==z["triangles"]==hf["measurements"]["assembled"][mode]["triangles"]
        assert near["collisionTriangles"]==12*len(i["pieces"][key]["hulls"])==hf["measurements"]["assembled"]["collision"]["triangles"]
        assert mid["collisionTriangles"]==0
        mode_proofs={"0":near,"1":mid,"collision":near["collision"]}
        deltas={s["id"]:max(mode_proofs[m]["supportDeltasMetres"][s["id"]] for m in mode_proofs) for s in hf["surfaces"]}
        for s in hf["surfaces"]:
            sid=s["id"]
            assert deltas[sid]<=.0015
            # Native local measurement and assembled transformed measurement
            # should agree at millimetre precision (float32 rotation rounding).
            for mode,vals in mode_proofs.items():
                assert vals["minClearHeightsMetres"][sid]+.001>=s["clearHeightMetres"],(key,sid,mode)
        joined=hashlib.sha256()
        for p in ("city.json","city0.bin","city1.bin"):
            with (assembled/p).open("rb") as f:
                for q in iter(lambda:f.read(1<<20),b""):joined.update(q)
        revision=read(roomdir/"room.json")["revision"]
        assert joined.hexdigest()==revision
        rows[room+"/"+near["mesh"]]=dict(near,atlas=assembly_hash["city.json"],mesh=assembly_hash["city0.bin"],
            filename=near["mesh"],piece=key,room=room,sourceAtlas=hf["sourceAtlas"],roomRevision=revision,
            isolatedAtlas=isolated_hash,nativeExportAtlas=native_export_atlas,roomAtlas=assembly_hash,
            supportDeltasMetres=deltas,maxSupportDeltaMetres=max(deltas.values()),
            supportDeltasByMode={m:v["supportDeltasMetres"] for m,v in mode_proofs.items()},
            measuredClearHeightsByMode={m:v["minClearHeightsMetres"] for m,v in mode_proofs.items()})
        rows[room+"/"+mid["mesh"]]=dict(mid,atlas=assembly_hash["city.json"],mesh=assembly_hash["city1.bin"],
            filename=mid["mesh"],piece=key,room=room,roomRevision=revision,isolatedAtlas=isolated_hash,nativeExportAtlas=native_export_atlas)
        proofs[host]=dict(room=room,stock=key,baselineAtlas=atlas_hashes(baseline),sourceAtlas=hf["sourceAtlas"],
            isolatedAtlas=isolated_hash,nativeExportAtlas=native_export_atlas,localStockEquivalent=True,roomAtlas=assembly_hash,roomRevision=revision,
            streams=offsets,identicalHullCount=len(i["pieces"][key]["hulls"]),identicalSockets=True,
            nativeNear=near["sha256"],nativeMid=mid["sha256"],
            supportDeltasMetres=deltas,actualForm=None,ownerForm=None)
        # Each exported handoff is exactly the original record, never update
        # unresolved fields to make the adapter accept it.
    # The two compact room bindings intentionally share one exported NIF
    # but do not share the room atlas hashes used for placement validation.
    assert len({p["nativeNear"] for p in proofs.values()})==1
    assert len({p["nativeMid"] for p in proofs.values()})==1
    assert len({p["roomRevision"] for p in proofs.values()})==len(HOSTS)
    assert len(rows)==len(HOSTS)*2
    # Other widths remain independently exported native stock; verify file
    # identity as a convenience without claiming room integration for them.
    files={}
    for piece,fixture in natives["fixtures"].items():
        files[piece]={}
        for mode,row in fixture["native"].items():
            f=trial/native_name/"meshes"/row["mesh"]
            assert f.stat().st_size==row["bytes"] and digest(f)==row["sha256"]
            files[piece][mode]={"filename":row["mesh"],"sha256":row["sha256"],"bytes":row["bytes"],
                 "triangles":row["triangles"],"collisionTriangles":row["collisionTriangles"],
                 "assembledRoomUse":piece=="DresLedgerShelfCompact"}
    readback={"scope":"Actual static SSE stock readback bridged to byte-proven appended compact shelf room atlas; no native bindings",
              "writerSHA256":natives["writerSHA256"],"nativeReceiptSHA256":digest(native_file),
              "allExportedSizeFiles":files,"meshes":rows}
    write(out/"stock-readback.json",readback)
    write(out/"handoff.json",handoffs)
    return readback,handoffs,proofs


def validate_and_compose(trial,rooms_name,readback,handoffs,out,game_path):
    sys.path.insert(0,str(game_path))
    from tools.places import kit_surfaces as ks, layout
    from tools.tests.test_places_kit_shelf import jar,boxes,hull,size
    requests={};proofs={};shapes={}
    for host,hf in handoffs.items():
        room="HomeThorn_"+host
        # Height .34m plus 5mm clearance fits both measured shelf variants.
        # Native item form selection deliberately unresolved: test triangles
        # only, neither Skyrim/mod meshes nor fictional form IDs.
        goods={"book":boxes([hull([0,0,.0225],[.20,.12,.045])]).astype("f"),
               "vial":jar(.34,.082)}
        shapes[host]={}
        aliases={"book":{"type":"BOOK","use":"take","words":["synthetic geometry only"]},
                 "vial":{"type":"MISC","use":"take","words":["synthetic geometry only"]}}
        locks={k:{"measured":{"size_m":size(v)}} for k,v in goods.items()}
        groups=[]
        for sid,alias,u,turn in (("ledger-low","book",.43,10.),("ledger-middle","vial",.43,10.),
                                 ("ledger-high","book",.60,-7.)):
            key=f"{sid}-trial"
            groups.append({"fixture":hf["id"],"surface":sid,"things":[dict(id=key,asset=alias,
                polygon=0,where=[u,.48],turn_own=turn,owner="synthetic only: unresolved native custody",
                why="actual board bearing and measured-fit test")]})
            shapes[host][key]=goods[alias]
        req=dict(place="thorn",room=room,scope="unbound synthetic trial goods on actual measured shelf",
                 assets=aliases,supports=groups)
        # Actual unmodified _inspect invoked for each board by inspect_batch,
        # with one exact room context and native readback. Also prove explicit
        # direct _inspect results on every selected board.
        context=ks._room_context(trial/rooms_name/room)
        direct={s["id"]:ks._inspect(context,hf,readback,surface_id=s["id"]) for s in hf["surfaces"]}
        support=ks.inspect_batch(trial/rooms_name/room,req,{hf["id"]:hf},readback)
        doc,audit=ks.compile_batch(support,req,locks)
        rows=doc["spaces"][room]["things"]
        requests[host]=dict(request=req,compiled=doc,audit=audit)
        proofs[host]={sid:dict(piece=d["piece"],revision=d["revision"],top=d["top"],clear=d["clear"],
                                datum=d["datum"],nifSha256=d["nif_sha256"]) for sid,d in direct.items()}
        # Negative actual receipt cases: insufficient overhead, a nonexisting
        # board ID, and a mislabeled or stale readback must fail.
        refusal={}
        for fault in ("oversize","unknownBoard","nativeDigestPlane","wrongRoomReceipt","wrongBoardOutput"):
            try:
                if fault=="oversize":
                    bad=deepcopy(locks);bad["vial"]["measured"]["size_m"][2]=.60
                    ks.compile_batch(support,req,bad)
                elif fault=="unknownBoard":
                    ks._inspect(context,hf,readback,surface_id="does-not-exist")
                elif fault=="nativeDigestPlane":
                    bad=deepcopy(readback)
                    actual=next(r for r in bad["meshes"].values() if r["room"]==room and r["collisionTriangles"]>0)
                    actual["supportDeltasMetres"]["ledger-middle"]=.01
                    ks._inspect(context,hf,bad,surface_id="ledger-middle")
                elif fault=="wrongRoomReceipt":
                    bad=deepcopy(readback)
                    actual=next(r for r in bad["meshes"].values() if r["room"]==room and r["collisionTriangles"]>0)
                    other=next(r for r in bad["meshes"].values() if r["room"]!=room and r["collisionTriangles"]>0)
                    # Same stock and NIF digest. Another room's exact
                    # geometry receipt must still be refused.
                    actual["atlas"],actual["mesh"]=other["atlas"],other["mesh"]
                    ks._inspect(context,hf,bad,surface_id="ledger-middle")
                else:
                    hit=dict(room=room,verdict="clear",things=[dict(id=i,result="PLACED",
                        position=[*w["xy"],support[group]["top"]+.003,w["angle"]])
                        for group,items in audit.items() for i,w in items.items()])
                    hit["things"][0]["position"][2]=direct["ledger-middle"]["top"]+.003
                    ks.check_batch(support,audit,hit)
            except ValueError as e:refusal[fault]=str(e)
            else:raise AssertionError("failed refusal "+fault)
        proofs[host]["refusals"]=refusal
        print(host,[(sid,round(d["top"],4),round(d["clear"],4)) for sid,d in direct.items()],flush=True)
    write(out/"actual-supports.json",dict(gameBranch=BRANCH,gameBlobs=BLOBS,boards=proofs,requests=requests,
        source="actual assembled shelf room measurements and real static NIF readback; synthetic goods native choices absent"))
    return requests,proofs,shapes


def sample_exact_planes(trial,rooms_name,workshop,game_path,requests,shapes,out):
    """Directly sample exact kernel bearing primitive in both actual contexts.

    The full Riana solve demonstrates judgment and routes with all goods.
    The alternate Ulvarys context repeats exact-plane geometry checks;
    the workshop's independent existing 15-station room proof supplies
    separate route evidence. This function never asserts a second full solve.
    """
    sys.path.insert(0,str(workshop/"work/Thorn/src"))
    import roomcheck
    tree=ast.parse((game_path/"tools/places/layout_kit.py").read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="surface")
    namespace={"np":np,"math":math}
    exec(compile(ast.Module([node],type_ignores=[]),"<exact source bearing primitive>","exec"),namespace)
    surface=namespace["surface"]
    results={}
    for host,r in requests.items():
        room=r["request"]["room"];atlas=trial/rooms_name/room/"atlas"
        model=read(atlas/"city.json");rows=r["compiled"]["spaces"][room]["things"]
        audit={k:v for values in r["audit"].values() for k,v in values.items()}
        results[host]={}
        for mode in ("render","collision"):
            tris=roomcheck.geometry(atlas,model,mode)
            bounds=(tris.min(1),tris.max(1));samples={}
            for item in rows:
                choice=audit[item["id"]];x,y=choice["xy"];w,d,_=choice["size"];z=item["support_z_m"]
                hits=surface(tris,x,y,z,w,d,choice["angle"],bounds,nearest=True)
                assert all(h is not None and abs(h-z)<=.0015 for h in hits),(host,mode,item["id"],hits,z)
                samples[item["id"]]=dict(expected=z,samples=hits,maxDeviation=max(abs(h-z) for h in hits))
            results[host][mode]=samples
            del tris,bounds
    write(out/"exact-plane-samples.json",dict(gameBranch=BRANCH,scope="direct five-sample actual triangle bearing, no whole-room solve here",rooms=results))


def solve(trial,rooms_name,workshop,game_path,readback,handoffs,requests,shapes,out,hosts):
    from tools.places import kit_surfaces as ks, layout
    env=dict(os.environ,RECAST=os.environ["RECAST"],OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
    results={}
    for host in hosts:
        req=requests[host]["request"]
        support=ks.inspect_batch(trial/rooms_name/req["room"],req,{handoffs[host]["id"]:handoffs[host]},readback)
        compiled=requests[host]["compiled"];audit=requests[host]["audit"]
        # One solver, no scene or studio mutation, no large diagnostic plan.
        # Walking checks still run through actual room programme.
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            work=Path(tmp)
            (work/"src").symlink_to(workshop/"work/Thorn/src",target_is_directory=True)
            (work/"atlas").mkdir()
            (work/"atlas"/"rooms").symlink_to(trial/rooms_name,target_is_directory=True)
            np.savez(work/"shapes.npz",**shapes[host])
            job=dict(shell=req["room"],shapes=str(work/"shapes.npz"),keep_free=[],
                things=[layout.to_thing(dict(t,base="synthetic-no-form")) for t in compiled["spaces"][req["room"]]["things"]],
                work=str(work),out=str(work/"out.json"))
            child=subprocess.run([sys.executable,str(game_path/"tools/places/layout_kit.py")],cwd=work,
                env=env,input=json.dumps(job),capture_output=True,text=True,timeout=180)
            if child.returncode:
                results[host]=dict(status="solver incomplete",exitCode=child.returncode,stderr=child.stderr[-1500:])
                write(out/"solver.json",results)
                print(host,results[host],flush=True)
                continue
            if not (work/"out.json").exists():raise RuntimeError("solver returned no output")
            result=read(work/"out.json")
            result.update(room=req["room"],verdict="clear" if all(t["result"]=="PLACED" for t in result["things"])
            and not result["pairs"] and not result["blocked_users"] and result["walking"]["status"]=="every station reached" else "to mend")
            r=results[host]={k:result[k] for k in ("things","walking","pairs","blocked_users","verdict")}
            r["status"]="geometry checked, native binding not attempted"
            try:ks.check_batch(support,audit,result)
            except ValueError as e:r["adapterRefusal"]=str(e)
            else:r["adapterClear"]=True
            print(host,r["verdict"],[(t["id"],t["position"],t["result"]) for t in r["things"]],r["walking"]["status"],r["walking"]["stations"],flush=True)
            write(out/"solver.json",results)
    return results


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("trial","baseline-root","workshop","game-path","out"):p.add_argument("--"+name,required=True,type=Path)
    p.add_argument("--rooms-name",default="revised")
    p.add_argument("--native-name",default="native")
    p.add_argument("--solve",nargs="*",choices=tuple(HOSTS),default=[])
    a=p.parse_args()
    trial,baseline_root,workshop,game_path,out=(getattr(a,k).resolve() for k in ("trial","baseline_root","workshop","game_path","out"))
    out.mkdir(exist_ok=True)
    assert all(gitblob(game_path/p)==sha for p,sha in BLOBS.items()),"game tool source drift"
    readback,handoffs,proofs=stock_receipt(trial,a.rooms_name,a.native_name,baseline_root,out)
    write(out/"atlas-provenance.json",dict(gameBranch=BRANCH,rooms=proofs,sourceSHA256={n:digest(trial/"source"/n) for n in ("dres_ledger_shelf.py","shelf_trial.py","shelf_export.py")}))
    requests,_,shapes=validate_and_compose(trial,a.rooms_name,readback,handoffs,out,game_path)
    sample_exact_planes(trial,a.rooms_name,workshop,game_path,requests,shapes,out)
    if a.solve:solve(trial,a.rooms_name,workshop,game_path,readback,handoffs,requests,shapes,out,a.solve)


if __name__=="__main__":main()
