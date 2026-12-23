"""Weathered Arnesian stone. The bearing, tool cuts and rain share local metres."""
from math import ceil, cos, pi, sin
import random

from development import sheet


def cap_joints(length,seed):
    """Return the actual open joints. Match the random phase of the relief."""
    count=max(2,round(length/1.2))+2
    rng=random.Random(seed)
    rng.uniform(0,2*pi)
    return [i*length/count-length/2+rng.uniform(-.047,.047) for i in range(1,count)]


def runoff(length,depth,bed,*,seed=1):
    """Soil field for a centred, unrotated bay on a flat paving datum.

    Use at the static boundary. A host combining several bays must rotate
    and offset its sources into the combined piece's local coordinates.
    """
    face=-depth*.5-.03
    plumes=[]
    for x in cap_joints(length,seed):
        # Water travels down the open joints in the coping. Strong at the
        # lip, more dispersed where the stream reaches the lower beam.
        offset=.057*sin(14*x+seed)
        plumes.append([[bed-.06,x+offset,face,.072,.09,1,.12],
                       [bed+.065,x+offset,face,.061,.13,2.3,.18],
                       [bed+.33,x+offset*.5,face,.041,.095,1.8,.16],
                       [bed+.76,x,face-.045,.026,.073,3.2,.12],
                       [bed+.97,x,face-.09,.044,.052,2.4,.15]])
    for sign in (-1,1):
        x=sign*(length*.5-.42)
        plumes.append([[.0,x,0,.44,.49,2.2,.09],
                       [.29,x,0,.35,.42,1.75,.12],
                       [.84,x,0,.30,.36,1,.09],
                       [bed-.52,x,face,.22,.06,1,.12],
                       [bed-.3,x,face,.25,.08,1.8,.16],
                       [bed,x,face,.32,.13,2.5,.15],
                       [bed+.18,x,face,.20,.11,1,.12]])
    return dict(base=1,exclude=['basalt'],plumes=plumes)


def soffit(f,length,depth,phase,wear):
    """One closed lintel with a cut drip and a recessed hand-dressed soffit.

    The lower plane at each end is the bearing. Leave 900 mm intact
    at each end for the 840 mm seat and an allowance for service wear.
    """
    half=length*.5
    b=depth*.5
    count=ceil(length/(.56 if f.lod else .13 if f.profile=='game' else .028))
    stations=[-half]+[(length-.032)*(i/count-.5) for i in range(count+1)]+[half]
    # A long mid segment must never bridge the score into a bearing.
    # Move one station to each stop, preserving the triangle budget.
    stop=half-.9
    if stop>.060:
        i=min(range(2,len(stations)//2),key=lambda j:abs(stations[j]+stop))
        stations[i],stations[-1-i]=-stop,stop
        if not any(abs(t)<stop for t in stations):
            stations.insert(len(stations)//2,0.)
    rings=[]
    for i,x in enumerate(stations):
        end=i in (0,len(stations)-1)
        bevel=.014 if end else 0.
        arm=min(1,max(0,(stop-abs(x))/.108)) if stop>.060 else 0.
        scar=wear*max(0,sin(19*x+phase)+.6*cos(51*x)-.50)
        lip=.021+.009*scar+.004*wear*sin(15*x+phase)
        drop=(.020+.007*wear*cos(21*x+phase)+.012*scar)*(not end)
        # Longitudinal marks are lifted into the underside. Each rough
        # stripe terminates at a bearing before any section loses contact.
        def peck(k):
            return arm*(.013+wear*(.006*sin(24*x+2*k+phase)+.004*cos(51*x-k)))
        if end:
            lip=.031
        edge=bevel
        cross=[(-b+edge,.031+drop*.22),(-b+lip,edge)]
        # The centre recess and its shoulders survive at mid distance.
        cross.extend([(-b+.098,edge),(-b+.121,edge+peck(1))])
        # One tool-cut groove separates the two dressed lands.
        cross.extend([(-.042,edge+peck(2)),(-.023,edge+arm*.043),
                      (.019,edge+arm*.043),(.039,edge+peck(4))])
        cross.extend([(b-.090,edge+peck(5)),(b-.066,edge),
                      (b-.022,edge),(b-edge,.027),(b-edge,.159),
                      (b-.024,.18-edge),(-b+.028,.18-edge),(-b+edge,.151)])
        if not f.lod and not end:
            # An uneven eased nose, run down into the front and the flat.
            cross.insert(1,(-b+.006+.005*scar,.006+.006*scar))
            cross.append((-b+.003*scar,.089+.008*sin(11*x+phase)))
        elif not f.lod:
            cross.insert(1,(-b+.018,.019))
            cross.append((-b+edge,.09))
        rings.append([(x,y,z) for y,z in cross])
    # Keep the running stains vertical on the face by turning the
    # developed circumferential chart through a quarter turn.
    chart=sheet(rings)
    shift=((phase*.17)%1,(phase*.51)%1)
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(len(a)):
            uv=[(v,-u) for u,v in chart[i,j]]
            # The floor of the cut retains a dark mineral deposit.
            score=stop>.06 and j==(6 if f.lod else 7) and abs(a[j][0]+b[j][0])<2*stop
            f.face('basalt' if score else 'patina',[a[j-1],a[j],b[j],b[j-1]],shift,uv)
    for row,side in [(rings[0],-1),(rings[-1],1)]:
        for j in range(len(row)):
            f.face('patina',[(side*half,0,.09),row[j-1],row[j]][::side],shift)


def neck_tile(f,ground,x,front,z,width):
    """The square stone has a bruised face and a square buried heel."""
    stroke=.0025*sin(32*x+15*z)
    stations=[(.068,0.),(.013+stroke,0.),(.0,.012-stroke)]
    sections=[[(x+a*(width/2-inset),front+y,z+b*(.073-inset))
               for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
              for y,inset in stations]
    f.loft(ground,sections,shift=((x*.78+z*.19)%1,(z*.36-x*.41)%1))


def mineral_fields(k):
    """Return one 2 m native mineral field for the Tsonac trial palette.

    All amplitudes are millimetres. The pale field is carried by painted
    relief and polished eyes. Exposed rain beds use the darker substrate.
    """
    import numpy as np
    import surface_core as fields
    from scipy.ndimage import map_coordinates
    rng=np.random.default_rng({'patina':875,'freestone':887}[k])
    sat=fields.sat
    def noise(width,height=None):
        h=height or width
        grid=rng.standard_normal((h,width),dtype='f')
        return map_coordinates(grid,[fields.v*h,fields.u*width],order=3,mode='grid-wrap')
    dark=k=='patina'
    cloud=.74*noise(8)+.40*noise(28)
    vein=.68*noise(51)+.58*noise(89)
    fleck=.62*noise(181)+.49*noise(343)
    grit=.77*noise(514)+.33*noise(1021)
    # Dissolution pits follow veins and often coalesce around a weak bed.
    pockets=sat((-fleck-.48*vein-.33*grit-.42*cloud-.69)*2.5)
    pores=sat((-grit-.41*fleck-.91)*2)
    streak=sat(.62*noise(44,5)+.38*noise(131,13)+.21*vein-.27)
    runoff=streak*(1. if dark else .34)
    # Broken crust with granular edges. The shaft carries a darker
    # yellow-green growth on wet regions, absent from the paint carrier.
    lime=sat((.58*vein+.85*fleck+.46*grit-.29*cloud-.93)*3.45)
    growth=sat((.54*cloud-.67*vein+.33*grit+.47*streak-.84)*2.1) if dark else 0.
    depth=(.83*cloud+.54*vein+.28*fleck+.105*grit-.91*pockets
           -.40*pores+.34*lime-.32*runoff+.25*growth)
    albedo=(.97+.105*cloud+.076*vein+.062*fleck+.056*grit
            -.21*pockets-.16*pores-.24*runoff+.30*lime)
    cast=lime[...,None]*np.array([22,24,32],'f')
    if dark:
        cast+=growth[...,None]*np.array([-7,6,-41],'f')
        cast+=runoff[...,None]*np.array([-8,-5,-6],'f')
    return depth,np.maximum(.28,albedo),cast


def bake(out,shared):
    """Generate an isolated study palette. A new directory is required."""
    from contextlib import chdir
    import json
    from pathlib import Path
    import shutil
    import finish
    import surface_core as fields
    if fields.N!=2048:
        raise ValueError('Use 2K maps for the measured trial')
    shared=Path(shared).resolve()
    directory=Path(out).resolve()
    directory.mkdir(parents=True,exist_ok=False)
    with chdir(directory):
        for name in ('materials','atlas','Review'):
            Path(name).mkdir()
        meta={}
        for name,rgb,spec in [('patina',(141,126,107),43),('freestone',(173,154,133),24)]:
            depth,tint,cast=mineral_fields(name)
            fields.out(name,rgb,depth,tint,2,spec,cast)
            meta[name]=fields.meta[name]
            finish.bake(name)
            del depth,tint,cast
        meta['basalt']=json.loads((shared/'index.json').read_text())['basalt']
        # Keep the existing basalt control intact.
        for suffix in ('','_n','_r'):
            name='basalt'+suffix+'.png'
            shutil.copyfile(shared/name,Path('materials')/name)
        Path('materials/index.json').write_text(json.dumps(meta,indent=1)+'\n')
