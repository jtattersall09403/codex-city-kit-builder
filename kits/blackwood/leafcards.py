"""Skyrim static leaf cards. Dimensions in metres, no collision or animation.

Use the masked, double-sided leafcards surface with colour texture opacity.
Atlas quarters are numbered in reading order (0 and 1 on the top row).
The left half of tile 2 holds one broad blade, the right half a fringe of cut reed (tools/paint_sheets.py). The stem runs from x=.5, v=.02 at the base to v=.98 at the tip in local UV.
"""
from math import cos, sin
import numpy as np


def _unit(v):
    size=np.linalg.norm(v)
    if size<1.e-7 or not np.isfinite(size):raise ValueError('Card needs a finite direction')
    return v/size


def region(tile):
    """UV lower left and span in the construction frame, before SSE flips V."""
    if tile is None:return 0.,0.,1.
    if not isinstance(tile,(int,np.integer)) or not 0<=tile<4:raise ValueError('Unknown leaf atlas quarter')
    return .5*(tile%2),.5*(1-tile//2),.5


def sprig(f,root,tip,width,facing=(0,-1,0),*,tile=None,pair=True,bow=.08,
          material='leafcards',knee=None,attachment=None,trim=False):
    """Two narrow facets per card share the stem and turn towards the light.

    Use a single card against a branch or paired oblique cards for a loose
    hanging cluster. An optional mid-stem station follows the support curve.
    The centres of the lower and upper edges are exact attachment points.
    """
    u0,v0,scale=region(tile)
    if not np.isfinite([width,bow]).all() or width<=0 or abs(bow)>.4:
        raise ValueError('Invalid leaf card width or curvature')
    start,end,normal=np.asarray([root,tip,facing],float)
    along=_unit(end-start)
    normal=_unit(normal)
    if abs(normal@along)>.99:
        # At a vertical tip use the best-conditioned guide.
        normal=np.eye(3)[np.argmin(abs(along))]
    side=_unit(np.cross(along,normal))
    face=np.cross(side,along)
    if knee is None:stations=[(start,.02),(end,.98)]
    else:
        mid=np.asarray(knee,float)
        if not 0.<(mid-start)@along<(end-start)@along:
            raise ValueError('Midrib turns back on itself')
        stations=[(start,.02),(mid,.5),(end,.98)]
    if attachment is not None:
        # Join consecutive spray bases from the coping. Use an opaque strip
        # inside the green lance so it batches with the distant leaves.
        base,diameter=attachment
        anchor=np.asarray(base,float)
        axis=np.array([.5*diameter,0.,0.])
        f.face(material,[anchor-axis,anchor+axis,start+axis,start-axis],
               uv=[(.080,.136),(.096,.136),(.096,.334),(.080,.334)])
    # Distant leaves keep the same anchors, width, tile, splay and length.
    # A single quad per spray carries the silhouette between the same tips.
    # Trim only transparent margins. Equally scale geometry and UV offset
    # from the stem so the visible outline and the surface gradient stay put.
    # All fractions are dyadic for the half-float SSE UV stream.
    widths=(63,63,63)
    if trim:
        widths={0:(44,57,35),1:(54,54,54),3:(42,42,42)}.get(tile,widths)
        if tile==0 and knee is None:widths=(57,57,57)
    if f.lod:bow=0.
    for angle in ((-.411,.841) if pair else (0.,)):
        axis=side*cos(angle)+face*sin(angle)
        front=face*cos(angle)-side*sin(angle)
        prior=None
        for centre,v in stations:
            # Bow both margins away from the illuminated ridge. The
            # texture, rather than a coplanar reverse sheet, cuts the edge.
            half=widths[round(2*v)]/128
            margins=(-half,half) if f.lod else (-half,0.,half)
            row=[(centre+width*(axis*t-front*(2*abs(t)*bow)),
                  (u0+scale*(.5+t),v0+scale*v)) for t in margins]
            if prior is not None:
                for i in range(len(row)-1):
                    corners=(prior[i],prior[i+1],row[i+1],row[i])
                    f.face(material,[p for p,_ in corners],uv=[uv for _,uv in corners])
            prior=row


def _seat(f,root):
    """Follow the visible fibre stem while keeping the card planar and creased.

    The moss strand moves with the shared fibre field during packing.
    Sample its centre in mesh space and translate the card anchor only.
    """
    from hashlib import sha256
    from relief import warp
    p=f.R@root+f.org
    seed=int.from_bytes(sha256((f.key+'/fibre').encode()).digest()[:4],'little')
    offset=warp(p[None],seed,'fibre')[0]
    offset[2]*=min(1.,abs(p[2])/.027)
    return root+f.R.T@offset


def hanging(f,path,diameter,index,*,broad):
    """Keep original wall anchors and stem bends. Share one group per shoot."""
    from fibre_stock import vine
    pts=np.asarray(path,float)
    count=len(pts)-1
    if count<1:return
    clusters=max(1,round(count/(4.1 if broad else 3.4)))
    anchors=np.rint(np.linspace(1,count+1,clusters+1)).astype(int)
    keep={0,count}
    for j,(a,b) in enumerate(zip(anchors,anchors[1:])):
        phase=index*3.731+j*2.194
        keep.add(int(a) if a<=count else count)          # the leaves hide the stem between two of their nodes
        tip=pts[b-1]+[.066*sin(phase),-.071,-(.198 if broad else .156)]
        width=(.438 if broad else .396)*(1+.117*cos(phase))
        normal=((.5 if broad else .378)*sin(phase+.83),-1,.12)
        sprig(f,_seat(f,pts[a]),tip,width,normal,tile=1 if broad else 3,
              trim=True,pair=(index+2*j)%4==0,bow=.059+.019*sin(phase),
              attachment=(_seat(f,pts[anchors[j-1] if j else 0]),diameter) if f.lod else None)
    if not f.lod:vine(f,pts[sorted(keep)],diameter)


def frond(f,path,width,*,roll=0.):
    """One folded fern follows the marked stem directly from its second node."""
    pts=np.asarray(path,float)
    # Sink the root seven millimetres into the tapered terminal stem.
    start=_seat(f,pts[2]-.007*_unit(pts[2]-pts[1]))
    end=pts[-1]+[.084,0,.014]
    knee=pts[(len(pts)+2)//2]
    sprig(f,start,end,width,(-.43,roll,1),tile=0,pair=False,knee=knee,trim=True)


def lance(f,height,reach,radius,twist,curl,*,weathered=False):
    """One blade from a rooted fan. Left or right half of the lower-left tile.

    Two spans carry the original raised centre and returning tip. Keep the
    fold in close views. At distance retain the bend with four triangles.
    """
    widths=(55,59,44) if weathered else (48,59,44)
    u0=0.          # the second blade's place on the sheet holds the thatch fringe
    rows=[]
    # The three stations trace the measured high point of the solid stock.
    for t in (0.,.5,1.):
        x=.009 if t==0. else reach*(.42*t+.58*t*t)
        z=height*(1.42*t-(.42+curl)*t*t)
        half=widths[round(2*t)]/128
        axis=(.5-half,.5,.5+half) if not f.lod else (.5-half,.5+half)
        row=[]
        for u in axis:
            y=(.5-u)*2.22*radius
            p=(x,twist*t*t+y,z-(abs(y)*.28 if not f.lod else 0.))
            uv=(u0+.25*u,.01+.48*t)
            row.append((p,uv))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for j in range(len(axis)-1):
            corners=(a[j],a[j+1],b[j+1],b[j])
            f.face('leafcards',[p for p,_ in corners],uv=[uv for _,uv in corners])


def selected(f):
    """Only the opted-in game export has a packed atlas and compatible shader."""
    if getattr(f,'profile','source')!='game':return False
    from leafsheet import enabled
    return enabled()
