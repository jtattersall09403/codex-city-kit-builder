"""Five architectural sprigs grown in local UV. Native masks, colour, veins and fold normals."""
from pathlib import Path
import math
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter

def enabled():
    import finish
    return 'leafcards' in finish.profiles

def enable():
    import finish,soiling,relief
    finish.profiles['leafcards']=finish.profiles['leaf']
    soiling.MATERIALS['leafcards']=soiling.MATERIALS['leaf']
    relief.lookup['leafcards']='fibre'

def lance(aged,n):
    """One wet broad leaf. Normal tilt is on top of the physical fold."""
    rng=np.random.default_rng(6732+int(aged))
    y,x=np.indices((n,n//2),dtype='f')
    t=1-(y+.5)/n
    def noise(size):
        a=gaussian_filter(rng.standard_normal(t.shape).astype('f'),size)
        return a/a.std()
    fine,shrivel,stain=noise(.55),noise(4),noise(23)
    spine=(x+.5-n*.25)/n
    side=spine+.003*np.sin(t*11)*np.sin(t*np.pi)
    h=np.clip((t-.044)/.935,0,1)
    width=.213*np.sin(np.pi*np.clip(h**(.74 if aged else .91),.00001,.99999))**.79
    width*=1+.044*np.sin(8.3*h+np.sign(side))+.009*shrivel+.003*fine
    width=np.maximum(width,.011*(1-t)+.0015)
    phase=h*19-5.8*abs(side)-7.2*side**2+.26*(side<0)+.041*stain
    off=phase-np.rint(phase)
    tooth=np.exp(-(off/.069)**2)
    ridge=np.exp(-(side/(.008-.0055*h))**2)
    rel=np.minimum(1.1,abs(side)/width)
    tears=(np.maximum(0,.085-abs(off+.13))*np.maximum(stain-.93,0))
    edge=np.minimum(width-abs(side)-tears,np.minimum(t-.013,.986-t))
    mask=np.clip(edge*n+.5,0,1)
    dry=np.clip((stain*.19+shrivel*.07+.37*rel+.26*h+.03*fine-.62+(.21 if aged else 0))*1.8,0,1)
    tint=(.69+.2*t+.09*stain+.036*fine+.035*shrivel+.108*tooth+.29*ridge+.047*np.cos(phase*6.283))
    base=np.array([91,119,56] if aged else [67,105,48])
    colour=base*tint[...,None]+dry[...,None]*[47,-8,-12]
    height=.016*(1-rel**1.65)+.0036*ridge+.0006*tooth+.00009*fine+.00023*shrivel+.0012*np.cos(phase*6.283)
    gy,gx=np.gradient(height*n)
    normal=np.stack([-gx,gy,np.ones_like(gx)],axis=-1)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    r=np.clip(.574+.056*shrivel+.13*dry-.063*ridge,.45,.81)
    y,x=distance_transform_edt(mask<.5,return_distances=False,return_indices=True)
    return np.dstack([colour[y,x],127.5*(normal[y,x]+1),255*r[y,x],255*mask])

def sprout(k,n=1024):
    if k==2:return np.hstack([lance(False,n),lance(True,n)])
    rng=np.random.default_rng(20861+k)
    fern=k==0
    colour=np.zeros((n,n,3),'f')
    normals=np.zeros_like(colour)
    mask=np.zeros((n,n),'f')
    polish=np.zeros_like(mask)
    def field(length):
        noise=gaussian_filter(rng.standard_normal((n,n)).astype('f'),length)
        return noise/noise.std()
    fleck,stain,cell=field(.52),field(11.),field(2.3)
    def paint(p,q,w,stem=False):
        # Work in blade coordinates from the rachis out. Raised midrib and
        # alternating side veins share their phase with the light pigment.
        v=q-p;L=np.linalg.norm(v);u=v/L;b=np.array([-u[1],u[0]])
        x,y=np.maximum(0,np.floor(n*(np.minimum(p,q)-1.7*w)).astype(int))
        X,Y=np.minimum(n,np.ceil(n*(np.maximum(p,q)+1.7*w)).astype(int))
        j=np.s_[y:Y,x:X]
        yy,xx=np.mgrid[y:Y,x:X]
        a=(xx+.5)/n-p[0];c=(yy+.5)/n-p[1]
        t=(a*u[0]+c*u[1])/L
        h=np.clip(t,0,1)
        tilt=rng.uniform(-.23,.23) if not stem else 0
        r=(a*b[0]+c*b[1])/w-tilt*np.sin(h*math.pi)
        side=np.abs(r)
        if stem:
            width=1-.11*h
        elif fern:
            width=(.28+.83*np.sin(h*math.pi)**.64)*(1-h**3)**.7
            width*=1+.075*np.sin(53*h+np.sign(r)*1.5)+.025*cell[j]
        else:
            lobes=np.exp(-((h-.27)/.126)**2)+.47*np.exp(-((h-.55)/.091)**2)
            width=(1.16-.83*h)*np.sin(h**.75*math.pi)**.8+.45*lobes
            if k==3:width=1.23*np.sin(h*math.pi)**.68*(1-.47*h)
            else:width+=.39*np.exp(-((h-.32)/.047)**2)+.19*np.exp(-((h-.55)/.025)**2)
            width*=1+.019*cell[j]+.018*np.sin(79*h+1.2)
        edge=np.minimum((width-side)*w,np.minimum(t,1-t)*L)
        cov=np.clip(edge*n+.55,0,1)
        live=cov>0
        if not live.any():return
        vein=(h* (13 if fern else 8)-side*(1.45+.42*h)-.10*stain[j]+.25*(r>0))
        fork=np.exp(-((vein-np.rint(vein))/.079)**2)
        rib=np.exp(-(r/(.056 if not fern else .087))**2)
        ridge=np.minimum(1,side/np.maximum(.1,width))
        flood=.68+.29*h+.06*stain[j]+.033*cell[j]+.026*fleck[j]+.083*fork+.21*rib
        base=np.array([95,114,52] if stem else
            [[91,118,55],[72,91,37],[149,110,51],[86,103,39]][k])*(age:=rng.uniform(.83,1.14))
        # The oldest leaves are turning: Skyrim's own ivy averages 70 72 22, more olive than green.
        if not stem and not fern and age>1.03:base=base*[1.24,1.02,.86]
        s=flood[...,None]*base+np.maximum(0,stain[j]+.5*cell[j]+1.4*ridge-2.3)[...,None]*[15,6,1]
        if stem:z=np.sqrt(np.clip(1-r*r,0,1))*w*.72
        else:
            z=w*(.15*(1-ridge**1.47)+.092*np.abs(r)+.054*rib+.009*fork+.08*np.sin(5*h)*r)
            z+=.000039*fleck[j]+.00012*cell[j]
        gy,gx=np.gradient(z*n)
        gradient=np.stack([-gx,gy,np.ones_like(gx)],axis=2)
        gradient/=np.linalg.norm(gradient,axis=2,keepdims=True)
        keep=live & ((cov>=.5)|(cov>mask[j]))
        colour[j][keep]=s[keep]
        normals[j][keep]=gradient[keep]
        polish[j][keep]=np.clip(.607+.045*cell[j]+.056*ridge-.062*rib,.45,.81)[keep]
        mask[j]=np.maximum(mask[j],cov)
    def stem(t):
        return np.array([.5+(.029 if fern else .083)*math.sin((9.87 if k==3 else 7.4)*t)*math.sin(math.pi*t),.986-.953*t])
    for i in range(40):
        paint(stem((i-.06)/40),stem((i+1.06)/40),.010-.006*i/40,True)
    for j,t in enumerate(np.linspace(.055,.878,15 if fern else (7 if k==3 else 5))):
        for sign in (-1,1):
            a=t+rng.uniform(-.012,.012)+(.017 if sign>0 else 0)
            p=stem(a)
            length=(.386 if fern else .353)*(1-.74*a**1.85)*rng.uniform(.88,1.07)
            q=p+[sign*length,-min(.965-p[1]+.16,length*(.26+a*.51+rng.uniform(.01,.16)))]
            if k==3:
                q=p+[sign*length*rng.uniform(.67,.94),-min(.946-p[1]+.39, length*rng.uniform(.68,1.23))]
                if j%2==(sign>0):q[1]+=.067
            if not fern and j==4 and k==1:q[0]+=.041*sign
            if fern:q[1]+=rng.uniform(-.026,.024)
            q[1]=max(.046,q[1])
            if not fern:
                mid=p+.26*(q-p);paint(p,mid,.0045,True);p=mid
            paint(p,q,(.033 if fern else (.069 if k==3 else .094))*(1-.58*a*a))
    paint(stem(.876),np.array([.5,.019]),.031 if fern else .061)
    # Edge extension stays local to each quadrant, even at high LOD.
    iy,ix=distance_transform_edt(mask<.5,return_distances=False,return_indices=True)
    return np.dstack([colour[iy,ix],127.5*(normals[iy,ix]+1),255*polish[iy,ix],255*mask])

def bake(output):
    enable()
    root=Path(output)/'materials';root.mkdir(exist_ok=True,parents=True)
    data=np.empty((2048,2048,8),np.uint8)
    for k in range(4):
        y,x=divmod(k,2)
        data[1024*y:1024*(y+1),1024*x:1024*(x+1)]=np.rint(sprout(k)).clip(0,255)
    for suffix,s in [('',slice(0,3)),('_n',slice(3,6)),('_r',6),('_a',7)]:
        Image.fromarray(data[:,:,s]).save(root/('leafcards'+suffix+'.png'),compress_level=3)
    return {'leafcards':[1.]}
if __name__=='__main__':
    import sys
    bake(sys.argv[1])
