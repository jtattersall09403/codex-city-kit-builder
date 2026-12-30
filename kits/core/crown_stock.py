"""Spun roof finials. Dimensions in metres, local +Z axis, backside at +Y."""
from math import isfinite, pi, tau
import numpy as np


def tapered_turn(f, material, profile, n, taper, start_radius, *,
                 wear=1., phase=0., envelope=None, game_error=None):
    """Turn closed stock with one continuous chart over its tapered flank.

    Give (height, radius) stations in ascending order. The chart radius starts
    at start_radius and falls by taper metres per metre of slant travel.
    Fit adjacent pieces to the same wear envelope (datum, height scale,
    radial scale). Phase rotates the tool marks in radians. Wear is a
    fraction of the worked edge variation. Zero retains the plain turning.
    """
    points=np.asarray(profile,dtype=float)
    if (points.ndim!=2 or points.shape[1]!=2 or len(points)<2 or
        not np.isfinite(points).all() or np.any(points[:,1]<=0) or
        np.any(np.diff(points[:,0])<=0)):
        raise ValueError('Expected increasing heights and positive radii')
    z,r=points.T
    travel=np.r_[0.,np.cumsum(np.hypot(np.diff(z),np.diff(r)))]
    if not (0<taper<=1 and isfinite(start_radius) and start_radius>taper*travel[-1]):
        raise ValueError('The chart cannot pass through the cone tip')
    if not (0<=wear<=1 and isfinite(phase)):
        raise ValueError('Expected wear in [0,1] and a finite phase')
    if envelope is None:
        envelope=(z[0],(z[-1]-z[0])/.787,max(r)/.373)
    datum,height,width=envelope
    if not np.isfinite(envelope).all() or min(height,width)<=0:
        raise ValueError('Invalid wear envelope')
    first=len(f.faces.get(material,()))
    f.turn(material,0,0,profile,n,game_error=game_error)
    if f.lod:return
    for p,q,_ in f.faces[material][first:]:
        local=(p-f.org)@f.R
        x,y,h=local.T
        a=np.arctan2(y,x)
        if len(p)==4:
            angle=taper*np.unwrap((a-pi*.5)%tau)
            if angle.mean()<0:angle+=taper*tau
            radius=start_radius/taper-np.interp(h,z,travel)
            q[:,0]=radius*np.sin(angle)
            q[:,1]=radius*np.cos(angle)
            q[:,2]=0
        if not wear:continue
        # The same shallow hammer marks run across both sides of each
        # joint. Fade at the seat, at the pin and near the axis.
        h=(h-datum)/height
        a=a+phase
        weight=wear*np.clip(np.minimum((h-.11)/.19,(.783-h)/.08),0.,1.)
        dent=weight*(.0048*np.sin(5*a+7*h)+.0025*np.cos(9*a-11*h))
        local[:,:2]*=(1.+dent[:,None])
        edge=.0029*np.sin(3*a+1.24)+.00118*np.sin(7*a+8*h)+.0022*np.sin(a+3*h)
        local[:,2]+=edge*weight*np.clip(np.hypot(x,y)/(.063*width),0.,1.)*height
        p[:]=local@f.R.T+f.org


def finial(f, *, diameter=.746, height=.787, wear=1., phase=0.):
    """Weather a roof joint with a seated bronze cover and a fired bud.

    Height goes from the seam datum to the tip. Allow .144 * height/.787
    metres below the datum for the overlapping skirt. Scale the diameter
    to fit the crown of the intersecting rolls. Use f.at for placement.
    """
    if not (isfinite(height) and height>0 and isfinite(diameter) and diameter>0 and
            0<=wear<=1 and isfinite(phase)):
        raise ValueError('Invalid dimensions, wear or phase')
    H=height/.787
    W=diameter/.746
    def size(points):return [(z*H,r*W)for z,r in points]
    if f.lod:
        f.turn('bronze',0,0,size([(-.144,.369),(-.068,.374),(.012,.353),(.192,.226),(.241,.18)]),19)
        f.turn('smoked',0,0,size([(.19,.133),(.234,.172),(.292,.177),(.32,.119),
                                 (.454,.187),(.531,.177),(.621,.117),(.762,.034)]),18)
        return
    if getattr(f,'lean',False):
        # On a roof seventeen metres up: the skirt and the bud, their outline kept.
        from polish import rolled_normals
        for m,rows,n in (('bronze',[(-.144,.369),(.03,.348),(.247,.167)],8),('smoked',[(.2,.172),(.334,.128),(.47,.185),(.6,.138),(.77,.03)],6)):
            rings=[[(r*np.cos(tau*i/n),r*np.sin(tau*i/n),z) for i in range(n)] for z,r in size(rows)]
            rolled_normals(f,m,rings);f.loft(m,rings,cap=False)
        return
    def turn(material,profile,n,taper,start,error=None):
        scaled=size(profile)
        if H!=W:
            # Preserve transverse chart scale when only height changes.
            def length(path):return np.linalg.norm(np.diff(path,axis=0),axis=1).sum()
            taper=min(.99,taper*W*length(profile)/length(scaled))
        tapered_turn(f,material,scaled,n,taper,start*W,wear=wear,phase=phase,
                     envelope=(0.,H,W),game_error=None if error is None else min(.003,error*W))
    turn('bronze',[(-.144,.369),(-.086,.373),(-.051,.373),(-.022,.368),
                   (.01,.357),(.046,.338),(.121,.289),(.185,.242),(.216,.215),
                   (.236,.193),(.244,.181),(.247,.167)],19,.46,.392,.00082)
    turn('smoked',[(.2,.169),(.284,.173),(.334,.125),(.364,.139),(.407,.166),
                   (.432,.177),(.451,.1824),(.469,.1849),(.488,.1851),
                   (.508,.182),(.53,.176),(.56,.164),(.598,.14),(.666,.088),
                   (.729,.052)],18,.278,.221)
    turn('bronze',[(.275,.16),(.297,.18),(.31,.178),(.331,.152),
                   (.346,.13)],18,.34,.181,.00087)
    # The turned-in edge of the pin starts below the fired shoulder.
    turn('bronze',[(.664,.077),(.676,.086),(.685,.085),(.718,.068),
                   (.757,.046),(.779,.029),(.787,.017)],13,.471,.091,.00072)
