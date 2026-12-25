"""A mature saltrice-only cutout study atlas, using the workshop's existing
isolated leafcards backend. Each tile encodes a rooted tuft. The artistic
control is the reviewed study, and real card geometry carries the footprint.
Do not install these maps over the existing leafcards sheet in any city.
"""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter
from math import pi,sin,cos

def bez(a,b,c,d,t):
    t=np.asarray(t)[...,None]
    return (1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d)

def tuft(seed,n=1024):
    rng=np.random.default_rng(45031+seed)
    col=np.zeros((n,n,3),dtype='f');hi=np.zeros((n,n),'f');alpha=np.zeros_like(hi);rough=np.zeros_like(hi)
    noise=gaussian_filter(rng.standard_normal((n,n)).astype('f'),1.1);noise/=noise.std()
    stain=gaussian_filter(noise,15);stain/=stain.std()
    def mark(A,B,wa,wb,pigment,kind,s=0.,T0=0.,T1=1.):
        A,B=np.asarray(A),np.asarray(B);D=B-A;L=np.linalg.norm(D)
        if L<1e-6:return
        u=D/L;v=np.array([-u[1],u[0]])
        a=np.maximum(0,np.floor(n*(np.minimum(A,B)-max(wa,wb)*1.4-.003)).astype(int))
        b=np.minimum(n,np.ceil(n*(np.maximum(A,B)+max(wa,wb)*1.4+.003)).astype(int))
        x,y=a;X,Y=b
        j=np.s_[y:Y,x:X];yy,xx=np.mgrid[y:Y,x:X]
        q=(xx+.5)/n-A[0];r=(yy+.5)/n-A[1]
        t=(q*u[0]+r*u[1])/L
        tclip=np.clip(t,0,1);w=wa+(wb-wa)*tclip
        R=(q*v[0]+r*v[1])/np.maximum(.00025,w)
        # Round-ended strokes overlap adjoining stations, no cap holes.
        end=np.maximum(-t,t-1).clip(0)*L/np.maximum(w,.00025)
        radial=np.sqrt(R*R+end*end)
        coverage=np.clip((1-radial)*w*n+.5,0,1)
        along=T0+(T1-T0)*tclip
        if kind=='leaf':
            vein=np.exp(-(R/.10)**2);striation=.11*np.cos(31*R+1.4*stain[j]+s)+.045*np.cos(57*R+8*along)
            browning=np.clip(.68*(abs(R)**4)+1.42*along**5+.16*stain[j]+s*.12,0,1)
            shade=.8+.19*R+.15*vein+striation+.046*noise[j]+.038*stain[j]
            colour=np.asarray(pigment)*shade[...,None]+browning[...,None]*[35,21,-4]
            Z=.0027*(1-abs(R).clip(0,1)**1.5)+.0006*vein+.00009*noise[j];pol=.66-.11*vein+.11*browning
        elif kind=='grain':
            shade=.79+.26*R+.18*np.exp(-((R-.2)/.46)**2)+.025*noise[j]
            colour=np.asarray(pigment)*shade[...,None];Z=w*.53*np.sqrt(np.clip(1-radial**2,0,1));pol=.64-.10*np.sqrt(np.clip(1-radial**2,0,1))
        else:
            shade=.78+.22*R+.047*noise[j]
            colour=np.asarray(pigment)*shade[...,None];Z=w*.65*np.sqrt(np.clip(1-radial**2,0,1));pol=np.full_like(Z,.67)
        take=(coverage>0)&((coverage>=.5)|(coverage>alpha[j]))
        col[j][take]=colour[take];hi[j][take]=Z[take];rough[j][take]=pol[take]
        alpha[j]=np.maximum(alpha[j],coverage)
    def spline(ctrl,w,pigment,kind,phase):
        t=np.linspace(0,1,50);P=bez(*ctrl,t)
        W=np.array([w(k) for k in t])
        for j in range(len(P)-1):mark(P[j],P[j+1],W[j],W[j+1],pigment,kind,phase,t[j],t[j+1])
    roots=[]
    # Draw interleaved outer and inner blades, long fine tips that bow under
    # their own weight. Colour transitions are in their authored material map.
    for i in range(12):
        side=(-1 if i%2 else 1)
        start=(.5+rng.uniform(-.075,.075),.976+rng.uniform(-.003,.006))
        reach=rng.uniform(.20,.43)
        tip=(np.clip(start[0]+side*reach,.045,.955),rng.uniform(.46,.78))
        c1=(start[0]+side*rng.uniform(.015,.055),rng.uniform(.35,.57))
        c2=(tip[0]-side*rng.uniform(.015,.13),rng.uniform(.18,.48))
        pig=np.array([96,108,51])*rng.uniform(.8,1.16)+[rng.uniform(0,30),rng.uniform(0,9),0]
        thick=rng.uniform(.013,.022)
        spline([start,c1,c2,tip],lambda t: max(.0011,thick*(.26+.74*sin(t*pi)**.65)*(1-t**5)),pig,'leaf',rng.uniform(-1,1))
    for i in range(4):
        side=(-1 if i%2 else 1)
        start=(.50+rng.uniform(-.055,.055),.982)
        # Physical culm transitions into broad bowed, downward rachis.
        top=(.5+side*rng.uniform(.035,.11),rng.uniform(.14,.29))
        tip=(np.clip(top[0]+side*rng.uniform(.21,.36),.055,.945),rng.uniform(.41,.66))
        culm=[start,(start[0]+side*.025,.63),(top[0]-side*.065,.29),top]
        spline(culm,lambda t:.008-.004*t,[120,122,63],'stem',0)
        bow=[top,(top[0]+side*.09,top[1]-.145),(tip[0]-side*.055,tip[1]-.33),tip]
        spline(bow,lambda t:.0051-.0025*t,[170,145,75],'stem',0)
        for j,t in enumerate(np.linspace(.04,.92,7)):
            A=bez(*bow,t)
            # Slender downward branched grain clusters grow directly from
            # the rachis; no detached seed sprites.
            L=(.142-.052*t)*rng.uniform(.76,1.16)
            B=A+np.array([side*(.037+.019*(j%2)), L*.40])
            Q=A+np.array([side*(.010+.036*(j%2)),L])
            twig=[A,A+(B-A)*.5,B,Q]
            spline(twig,lambda u:.0033-.0012*u,[155,128,66],'stem',0)
            for k,s in enumerate(np.linspace(.12,.87,5)):
                p=bez(*twig,s)
                for sign in (-1,1):
                    length=rng.uniform(.021,.036)*(1-.18*s)
                    q=p+[sign*length*.62, length*.79]
                    # Grain with tapered ends and longitudinal pigment,
                    # shaped via four overlapping analytic stroke stations.
                    thick=rng.uniform(.006,.009)
                    spline([p,p+(q-p)*.25,p+(q-p)*.75,q],lambda u:max(.0008,thick*sin(pi*u)**.58),np.array([193,157,88])*rng.uniform(.85,1.09),'grain',0)
    # edge colour dilation to avoid bleed at every visible edge
    Y,X=distance_transform_edt(alpha<.5,return_distances=False,return_indices=True)
    dy,dx=np.gradient(hi*n)
    normal=np.stack((-dx,dy,np.ones_like(dx)),axis=-1)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    return np.dstack([col[Y,X],127.5*(normal[Y,X]+1),255*rough[Y,X],255*alpha])

def bake(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    data=np.empty((2048,2048,8),'u1')
    for k in range(4):
        y,x=divmod(k,2)
        data[y*1024:(y+1)*1024,x*1024:(x+1)*1024]=np.rint(tuft(k)).clip(0,255)
    for suffix,field in (('',slice(0,3)),('_n',slice(3,6)),('_r',6),('_a',7)):
        Image.fromarray(data[:,:,field]).save(root/('ricecards'+suffix+'.png'),compress_level=4)
    rgb=Image.fromarray(data[:,:,:3]);rgb.putalpha(Image.fromarray(data[:,:,7]))
    thumb=Image.new('RGBA',rgb.size,(29,41,43,255));thumb.alpha_composite(rgb);thumb.convert('RGB').resize((900,900),Image.Resampling.LANCZOS).save(root/'rice-atlas.jpg',quality=92,optimize=True)
    q={}
    for file in root.glob('ricecards*.png'):q[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
    for k in range(4):
        y,x=divmod(k,2);a=data[y*1024:(y+1)*1024,x*1024:(x+1)*1024,7]
        q['tile'+str(k)]=dict(coverage=float((a>=128).mean()),min=int(a.min()),max=int(a.max()))
    (root/'rice-atlas.json').write_text(json.dumps(q,indent=1)+'\n')
    return q
if __name__=='__main__':
    import sys
    print(bake(sys.argv[1]))
