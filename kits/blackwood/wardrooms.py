"""Two-bay households inside a curtain. Local origin is the outside sill centre.

Consume the same pitch, depth, entrance, gallery and occupation as wallhomes.
Fixed joinery only. Beds, chests and actor poses remain Skyrim reservations.
"""
from math import pi,atan,cos,sin,hypot,ceil
import numpy as np
import shopfloor,settled_flags
from polish import archline

H=3.4
FALL=.374

def crown(f,m,x,z,r,rise,*,fan=False):
    # The back of each splayed opening follows the real elliptical glass.
    # Individual spandrels sit above the arch, never a square blind infill.
    arc=archline(x,z,r,rise,'quarry') if not f.lod else [(x+r*cos(i*pi/12),z+rise*sin(i*pi/12)) for i in range(13)]
    for a,b in zip(arc,arc[1:]):
        polygon=[b,a]
        for u,h in (a,b):
            if h<z+rise-.00001:polygon.append((u,z+rise))
        f.slab(m,polygon,.19,.38)
    f.arch('freestone',x,.363,z,r+.004,.103 if fan else .09,.151,13 if fan else 9,rise+.004)
    return arc

def door(f,material):
    B=f.box
    for s in (-1,1):
        B(material,s*1.175,.19,1.7,.85,.38,H,hit=True)
        B('oak',s*.79,.329,1.141,.122,.204,2.288,.01)
        B('cedar',s*.731,.156,1.149,.074,.087,2.296,.006)
        B('patina',s*.857,.323,.143,.211,.306,.286,.013)
    B(material,0,.19,3.085,1.5,.38,.63,hit=True)
    f.socket('load',0,.103,0,pi)
    B('patina',0,.218,.003,1.744,.428,.055,.009)
    # A recessed rebate closes the leaf junction and supports the fanlight.
    B('oak',0,.175,2.284,1.659,.448,.096,.008)
    arch=crown(f,material,0,2.29,.75,.48,fan=True)
    f.slab('quarry',arch,-.022,.076)
    f.socket('daylight',0,.43,2.53)
    for a in np.linspace(.09,.91,7)*pi:
        f.beam('iron',(0,.095,2.308),(.75*cos(a),.095,2.29+.48*sin(a)),.022,.031,.003)
    B('oak',0,.342,3.17,3.21,.205,.202,.009)

def gallery(f):
    B=f.box
    for s in (-1,1):
        B('ochre',s*1.09,.19,1.46,1.02,.38,2.92,hit=True)
        B('oak',s*.632,.361,1.444,.128,.163,1.476,.009)
    B('ochre',0,.19,.362,1.16,.38,.724,hit=True)
    B('ochre',0,.19,2.542,1.16,.38,.756,hit=True)
    B('quarry',0,.183,1.444,1.16,.045,1.44,hit=True)
    for i in (-1,0,1):B('oak',i*.29,.253,1.444,.042,.072,1.44,.004)
    for z in (1.204,1.684):B('oak',0,.26,z,1.162,.074,.046,.004)
    for z in (.667,2.225):B('oak',0,.346,z,1.55,.317,.144,.011)
    f.socket('daylight',0,.474,1.444)

def leads(f,x,base,head,*,half=.38,y=.302,wide=.19,high=.236):
    """Diamond leading over one light: two families of straight cames, each cut where it meets the frame or the arch."""
    from metalstock import square
    for slope in (-1,1):
        for k in range(-3,12):
            # Walk the line across the light and keep the run that lies under the arch.
            d=np.linspace(-half,half,77);z=base+k*high+slope*d*high/wide
            inside=(z>=base)&(z<=[head(q)-.006 for q in d])
            if inside.sum()<3:continue
            i=np.flatnonzero(inside)
            square(f,'iron',(x+d[i[0]],y,z[i[0]]),(x+d[i[-1]],y,z[i[-1]]),.01)

def paired(f):
    B=f.box
    base=.63;spring=1.795;rise=.472
    B('ochre',0,.19,base*.5,3.2,.38,base,hit=True)
    B('ochre',0,.19,2.594,3.2,.38,.654,hit=True)
    for x,w in ((0,.258),(-1.2445,.711),(1.2445,.711)):
        B('ochre',x,.19,1.4485,w,.38,1.637,hit=True)
    for x in (-.509,.509):
        arc=crown(f,'ochre',x,spring,.38,rise)
        # The glass stands near the room's own face of the wall, leaded: from along the wall it is glass that is seen, not the reveal behind the arch.
        f.slab('quarry',[(x-.38,base),(x+.38,base),*arc],.274,.046)
        f.hit(x,.275,1.4485,.76,.046,1.637)
        f.socket('daylight',x,.462,1.4485)
        head=lambda d:spring+rise*max(0,1-(d/.38)**2)**.5
        B('iron',x,.318,(head(0)+base)*.5,.028,.04,head(0)-base,.004)
        for z in (base+.346,base+.712,spring):B('oak',x,.314,z,.76,.052,.043,.004)
        if not f.lod:leads(f,x,base,head)
    for x in (-.967,0,.967):
        f.turn('freestone',x,.387,[(.613,.094),(.687,.098),(.731,.071),(.79,.067),
               (1.61,.059),(1.673,.075),(1.702,.104),(1.76,.096),(1.783,.113)],16)
        B('patina',x,.38,1.79,.248,.261,.101,.011)
    B('patina',0,.318,.574,2.269,.402,.129,.011)

def fort(f,w,d,returns=()):
    B=f.box
    # The rampart is the actual fourth wall. Bond the exposed courses
    # behind the stair carriage into the pier tails and rake the end walls.
    B('oldstone',0,d+.127,3.727,2*w+.036,.264,7.69,hit=True)
    for s in (-1,1):
        if s in returns:continue
        x=s*(w-.092)
        B('brick',x,d/2,3.057,.233,d+.063,6.36,.008,True)
        with f.at(x,0,0,pi/2):
            f.slab('oldstone',[(-.02,6.14),(d+.02,6.14),(d+.02,6.31+FALL*d),(-.02,6.31)],0,.232)
    for x in (-w,0,w):
        B('oldstone',x,d-.116,3.699,w-3.105,.516,7.504,.011,True)
        B('oldstone',x,.194,3.108,w-3.191,.424,6.312,.012,True)
    if f.lod:return
    for j in range(16):
        steps=7 if j%2==0 else 8
        cuts=[-w]+[-w+2*w*i/steps+f.r.uniform(-.123,.123) for i in range(1,steps)]+[w]
        for a,b in zip(cuts,cuts[1:]):
            B('worn' if f.r.random()<.85 else 'basalt',(a+b)/2,d-.035,.239+j*.466,
              b-a-.009,f.r.uniform(.123,.156),.459,.014)
    for x in (-w+.31,.308,w-.31):
        for h in (3.17,6.889):
            B('iron',x,d-.122,h,.166,.049,.286,.011)
            for z in (h-.081,h+.081):f.beam('iron',(x,d-.067,z),(x,d-.171,z),.035,rounds=7)

def rake(f,w,d):
    # The panel underside rises with the outside .374 m/m pan.
    a=atan(FALL)
    axes=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
    L=(d+.16)*hypot(1,FALL)
    with f.at(0,-.05,6.15-.05*FALL,axes=axes):
        f.box('oak',0,L*.5,.066,2*w,L,.132,.006,True)
        n=ceil(L/.251)
        if not f.lod:
            for j in range(n):
                for s in (-1,1):
                    f.box('cedar',s*w*.5,(j+.5)*L/n,-.011,w-.006,L/n-.004,.048,.006)
        for i in range(-6,7):
            f.box('oak',w*i/7,L*.5,-.103,.126,L,.189,.01)
    for y in (.386,d-.226):
        f.box('oak',0,y,6.15+FALL*y-.211,2*w,.217,.225,.012)

def ledge(f,clerk,*,window=None):
    # Fitted sill desks. The clerk writes at a sloped folio board. The
    # household of the factor has a broader rail with pigeonholes below.
    B=f.box
    width=1.672 if clerk else 1.937
    # `window`: where the middle of the window's sill lies. The desk is as long as it must be to carry both ends of that stone.
    if window is not None:
        near=min(-width/2,window-.80) if window<0 else -width/2;far=max(width/2,window+.80) if window>0 else width/2
        with f.at((near+far)/2):return ledge_of(f,clerk,far-near,-(near+far)/2+window)
    return ledge_of(f,clerk,width,0)

def ledge_of(f,clerk,width,folio):
    B=f.box
    for s in (-1,1):
        x=s*(width/2-.119)
        B('oak',x,.453,.455,.122,.125,.908,.008)
        f.beam('oak',(x,.489,.466),(x,.677,.846),.091,.096,.008)
    B('oak',0,.514,.873,width,.391,.094,.009,True)
    if clerk:
        t=-.188
        axes=np.array([[1.,0,0],[0,cos(t),-sin(t)],[0,sin(t),cos(t)]])
        # The folio board butts the sill and falls towards the clerk, its lip past the desk's edge.
        with f.at(folio,.624,.951,axes=axes):
            for i in (-1,0,1):B('cedar',.457*i,0,0,.455,.29,.05,.006)
            B('oak',0,.129,.033,1.421,.034,.05,.004)
        for x in (-.612,.612):B('iron',folio+x,.706,.855,.052,.06,.087,.006)
    else:
        for i in range(-2,3):
            B('cedar',i*.339,.506,.52,.047,.206,.609,.004)
            shopfloor.bloom(f,i*.339,.687,.867,.136,.082,'patina')
        for z in (.211,.521,.798):B('oak',0,.517,z,1.476,.24,.054,.005)
        B('cedar',0,.689,.852,width+.043,.067,.137,.007)

def flight(f,side,start,line,run,width):
    """Climb away from the entry, leaving the stair foot free during work."""
    from homestead import stair
    if side>0:
        with f.at(start,line):stair(f,19,run,width,True)
        return
    # Mirror only the stair about the party pier. Reverse its windings and
    # UV order together and keep collision transforms right handed.
    from fabric import Fabric
    stock=Fabric(f.key+'Left',f.lod,profile=f.profile)
    with stock.at(start,line):stair(stock,19,run,width,True)
    if stock.raw or stock.sockets:raise ValueError('Unsupported stair stock')
    mirror=np.diag([-1.,1.,1.])
    for material,faces in stock.faces.items():
        f.faces[material].extend((xyz[::-1]@mirror,uv[::-1],shift) for xyz,uv,shift in faces)
    for x,y,z,w,d,h,*axes in stock.hulls:
        rotation=mirror@np.array(axes).reshape(3,3)@mirror
        f.hulls.append([-x,y,z,w,d,h,*rotation.flatten()])

class Quarters:
    def __init__(self,row,home):
        self.returns={}
        self.name=home['name']
        self.shell='Home'+''.join(s.title() for s in self.name.split())
        self.p=row['pitch'];self.d=row['depth'];self.clerk=home['occupation']=='clerk'
        if home['occupation'] not in ('factor','clerk','household') or home['door'] not in (0,1) or home['gallery'] not in (0,1):raise ValueError(home)
        if not (3.56<=self.p<=3.74 and 3.20<=self.d<=3.53):raise ValueError('Unsupported bearing')
        self.door=(home['door']-.5)*self.p;self.screen=(home['gallery']-.5)*self.p
        if home['face'] not in ('ochre','brick'):raise ValueError(home)
        self.entry=[self.door,.103,0,pi];self.arrival=[self.door,1.116,.033,0]
        self.run=4.461;self.start=-2.298
        self.line=min(1.827,self.d-1.533);self.width=self.d-.384-self.line
        w=self.p;side=self.side=1 if self.door<0 else -1
        work=side*2.503
        x=side*(self.start+self.run/36);y=self.line+self.width/2
        self.checks={'foot':[x,y,H/19],'landing':[side*(w-.866),y,H],
           'work':[work,1.223,.017],'wake':[-side*1.176,1.043,H+.015],
           'storage':[side*1.345,1.551,.016],'window':[side*1.36,1.065,H+.018]}
        self.routes={'rise':[self.checks['foot'],[side*(self.start+self.run),y,3.318],self.checks['landing']]}
        self.reserves=[]; family=home['occupation']=='household'
        def reserve(role,x,y,z,a,*extent):
            self.reserves.append(dict(role=role,position=[x,y,z,a],extent=list(extent)))
        reserve('paired bunks' if self.clerk else 'family bed',side*(-w+.998),1.752,H+.018,pi/2,
                2.024,.904 if self.clerk else 1.204,2.172 if self.clerk else 1.226)
        reserve('wake',-side*1.176,1.043,H+.018,side*pi/2,.912,.912,1.836)
        reserve('tally chest' if self.clerk else ('family chest' if family else 'customs chest'),side*1.743,self.d-.842,.016,pi,.792,.588,.798)
        reserve('writing idle' if self.clerk else ('work idle' if family else 'ledger idle'),work,1.223,.017,pi,.894,.896,1.844)
        self.views={'Desk':[[side*1.248,2.293,1.503],[side*1.788,.313,1.286],19],
            'Rise':[[side*(-w+.771),1.174,1.559],[-side*.678,2.613,1.725],20],
            'Loft':[[side*(w-.833),1.337,H+1.55],[side*(-w+.57),1.863,H+1.31],19],
            'Lights':[[side*(w-.84),self.d-.761,H+1.516],[side*.508,.289,H+1.516],17]}

    def extend(self,data):
        s=data['side'];w=self.p
        self.returns[s]=data
        label='East' if s>0 else 'West'
        if s==-self.side:
            # Rotate the bunks onto the continuous rear ledge. The former
            # side-wall berth would bar passage into the new end room.
            # The berth crosses the party line, so it stops 20 mm clear of
            # the 0.374 m rear pier that stands there.
            self.reserves[0]['position']=[s*(w+.062),self.d-.394-self.reserves[0]['extent'][1]/2,H+.018,0.]
            self.reserves[1]['position']=[s*(w+.062),1.069,H+.018,0.]
            self.checks['wake']=self.reserves[1]['position'][:3]
        for k,y,z in (('Store',1.239,.012),('Loft',1.031,H+.012)):
            dest=[s*(w+.666),y,z]
            self.checks[label+k]=dest
            self.routes[label+k]=[[s*.822,y,z],dest]
            self.views[label+k]=[[s*(w-.66),y,z+1.52],[s*(w+.77),self.d-.183,z+1.13],19]

    def room(self):
        return dict(services=[],shell=self.shell,exterior=self.name,door='Leaf',transform=self.entry,
          arrival=self.arrival,parts=[],views=self.views,checks=self.checks,routes=self.routes,
          reserves=self.reserves,exposure=.08)

    def build(self,f):
        w,d,side=self.p,self.d,self.side
        f.socket('arrival',*self.arrival)
        fort(f,w,d,self.returns);rake(f,w,d)
        if self.returns:
            from curtain_band import return_bay
            for s,data in self.returns.items():
                with f.at(s*w):return_bay(f,**data,inside=True)
        with f.at(0,d*.5):
            settled_flags.floor(f,2*w,d+.079,.163,pitch=(.733,.567) if self.clerk else (.882,.672),
                                stone='worn' if self.clerk else 'freestone',seed='ward')
        for x in (-w*.5,w*.5):
            with f.at(x,0):
                if x==self.door:door(f,'ochre' if self.clerk else 'plaster')
                else:shopfloor.bay(f,'W','ochre' if self.clerk else 'plaster',board=True)
            with f.at(x,0,H):
                if x==self.screen:gallery(f)
                else:paired(f)
        with f.at(-self.door+side*.34,-.064):ledge(f,self.clerk,window=-side*.34)
        shopfloor.deck(f,-w+.07,w-.07,.141,self.line,H)
        for a,b in ((-w+.07,self.start+.904),(self.start+self.run,w-.07)):
            shopfloor.deck(f,*sorted((side*a,side*b)),self.line,d-.02,H)
        flight(f,side,self.start,self.line,self.run,self.width)
        for r in self.reserves:f.socket('reserve-'+r['role'].replace(' ','-'),*r['position'])

def homes(rows):
    for row in rows:
        for home in row['homes']:yield Quarters(row,home)
