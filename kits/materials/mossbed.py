"""A tile of damp cushion moss on humus. Two metres per repeat, heights in mm."""
import numpy as np
from scipy.ndimage import map_coordinates

def recipe(N):
    rng=np.random.default_rng(579188)
    y,x=np.indices((N,N),dtype='f')/N
    def grain(count):
        g=rng.standard_normal((count,count),dtype='f')
        return map_coordinates(g,[y*count,x*count],order=1,mode='grid-wrap')
    def sat(t):return np.clip(t,0.,1.)
    # Colonies straddle the repeat. Dark old material remains visible at the
    # roots of the cushions. Drier high spots favour ochre tips.
    damp=.64*grain(6)+.48*grain(15)+.34*grain(39)
    gold=sat(.4+.31*grain(12)+.25*grain(35)-.35*damp)
    wet=sat(.5+.62*damp)
    grit=grain(244)
    rough=.72*grain(578)+.41*rng.standard_normal(x.shape,dtype='f')
    px=N/2000.
    crown=np.zeros_like(x)
    crowns=rng.uniform(size=(3700,5))
    for u,v,r,e,a in crowns:
        # Flattening and scale differ even in one patch of moss.
        i,j=int(u*N),int(v*N)
        rad=(12.+29.*r)*px
        ids=np.arange(-int(rad),int(rad)+1)
        ix=(i+ids)%N;iy=(j+ids)%N
        q=ids.astype('f')/rad
        c,s=np.float32(np.cos(a*6.283)),np.float32(np.sin(a*6.283))
        width=.57+.41*e
        shape=1-(q[None,:]*c+q[:,None]*s)**2-((q[None,:]*s-q[:,None]*c)/width)**2
        at=np.ix_(iy,ix)
        crown[at]=np.maximum(crown[at],shape*(.53+.48*r))
    # The irregular margins are driven by the same field as the normal map.
    edge=.085*grain(137)+.076*grit
    tuft=sat((crown-.015+edge+.063*rough+.123*damp)*2.26)
    h=2.65*crown+.82*tuft+.39*grit+.39*rough+.49*damp
    # Short, paired leaves spread round a growing point. Blend
    # overlapping stamps by height.
    tips=np.zeros_like(x)
    def leaves(count,radius,arms):
        stop=int(np.ceil(radius*px))
        step=np.arange(-stop,stop+1)
        def rand(n):return rng.random((n,1,1),dtype='f')
        for start in range(0,count,256):
            size=min(count-start,256)
            i,j=(rng.integers(N,size=(size,1,1)) for _ in range(2))
            X=(step.astype('f')[None,None,:]+rand(size)-.5)/px
            Y=(step.astype('f')[None,:,None]+rand(size)-.5)/px
            alpha=rand(size)*6.283
            stretch=(.52+.45*rand(size))*radius
            ink=np.zeros((size,len(step),len(step)),dtype='f')
            for arm in range(arms):
                turn=alpha+arm*2.400+.72*rand(size)
                s,c=np.sin(turn),np.cos(turn)
                t=(c*X+s*Y)/(stretch*(.66+.34*rand(size)))
                side=(s*X-c*Y)/(radius*(.095+.112*rand(size)))
                lance=sat((4*t*(1-t)-side*side)*1.6)
                if radius>10:lance*=.77+.26*sat(abs(side)*2.2)
                ink=np.maximum(ink,lance*(.58+.32*t+.34*rand(size)))
            np.maximum.at(tips,((i+step[None,:,None])%N,(j+step[None,None,:])%N),ink)
    leaves(44000,6.8,4)
    leaves(10500,12.4,5)
    leaves(1640,21.8,6)
    life=.3+.7*tuft
    h+=(1.12*tips-.11)*life
    roots=.52*grain(94)+.26*grit+.24*rough
    # Muted fibrous substrate beneath mixed shade and sun-facing leaves.
    value=(.79+.27*crown+.16*roots+.08*rough+.54*tips*life)
    hue=np.stack([72+13*gold-11*wet,87+10*gold-13*wet,41-4*gold+1*wet],2)
    colour=(hue*tuft[:,:,None]+(1.-tuft[:,:,None])*np.array([68,61,34],'f'))*value[:,:,None]
    colour+=tips[:,:,None]*np.array([15,12,7],'f')
    # Compress the brightest tips in a common knee to keep them olive
    # in open light. No clipping or desaturation of the surrounding bed.
    peak=np.maximum(colour[:,:,0],colour[:,:,1])
    excess=np.maximum(peak-125.,0)
    colour*=((peak-excess+excess/(1+excess/43.))/np.maximum(peak,.01))[:,:,None]
    return 'moss',(1,1,1),h,np.zeros_like(h),2,24,colour
