"""Old Keep's weathered Imperial wall dressing. Metres, local entry on -Y.

The underlying Imperial bay, original shutters, arch and native load
attachment stay registered. Only this explicit OldKeep recipe changes its
brick fields to heavy ashlar and adds small keyed pier shoulders. It is
independent of Gideon, the other Imperial houses and Fort Thornmoth.
"""
import house
def bay(f,*,door):
    # Reuse the exact common construction's decisions about brick joinery.
    # Replace only the two material-bearing calls on this local Fabric,
    # forwarding every original parameter other than physical material.
    # The real Fabric keeps all normals, relief, seams, collision and random
    # state; no global patch, import mutation or alternate Fabric object.
    original_box,original_bed=f.box,f.bedding
    marker=object()
    saved={m:vars(f).get(m,marker) for m in ('box','bedding')}
    def box(m,x,y,z,w,d,h,b=0,hit=False,**opts):
        if m=='brick':
            m='ashlar'
            opts['exposed']=True
            b=max(b,.008)
        return original_box(m,x,y,z,w,d,h,b,hit,**opts)
    def bedding(m,*args,**opts):
        return original_bed('ashlar' if m=='brick' else m,*args,**opts)
    f.box,f.bedding=box,bedding
    try:
        house._bay(f,'imperial',door)
    finally:
        for m,v in saved.items():
            if v is marker:delattr(f,m)
            else:setattr(f,m,v)
    # Full-width keyed shoulder stones cover the old smooth pier face.
    # Half-piers terminate exactly at their bay edge and bond across a
    # consecutive run. No stone invades the adjacent shutter edge.
    for side in (-1,1):
        for i,z in enumerate((.61, .98, 1.35, 1.72, 2.09, 2.46, 2.83,3.115)):
            inner=1.304 if (i+int(side>0))%2==0 else 1.382
            width=1.598-inner
            h=.343 if i<7 else .205
            f.box('freestone',side*(inner+1.598)*.5,.018,z,width,.234,h,.009,exposed=True)
    # Local secondary brick repair at the entry's older masonry. The
    # repair is below the shutter and outside the load threshold.
    if door:
        f.box('brick',-1.094,-.001,.685,.293,.044,.34,.003)


def assemble(lib,put,w,d,levels):
    """Opt-in historic watch fabric with independent key names per bay type.

    The complete standard house recipe provides the roof, doors, closed
    returns and sockets. Only the two Imperial bay keys are substituted.
    Existing stock names and other callers remain untouched.
    """
    from functools import partial
    catalogue={}
    rename={'TmImperialEntry':'OldKeepEntry','TmImperialLight':'OldKeepLight'}
    def add(k,*pose):
        out=rename.get(k,k)
        if k in rename:lib.setdefault(out,partial(bay,door=k.endswith('Entry')))
        else:lib.setdefault(out,catalogue[k])
        put(out,*pose)
    house.assemble(catalogue,add,'imperial',w,d,levels)
