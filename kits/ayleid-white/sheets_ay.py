"""python kits/ayleid-white/sheets_ay.py [name ...]     Every sheet of the kit into kits/ayleid-white/draft/maps; one already there is left. About a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

from stock import HERE, FOLIAGE
from sheets import embers, moss, stains, strewn, cliff, cloth, fibre, field, glass, leaf, masonry, metal, plaster, roof, root, wood

OUT = HERE/"draft"/"maps"
WALL = masonry.Stone(base=(206, 210, 206), pale=(236, 238, 234), joint=(128, 134, 128), others=(((188, 198, 200), .3), ((214, 210, 196), .15)), grain="rock_05", high=(.46, .62), long=(.8, 1.6), gap=.006, deep=.009,
                     proud=.003, corner=.018, crooked=.003, chips=.55, pits=.35, tool="none", vary=.45, moss=.16, mosscolour=(86, 104, 70), runs=.55, stain=.55, wet=.15, shine=.24, seed=41)


def storm_bark(seed=153):
    """Mineral-grey scaly bark, with the grain of the wing roots along U."""
    c,h,shine,metres=root.skin(N=2048,metres=2.4,seed=seed)
    detail,cut=field.grain("bark_brown_01")
    relief=cut.T
    lichen=field.ease(field.noise(seed+5,2,85,1.23)+.28*relief,.42,1.57)
    seam=field.ease(-relief,.47,1.96)
    c*=np.clip(detail.T**1.7,.24,1.75)[...,None]
    c*=1.-.55*seam[...,None]
    c=field.mix(c,c*[.67,1.21,.39],lichen*.92)
    h=h*.38+relief*.0046-.0033*seam
    return c.clip(.009,.95),h,(shine+.28*seam-.16*lichen).clip(.04,.83),metres


def marble(n=2048, seed=41):
    """Continuous shell limestone with branching mineral seams and ochre washed into pores."""
    def grain(i,lo,hi,b=1.45,stretch=1.):
        return field.noise(seed+i,lo,hi,b,stretch,(n,n))
    bed=grain(0,2,96,1.65,1.8)
    wash=grain(1,1,60,1.42,.45)
    dust=grain(2,64,n//2,.82)
    fossil=grain(3,8,430,1.22)
    cut=bed+.125*fossil+.018*dust
    vein=np.exp(-abs(cut)*19)+.4*np.exp(-abs(cut+.18)*36)
    pore=field.ease(dust+.45*fossil,2.0,3.35)
    ochre=field.ease(wash+.3*bed,.82,2.7)
    tint=np.array([.83,.775,.665],"f4")
    c=(1.+.035*bed+.027*fossil+.023*dust-.185*vein-.23*pore)[...,None]*tint
    c-=ochre[...,None]*np.array([.09,.135,.16],"f4")
    h=.0013*bed+.00035*fossil-.00065*vein-.0022*pore+.00009*dust
    shine=(.39-.18*ochre-.12*pore).astype("f4")
    # Flood-line minerals settle in the porous bands. Interrupted hairline
    # cracks catch dark sediment where they cut through a hard white vein.
    stain=grain(4,3,240,1.16,2.35)
    lime=grain(5,15,820,1.02)
    rust=field.ease(.69*stain+.38*wash+.37*fossil+.24*lime,.47,1.85)
    craze=np.exp(-abs(.36*bed+.51*wash+.03*lime)*56)*field.ease(stain,-.68,.41)
    c*=np.clip(1+.071*lime+.073*fossil-.31*vein-.67*craze,.19,1.34)[...,None]
    c-=rust[...,None]*np.array([.282,.254,.236],"f4")
    h+=.00023*lime-.00185*rust-.0024*craze
    shine+=.16*rust-.21*craze
    return c.clip(.03,.99),h,shine.clip(.05,.87),4.


def floodstone(seed=449):
    """The drowned lip of a limestone slab, scored by reeds and black flood silt."""
    detail,cut=field.grain("marble_cliff_03")
    fleck,spall=field.grain("rock_08")
    bed=field.noise(seed,1,34,1.34)
    shell=field.noise(seed+1,6,170,1.32)
    salt=field.noise(seed+2,36,850,1.15)
    soft=field.ease(bed+.38*shell+.25*cut,-.77,.59)
    relief=soft*spall+(1.-soft)*cut
    mark=field.ease(shell+.51*relief+.38*salt,.73,1.86)
    branch=abs(bed+.28*shell+.1*cut)
    quartz=np.exp(-branch*28)
    seam=np.exp(-abs(branch-.12)*69)
    green=field.ease(-bed+.37*relief+.24*shell+.19*salt,.88,1.76)
    base=(detail.clip(.4,1.46)**1.3*fleck.clip(.53,1.38)**.78)
    c=np.array([.82,.757,.634],'f4')*(base+.33*quartz-.41*mark-.63*seam)[...,None]
    c=field.mix(c,np.array([.144,.172,.068],'f4')*base[...,None],green*.92)
    # A level film sits on the low grains while high crystals stay rough.
    water=field.ease(-.39*bed-.25*shell-relief*.21,-.04,.14)
    h=.0041*relief-.0047*mark-.0031*seam+.0019*quartz
    h=h*(1.-.92*water)-.004*water
    c*=1.-.41*water[...,None]
    return c.clip(.018,.98),h,(.23+.69*water-.13*green).clip(.08,.96),4.


def rainstone():
    """Polished underfoot and still wet. Leave the high grain above the film."""
    c,h,shine,metres=floodstone(526)
    wet=field.ease(shine+field.noise(644,2,53,1.19)*.17,.047,.36)
    # Calcium has filled most pits in this course. The surviving dark
    # specks follow the depressions without breaking up the reflected arch.
    body=field.noise(647,2,34,1.44)
    fissure=field.noise(648,5,141,1.63)
    grit=field.noise(649,47,733,1.17)
    fault=np.abs(body+.16*fissure+.013*grit)
    crack=np.exp(-fault*116)*field.ease(fissure,-1.26,.87)
    vein=np.exp(-np.abs(fissure+.34*body)*61)*np.exp(-fault*2.9)
    fault_line=np.maximum(crack,.75*vein)
    pool=field.ease(body-.21*fissure+.58*wet,-.38,.25)
    c=c*.51+np.array([.222,.194,.164],"f4")
    c*=1.-(.19*wet+.36*pool)[...,None]
    c*=1.-(.78*fault_line+.13*np.exp(-fault*14))[...,None]
    h=h*(1.-.989*np.maximum(pool,wet))*.38+.000054*field.noise(646,3,58,1.28)
    h-=fault_line*.0017
    return c,h,.55+.21*wet+.24*pool-.35*fault_line,metres


def carved(n=2048, seed=44):
    """The carved bands, 4 m along: wells within wells, flutes, a script for the fingers, knots of water, a moulding, a plain dressed strip."""
    S = 2
    im = Image.new("L", (n, n), 128)
    d = ImageDraw.Draw(im)
    ppm = n/4
    g = np.random.default_rng(seed)

    def row(top, high):
        return top*ppm, (top+high)*ppm
    y0, y1 = row(0, 1.)                                     # wells: arches that go down, one within another, a drop of light at the foot
    d.rectangle((0, y0, n, y1), fill=150)
    for i in range(8):
        cx, w, h = (i+.5)*n/8, n/16*.93, (y1-y0)*.86
        for k in range(6):
            q = 1-k*.165
            a = np.linspace(0, np.pi, 40)
            pts = [(cx+w*q*np.cos(t), y1-.05*ppm-h*q*.55-np.sin(t)**1.35*h*q*.45) for t in a]+[(cx-w*q*.72, y1-.05*ppm), (cx+w*q*.72, y1-.05*ppm)]
            d.polygon(pts, fill=(196, 112)[k % 2]-k*7)
        d.ellipse((cx-9, y1-.30*ppm, cx+9, y1-.10*ppm), fill=235)
    for t in (y0+6, y1-16):
        d.rectangle((0, t, n, t+12), fill=200)
    y0, y1 = row(1., 1.)                                    # flutes: hollow channels, a fillet between
    m = 32
    x = np.arange(n)
    f = np.abs(((x*m/n) % 1)-.5)*2
    A = np.asarray(im, "f4").copy()
    A[int(y0):int(y1)] = (70+130*np.clip((f-.05)/.80, 0, 1)**2.2)[None]
    im = Image.fromarray(A.astype("u1"))
    d = ImageDraw.Draw(im)
    y0, y1 = row(2., .5)                                    # script: strokes, hooks and dots, no two words alike
    d.rectangle((0, y0, n, y1), fill=140)
    for t in (y0+8, y1-22):
        d.rectangle((0, t, n, t+14), fill=205)
    x = 24
    while x < n-90:
        w = int(g.integers(46, 92))
        a, b = y0+44, y1-44
        k = int(g.integers(0, 5))
        d.line((x, a, x, b), fill=214, width=13)
        if k == 0:
            d.arc((x-w*.1, a, x+w*.9, a+w), 180, 40, fill=214, width=13)
        elif k == 1:
            d.arc((x-w*.2, b-w, x+w*.8, b), 0, 180, fill=214, width=13)
        elif k == 2:
            d.line((x, (a+b)/2, x+w*.7, a+10), fill=214, width=12)
            d.ellipse((x+w*.55, b-34, x+w*.55+22, b-12), fill=220)
        elif k == 3:
            [d.arc((x+4, a+q*36, x+4+w*.7, a+q*36+48), 250, 90, fill=214, width=12) for q in range(3)]
        else:
            d.line((x, b-6, x+w*.8, b-6), fill=214, width=13)
            d.line((x+w*.8, b, x+w*.8, a+50), fill=214, width=12)
        x += w+int(g.integers(16, 34))
    y0, y1 = row(2.5, .5)                                   # knots: two waters plaited
    d.rectangle((0, y0, n, y1), fill=132)
    X = np.linspace(-40, n+40, 900)
    c, r = (y0+y1)/2, (y1-y0)*.27
    for turn in range(2):
        for ph in ((0, np.pi) if not turn else (np.pi, 0)):
            Y = c+r*np.sin(X/n*2*np.pi*8+ph)
            for i in range(len(X)-1):
                over = np.cos(X[i]/n*2*np.pi*8+ph) > 0
                if over == bool(turn):
                    d.line((X[i], Y[i], X[i+1], Y[i+1]), fill=104, width=46)
        for ph in ((0, np.pi) if not turn else (np.pi, 0)):
            Y = c+r*np.sin(X/n*2*np.pi*8+ph)
            for w, v in ((32, 205), (10, 150)):
                for i in range(len(X)-1):
                    if (np.cos(X[i]/n*2*np.pi*8+ph) > 0) == bool(turn):
                        d.line((X[i], Y[i], X[i+1], Y[i+1]), fill=v, width=w)
    for t in (y0+4, y1-18):
        d.rectangle((0, t, n, t+14), fill=200)
    A = np.asarray(im, "f4").copy()
    y0, y1 = [int(v) for v in row(3., .5)]                  # a moulding: a round, a hollow, a fillet
    t = np.linspace(0, 1, y1-y0)
    A[y0:y1] = (128+70*np.where(t < .4, np.sin(np.pi*t/.4), np.where(t < .8, -.9*np.sin(np.pi*(t-.4)/.4), .6)))[:, None]
    y0, y1 = [int(v) for v in row(3.5, .5)]
    A[y0:y1] = 140
    H = field.blur(A, 1.6)/255*.075
    C, h, s, _ = marble(n,46)
    dip = np.clip(-field.cavity(H, 9), 0, 1.6)
    C = C*(1-.42*np.clip(dip, 0, 1))[..., None]*(.86+.9*(H-.03).clip(-.02, .03)/.075)[..., None]
    c, h, s = field.develop(C.clip(0, 1).astype("f4"), (H*.55+h*.35).astype("f4"), s, 4., "stone", .8)
    return whitened((c, h, s, 4.), .72, .63,(1.05,1.,.91))


def crystal(n=512, seed=9):
    """Welkynd: cloudy blue-white crystal, veined, brightest in its heart. It gives out its own light."""
    N = field.noise
    a, b, v = N(seed, 2, 10, 1.4, shape=(n, n)), N(seed+1, 6, 60, 1.1, shape=(n, n)), np.abs(N(seed+2, 3, 24, 1.2, shape=(n, n)))
    vein = np.exp(-(v/.10)**2)
    t = np.clip(.52+.16*a+.12*b, 0, 1)
    c = field.mix(np.array((.10, .34, .48), "f4"), np.array((.62, .90, .96), "f4"), t)
    # Parallel planes of cloudy mineral. Leave a hard dark refraction
    # band where a cut face turns and another internal plane takes over.
    y,x=np.mgrid[0:n,0:n]/n
    band=(x*5+.041*a+.123*y)%1
    crystal=np.where(band<.14,.29,np.where(band<.71,.53,1.))
    c = c*(.71+.29*crystal)[...,None]+(vein*.21)[...,None]
    return c.clip(0, 1).astype("f4"), (.004*b+.006*vein).astype("f4"), np.full((n, n), .9, "f4"), 1., None, (c*(.23+.77*t)[..., None]*crystal[...,None]**1.47*[.34,.64,.88]).clip(0, 1).astype("f4")


def track():
    """The reeds are taking the sides back. A one-metre walk is packed smoother."""
    from sheets import soil
    c,h,s,metres,_=soil.trodden(base=(144,137,131),dark=(78,74,68),pale=(177,171,161),seed=214)
    grain=field.noise(73,2,16,1.4,shape=h.shape)
    u=(np.arange(h.shape[1],dtype='f4')+.5)/h.shape[1]-.5
    verge=field.ease(abs(u)*metres+.081*grain,.27,1.02)
    bed=np.stack([field.blur(p,3) for p in c.transpose(2,0,1)],2)
    c=.54*bed+.46*field.blur(bed.mean(2),27)[...,None]+(c-bed)*(.46+.43*verge)[...,None]
    c*=1.-verge[...,None]*[.21,.044,.27]
    c*=.96+.04*grain[...,None]
    broad=field.blur(h,5)
    h=.24*broad+(h-broad)*(.17+.47*verge)
    s=np.clip(s+.16*(1.-verge),.08,.51)
    return c.clip(.005,.94),h,s,metres


def tufa(n=1024):
    """A metre of porous limestone under alternating wet and dry seasons.

    Old oyster sockets sit below the cracked surface. Small live colonies
    occupy damp hollows and leave rings in the softer mineral deposits.
    """
    g=np.random.default_rng(214)
    def noise(seed,a,b):
        return field.noise(seed,a,b,1.,shape=(n,n))
    bank=noise(104,2,13)
    weather=noise(105,5,54)
    flake=noise(106,14,131)
    grit=noise(107,45,407)
    damp=field.ease(.61*bank+.32*weather+.18*flake,-.73,1.21)
    skin=field.mix(np.array([.52,.465,.377],'f4'),np.array([.042,.066,.031],'f4'),damp)
    holes=np.clip((-grit-1.17)*.88,0,1)
    seams=np.exp(-((weather+.22*flake+.042*grit)*28)**2)
    grain=np.clip(.84+.15*grit+.091*flake-.4*holes-.33*seams,.19,1.24)
    height=.0018*weather+.00091*flake+.00029*grit-.0011*holes-.00072*seams
    shine=.19+.19*damp+.035*grit
    rims=np.zeros_like(height)
    bed=np.zeros_like(height)
    dome=np.zeros_like(height)
    # Wrapped footprints keep colonies continuous across both edges of the tile.
    for _ in range(266):
        x,y=g.integers(0,n,2)
        wet=damp[y,x]
        if wet<.29 and g.random()>.22:
            continue
        for j in range(g.integers(4,20)):
            u,v=g.normal([x,y],n*.018).astype(int)
            w=int(g.uniform(.003,.017)*n)+2
            a=g.uniform(-np.pi,np.pi)
            ca,sa=np.cos(a),np.sin(a)
            yy,xx=np.mgrid[-w:w+1,-w:w+1]/w
            X,Y=xx*ca-yy*sa,(xx*sa+yy*ca)*g.uniform(1.,1.75)
            theta=np.arctan2(Y,X)
            r=np.hypot(X,Y)*(1+.081*np.sin(5*theta+a)+.037*np.sin(13*theta))
            zone=np.ix_(np.arange(v-w,v+w+1)%n,np.arange(u-w,u+w+1)%n)
            lip=np.exp(-((r-.561)*7)**2)
            body=np.clip((.88-r)*3.7,0.,1.)
            relief=body*(.21+.063*np.cos(theta*17))+.63*lip
            rims[zone]=np.maximum(rims[zone],lip)
            bed[zone]=np.maximum(bed[zone],body)
            dome[zone]=np.maximum(dome[zone],relief*w/n*.61)
    stone=skin*grain[...,None]
    shell=np.array([.58,.49,.34],'f4')*(.19+.83*rims+.083*grit)[...,None]
    c=field.mix(stone,shell,bed)
    return c.clip(.006,.92).astype('f4'),(height+dome).astype('f4'),(shine+.17*rims).clip(0,1).astype('f4'),1.


def chased_silver(n=1024):
    """A pair of folded lilies per turn of the sheet, with a rubbed shoulder and tarnished foot."""
    y,x=np.mgrid[:n,:n].astype('f4')/n
    z=1-y
    phase=x*4*np.pi
    noise=lambda seed,lo,hi: field.noise(seed,lo,hi,1.,shape=(n,n))
    hammer=noise(68,22,91)
    pit=noise(70,82,225)
    scale=noise(74,2,11)
    # Engraver's cuts. Two incised channels run on either side of a rounded wire.
    def tool(distance):
        q=np.abs(distance)
        return np.exp(-(q/.007)**2)-.69*np.exp(-((q-.012)/.0037)**2)
    band=tool(z-.25-.038*np.cos(phase*2))
    band+=tool(z-.699-.049*np.cos(phase*2))
    for h in (.106,.18,.797,.87,.965):
        band+=tool(z-h)
    t=np.clip((z-.279)/.394,0,1)
    u=((x*2)%1-.5)*.5
    spread=.184*np.maximum(0.,np.sin(np.pi*t))**.68
    lobe=np.zeros_like(x)
    for w in (.98,.74,.26):
        lobe+=tool(np.abs(u)-w*spread)
    lobe*=np.maximum(0.,np.sin(np.pi*t))**.47
    scroll=tool(z-.14-.019*np.sin(phase*6))+tool(z-.833-.019*np.sin(phase*6))
    mask=np.maximum(0.,np.sin(np.pi*t))
    bosses=np.hypot(u*1.4,z-.47)
    relief=.0019*band+.0021*lobe+.0014*scroll+.0015*tool(bosses-.037)
    relief+=.0043*np.exp(-((u/.14)**2))*mask
    tarnish=np.clip(.32+.095*scale+.052*hammer+.018*pit-.31*band-.39*lobe+.47*np.exp(-8*z),0,1)
    rubbed=np.clip(1.-tarnish,0,1)
    C=field.mix(np.array((.042,.052,.043),'f4'),np.array((.68,.66,.56),'f4'),rubbed**1.6)
    C+=np.maximum(0.,scroll)[...,None]*[.21,.104,.022]
    C*=np.clip(.96+.026*pit+.042*hammer,.54,1.28)[...,None]
    height=relief+.00013*hammer+.000041*pit-.0014*tarnish
    return C.clip(.008,.98).astype('f4'),height.astype('f4'),(.06+.73*rubbed**2).astype('f4'),.81


def quartz():
    """A spent stone keeps the reflective planes, with no luminous core."""
    colour,h,shine,unit,_,cloud=crystal(seed=29)
    cold=colour*.31+cloud*.57
    return cold,h*.066,shine*(.24+.76*cloud[...,2]),unit


def fungus(n=256, seed=19):
    """Pale caps with a cold green light of their own, a tenth of a crystal's."""
    a, b = field.noise(seed, 2, 9, 1.4, shape=(n, n)), field.noise(seed+1, 8, 60, 1., shape=(n, n))
    c = field.mix(np.array((.16, .26, .20), "f4"), np.array((.44, .60, .48), "f4"), np.clip(.5+.2*a+.12*b, 0, 1))
    return c.astype("f4"), (.002*b).astype("f4"), np.full((n, n), .5, "f4"), 1., None, (c*np.array((.35, .62, .48), "f4")*(.8+.25*a)[..., None]).clip(0, 1).astype("f4")


def worn(n=1024, seed=71):
    """Dark limestone rubbed by hands for a thousand years: no crack left open, soft beds and pale fossils under a shine."""
    N = field.noise
    q = lambda k, a, b, c, **e: N(seed+k, a, b, c, shape=(n, n), **e)
    bed, cloud, fine, pit = q(0, 3, 40, 1.0, stretch=.7), q(1, 2, 9, 1.4), q(2, 60, 300, .5), q(3, 30, 120, .4)
    C = field.mix(np.array((.070, .078, .084), "f4"), np.array((.205, .212, .208), "f4"), np.clip(.45+.13*bed+.15*cloud+.10*fine, 0, 1))
    shell = field.ease(pit, 2.0, 2.5)
    C = field.mix(C, np.array((.30, .30, .27), "f4"), .6*shell)
    h = .0025*bed+.005*cloud+.0006*fine-.0006*shell
    return C.clip(0, 1).astype("f4"), h.astype("f4"), np.clip(.55+.12*cloud-.1*fine, .2, .9).astype("f4"), 3.2, None, None


def bindings(n=2048):
    """Four columns of hand-bound books. Spine, cut paper, front and rear boards."""
    y,x=np.mgrid[:n,:n].astype("f4")/n
    row=(4*y).astype(int)
    panel=(4*x).astype(int)
    u,v=x*4%1,y*4%1
    noise=lambda seed,lo,hi: field.noise(seed,lo,hi,.9,shape=(n,n))
    grain=noise(173,83,407)
    damp=noise(179,5,31)
    fold=noise(193,16,103)
    def line(z,width):
        return np.exp(-(z/width)**2)
    rim=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
    edge=line(rim-.078,.008)+.61*line(rim-.117,.004)
    gilt=np.array([.76,.45,.134])
    leather=np.array([[.187,.038,.019],[.035,.107,.099],[.107,.047,.019],[.07,.037,.086]])[row]
    wear=np.clip(.73*grain+.44*fold+.51*damp+.98*line(rim,.14),0.,1.)
    leather=leather*(1+.34*fold+.24*grain)[...,None]+wear[...,None]*[.127,.066,.024]
    x0,y0=u-.5,v-.5
    a=np.arctan2(y0,x0)
    stamp=line(np.hypot(x0,y0)-.164-.046*np.cos((4+row*2)*a),.009)
    stamp+=line(abs(x0)+abs(y0)-.314,.006)
    cords=line(np.sin((v-.135)*np.pi*(row+2)/.73),.104)
    spine=line(abs(x0)-.388,.018)+cords+.8*line(abs(y0)-.326,.008)
    # Bands of hammered gold, split lilies, starbursts and the sealed eye.
    # Each run of books uses the same tools on the shoulders but distinct
    # strikes on the joints. Wear breaks through to the brown skin.
    flower=line(np.hypot(x0*.46,y0)-.098-.021*np.cos(4*a),.011)
    reed=line(x0,.027)*field.ease(.26-abs(y0),0.,.024)
    for k in (-1,0,1):
        yl=y0+.091*k
        reed+=line(yl-.32*abs(x0),.009)*field.ease(.24-abs(x0),0.,.045)
    stars=line(abs(x0)*.42+abs(y0)-.133,.009)+line(np.hypot(.43*x0,y0)-.046,.009)
    eyes=line(np.hypot(.27*x0,y0)-.064,.01)+line(abs(y0)-.093+.29*abs(x0),.009)*field.ease(.28-abs(x0),.0,.04)
    spine+=np.choose(row,[flower,reed,stars,eyes])
    stamp=np.where(panel==3,stamp*.48+line(np.hypot(x0,y0)-.284,.009)+.41*stars,stamp)
    ink=np.where(panel==0,spine,stamp+edge)
    bead=line(abs(x0)-.34,.005)*line(np.sin(37*np.pi*v),.61)
    dent=line(np.abs(y0)-.318,.007)*line(np.sin(22*np.pi*u),.44)
    ink+=.83*bead+.65*dent
    score=noise(96,103,876)
    loss=field.ease(.68*fold+.43*grain+.36*score+.24*damp,1.15,2.21)
    leather*=np.clip(1.-.17*grain+.09*score,.43,1.32)[...,None]
    leather=field.mix(leather,[.31,.138,.052],loss*.65)
    # A blind-tooled frame survives where the surface gold flakes away.
    # The cracks wander across tooling and ground alike, widening near
    # the hinge. Concentrate dry rub on the shoulders and the spine ends.
    craze=line(fold+.22*grain,.109)*field.ease(score+.58*damp,-.22,1.01)
    rub=field.ease(.65*fold+.39*damp+.25*grain+.17*score+1.6*line(rim-.045,.072),.65,1.98)
    leather=field.mix(leather,[.43,.219,.079],rub*.72)
    leather*=1.-.61*craze[...,None]
    ink+=.51*line(abs(x0)-.374,.004)*line(np.sin(20*np.pi*v),.81)
    foil=np.clip(ink*(1.08+.11*fold-.12*score-.83*loss-.62*rub-.71*craze),0.,1.)
    c=field.mix(leather,gilt,foil)
    h=.00036*fold+.00019*grain+.0016*ink-.001*line(rim,.049)-.00083*craze-.00094*rub
    # Close, irregular parallel leaves, dark at the glued corners and offsets.
    stripes=np.sin(2*np.pi*(u*(34+row*3)+.106*fold+.24*np.sin(6*v)))
    hair=np.sin(2*np.pi*(u*(88+row*7)+.053*grain+.14*np.sin(4*v)))
    torn=line(np.sin(np.pi*(u*26+.067*fold+.035*score+.584*v)),.23)
    foxing=field.ease(fold+.67*grain+.41*score,1.42,2.43)
    threads=.15*stripes+.088*hair-.14*line(stripes+.83,.15)-.131*torn-.34*foxing
    paper=(.88+threads-.093*damp+.053*grain-.23*line(rim,.11))[...,None]*[.61,.433,.236]
    pages=(panel==1)&(abs(x0)<.404)
    c=np.where(pages[...,None],paper,c)
    h=np.where(pages,-.003+.0017*threads,h-.00049*loss)
    gloss=np.where(pages,.09,.28+.49*foil)
    return c.clip(0,1).astype("f4"),h.astype("f4"),gloss.astype("f4"),1.21


def books(n=2048, seed=61):
    """A wall of pressed books seen end on: spines and page edges in courses that sag and swell, damp at the joints. 2 m across."""
    g = np.random.default_rng(seed)
    C, H = np.zeros((n, n, 3), "f4"), np.zeros((n, n), "f4")
    hides = np.array([(.13, .050, .028), (.055, .058, .040), (.085, .062, .034), (.040, .050, .062), (.15, .10, .052), (.055, .028, .030), (.10, .085, .060), (.028, .030, .028)], "f4")
    yy, xx = np.mgrid[0:n, 0:n].astype("f4")
    ppm, y = n/2, 0
    fine = field.noise(seed+1, 60, 700, .5)
    while y < n:
        flat = g.random() < .62
        h = int(ppm*(g.uniform(.030, .075) if flat else g.uniform(.19, .27)))
        h = n-y if n-y-h < 40 else h
        x, end = 0, n
        while x < end:
            w = int(ppm*(g.uniform(.18, .30) if flat else g.uniform(.025, .075)))
            w = end-x if end-x-w < 26 else w
            a, b = slice(y, y+h), slice(x, x+w)
            u, v = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
            t, r = (v, u) if flat else (u, v)               # t across the book's thickness, r along it
            out = g.uniform(.0, .03)
            if g.random() < .5:                             # page edges between two boards
                lines = .5+.5*np.sin(t*g.uniform(60, 130)+2*np.sin(r*5+g.uniform(0, 6)))
                pg = np.array((.36, .30, .20), "f4")*g.uniform(.55, 1.05)
                c = pg*(.72+.28*lines)[..., None]
                bd = (t < .09) | (t > .91)
                hide = hides[g.integers(len(hides))]
                c = np.where(bd[..., None], hide, c)
                z = out+np.where(bd, .006, -.004+.0014*lines)
            else:                                           # a rounded spine with its cords
                hide = hides[g.integers(len(hides))]*g.uniform(.7, 1.35)
                z = out+.012*np.sqrt(np.clip(1-(2*t-1)**2, 0, 1))
                cord = np.zeros_like(r)
                for q in g.choice([(.2, .4, .6, .8), (.15, .85), (.3, .5, .7)], 1)[0] if False else ((.2, .4, .6, .8), (.15, .85), (.3, .5, .7))[g.integers(3)]:
                    cord += np.exp(-((r-q)/.022)**2)
                z = z+.004*cord
                c = hide*(.75+.35*cord)[..., None]*np.ones((h, w, 1), "f4")
                if g.random() < .22:
                    c = np.where((np.abs(r-.5) < .06)[..., None] & (np.abs(t-.5) < .3)[..., None], np.array((.30, .20, .07), "f4"), c)
            e = np.minimum(np.minimum(u*w, (1-u)*w), np.minimum(v*h, (1-v)*h))
            C[a, b] = c*np.clip(.25+e/9, 0, 1)[..., None]
            H[a, b] = z-np.clip(1-e/5, 0, 1)*.014
            x += w
        y += h
    C = C*(1+.18*fine)[..., None]
    wet = field.ease(field.noise(seed+4, 2, 9, 1.4), .1, 1.5)
    C = C*(1-.45*wet)[..., None]
    mould = field.ease(field.noise(seed+5, 5, 60, 1.2), 1.1, 2.)*.5
    C = field.mix(C, np.array((.16, .19, .14), "f4"), mould)
    c, h, s = field.develop(C.clip(0, 1).astype("f4"), field.blur(H, 1.).astype("f4"), (.10+.25*wet).astype("f4"), 2., "wood", .7)
    return c, h, s, 2., None, None


def land(seed=5):
    """For the pictures only: the marsh floor, where the game has its own ground."""
    N = field.noise
    big, mid, blade = N(seed, 2, 9, 1.4), N(seed+1, 8, 60, 1.), N(seed+2, 20, 500, .55, stretch=2.6)
    g = .55+.45*field.ease(.5*big+mid+.4*blade, -1.2, .9)
    C = field.mix(np.array((.060, .050, .034), "f4"), np.array((.055, .075, .026), "f4"), g)*(1+.24*blade*g+.10*mid)[..., None]
    return (*field.develop(C.clip(0, 1).astype("f4"), (.012*blade*g+.008*mid+.010*big).astype("f4"), (.14+0*g).astype("f4"), 3., "plaster", .7), 3., None, None)


def plain(t):
    return (*t[:4], None, None)


def whitened(t, level=.62, hold=.56, tint=(1.0, 1.0, .985)):
    """This people's stone is white: the recipe's own depth brings every pale sheet down to Skyrim's grey, so its level is set here, and its contrast eased as far."""
    c = np.asarray(t[0], "f4")
    y = c @ np.array((.2126, .7152, .0722), "f4")
    k = (np.maximum(y, .004)/y.mean())**(hold-1)*level/y.mean()
    grey = y[..., None]
    c = (grey+(c-grey)*.6)*k[..., None]*np.asarray(tint, "f4")
    return (np.clip(c, 0, .92), *t[1:4], None, None)


def seat_litter():
    """Silted reed tips above and the leaves of the old crown below."""
    reeds=strewn.strewn(strewn.Strewn(
        straw=((169,146,84),(151,122,68),(126,110,64),(98,84,48),(208,179,97)),
        dust=(87,76,48),seed=63))
    # The two half-metre clumps at lower right sit against the next riser.
    shed=leaf.leaf(leaf.Leaf(low=(61,42,31),high=(142,93,49),tip=(160,134,84),
                            stem=(68,53,22),size=1.49,full=.29,broad=.87,dry=.23,
                            form="lobed",flowers=0.,seed=106,
                            plants=("bush","grass","fern","palm","trails","posy","mat","mat2")))
    for i in (0,1,2,4):
        reeds[i][512:,512:]=shed[i][512:,512:]
    return _alpha(reeds)


ALL = dict(
    AyShed=seat_litter,
    AyLocks=lambda: _alpha(moss.moss(seed=59,low=(43,53,27),high=(145,154,73),dry=(109,88,56))),
    AyWash=lambda: _alpha(stains.stains(colours={'run-red':(68,73,39),'run-blue':(61,73,36),
                                                  'moss':(86,91,40),'moss-2':(73,84,49),
                                                  'slick':(85,89,54),'dry':(125,114,87)})),
    AyCodex=lambda: plain(bindings()),
    AyTrack=lambda: plain(track()),
    AyTufa=lambda: plain(tufa()),
    AyChased=lambda: plain(chased_silver()),
    AyQuartz=lambda: plain(quartz()),
    AyBark=lambda: plain(storm_bark()),
    AyRain=lambda: plain(rainstone()),
    AyFlood=lambda: plain(floodstone()),
    AyWhite=lambda: plain(marble()),
    AyPave=lambda: whitened(masonry.stone(masonry.of(WALL, base=(188, 194, 192), high=(.72, 1.05), long=(.7, 1.5), worn=.69, moss=.21, wet=.89, shine=.32, runs=0., gap=.003, deep=.006, corner=.013, chips=.54, seed=43)), .55, .56,(1.08,1.,.90)),
    AyTrim=carved, AyWelk=crystal, AyFox=fungus, AyBook=books, land=land,
    AyMetal=lambda: plain(metal.pair(metal.of(metal.BRONZE, green=.55, greencolour=(96, 140, 126)), metal.Metal(base=(150, 154, 160), bright=(214, 218, 224), skin=(84, 88, 96), blows=0., dents=.2, chased=.4, pits=.2, rub=.4, gloss=1.))),
    AyDark=lambda: plain(cliff.face(cliff.Face(ramp=((.028, .032, .036), (.105, .112, .118), (.235, .240, .236)), beds=3, bed=.25, runs=.25, run=(.03, .035, .04), shine=.30, contrast=.42, deep=.018, seed=12))),
    AySlate=lambda: plain(cliff.face(cliff.Face(scans=(("rock_01",1.),("rock_05",.41)),
        ramp=((.031,.032,.03),(.136,.128,.112),(.26,.267,.239)), beds=4, bed=.135,
        runs=.15, run=(.051,.054,.043), shine=.082, contrast=.58, deep=.0036,
        fine=.85, dust=.035, seed=379))),
    AyOrma=lambda: plain(cliff.face(cliff.Face(scans=(("rock_05", 1.), ("rock_01", .38)),
        ramp=((.025,.024,.022),(.117,.116,.107),(.235,.235,.22)), beds=0, runs=.65,
        run=(.028,.033,.030), shine=.32, contrast=.26, deep=.006, fine=.39, seed=62))),
    AyWorn=worn,
    AySilt=lambda: plain(plaster.plaster(plaster.Plaster(base=(128, 124, 112), under=(96, 92, 82), beneath="mud", trowel=0., wave=.012, drift=.12, flaked=0., fallen=0., cracks=.55, mends=0., shine=.3, seed=17))),
    AyCover=lambda: (*cliff.cover(3), None),
    AyLeaf=lambda: _leaf(leaf.leaf(FOLIAGE)),
    AyBrick=lambda: plain(masonry.stone(masonry.Stone(base=(146, 82, 58), pale=(178, 112, 82), joint=(120, 108, 92), others=(((120, 62, 46), .3), ((160, 104, 72), .2)), grain="rock_01", high=(.070, .078), long=(.21, .25), gap=.011, deep=.006, proud=.004, corner=.006, chips=.6, moss=.22, runs=.4, vary=.8, seed=51))),
    AyPlaster=lambda: plain(plaster.plaster(plaster.Plaster(base=(206, 170, 112), under=(150, 124, 92), beneath="brick", beneathcolour=(140, 80, 58), flaked=.22, fallen=.06, runs=.5, damp=.6, moss=.35, seed=53))),
    AyTile=lambda: plain(roof.roof(roof.Roof(base=(152, 74, 48), moss=.45, broken=.12, seed=55))),
    AyEmber=embers.embers,
    AyWood=lambda: plain(wood.timber(wood.Wood(base=(92, 68, 48), grey=.35, wear=.6, moss=.1, seed=57, tool="hewn"), n=2048)),
    AyPane=lambda: _pane(glass.window(glass.Window(pattern="lozenge", panes=(4, 6), seed=59))),
    AyFibre=lambda: _alpha(fibre.sheet(fibre.Fibre(straw=(142, 124, 82), age=.5, wet=.3))),
    AyCloth=lambda: _alpha(cloth.cloth(cloth.Cloth(seed=5))))


def _alpha(t):
    return (*t[:4], t[4] if len(t) > 4 else None, None)


_leaf = _alpha


def _pane(t):
    return (*t[:4], None, t[4])


def one(k):
    c, h, s, m, a, g = ALL[k]()
    field.save(OUT, k, c, h, s, m, alpha=a, glow=g)
    (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
    return k


def main(want=()):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [k for k in ALL if k in want or not want and not (OUT/f"{k}_d.png").exists()]
    with ProcessPoolExecutor(3) as ex:
        for k in ex.map(one, todo):
            print("painted", k, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
