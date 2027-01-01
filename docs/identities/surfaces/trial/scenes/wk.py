import sys; from c1 import *; from sheets import root; from lite import strand as L
g=np.random.default_rng
if 'sheet' in sys.argv or not (s.OUT/'osiA.png').exists():
    q=root.osiers(); field.save(s.OUT,'osiA',*q[:5]); (s.OUT/'osiA_d.png').rename(s.OUT/'osiA.png')
SK['osiA']=(1.6,(.4,.3,.2),14,.12); s.CUT.add('osiA')
def wall(pitch=.058,seed=1,deep=.016,w=2.2,h=1.5):
    def f():
        m=mesh.Mesh(); r=g(seed); gap=.19; X=np.arange(-gap,w+gap*1.5,gap)
        m.quad('woodA',(-gap,.05,0),(w+gap,.05,0),(w+gap,.05,h),(-gap,.05,h),None,(.05,.035,.025))
        for x in X:
            for d in (-.011,.011): z=np.linspace(0,h,7); L.wand(m,np.stack([x+d+.006*np.sin(z*4+x*9+d*80),0*z,z],1),.0095,A,'bark',4,tuple(np.array([.72,.56,.38])*r.uniform(.7,1)))
        z,j=.03,0
        while z<h:
            b=int(r.integers(root.OSIERS)); n=len(X); way=np.where((np.arange(n)+j)%2,1,-1.); y=-deep*way-.004; zz=z+.012*np.sin(X*3+j*1.7)+.006*np.sin(X*9+j); hi=.05*r.uniform(.9,1.12)
            P=np.stack([np.stack([X,y+e,zz+q*hi],1) for q,e in ((-1,.006),(0,-.006),(1,.006))]); N=np.stack([np.stack([0*X,-1+0*X,0*X+q*.55],1) for q in (-1,0,1)]); N[...,0]=0
            v=1-(b+np.array([1,.5,0]))/root.OSIERS; U=np.stack(np.broadcast_arrays((X/1.6*(1 if r.random()<.5 else -1)+r.random())[None],v[:,None]),-1)
            k=(r.uniform(.62,1.05)*np.where(way>0,1.08,.62))[None,:,None]*np.ones((3,n,3))*np.array([1,.94,.86]); L.sheet(m,'osiA',P,U,N,k); z+=pitch*r.uniform(.82,1.15); j+=1
        return m
    return f
if __name__=='__main__': s.draw('wk',[wall()],eye=(-.25,-1,.05),size=(1500,1000),skins=SK,sun=(50,200))
