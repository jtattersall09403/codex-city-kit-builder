"""Read-only dimensional bounds. Run from workshop root, Python standard library."""
import hashlib
import json
import math
from pathlib import Path

root = Path('cities/thorn')
indoor = root/'research/Physical/L1-01/Indoor'
desk = indoor/'DresCounter'
shelf = indoor/'DresLedgerShelf/compact'
district = root/'blocks/district.json'
def load(path):
    return json.loads(path.read_bytes())

for p in (district, root/'blocks/massing.py', root/'authority/assignments.json',
          desk/'Riana-room.json', shelf/'Riana-room.json', desk/'occupied.json',
          shelf/'occupied.json', shelf/'roomcheck/index.json',
          Path('kits/blackwood/homestead.py'), Path('kits/blackwood/shopfloor.py'),
          Path('kits/thornmarsh/house.py'), Path('kits/thornmarsh/thorn_rooms.py')):
    print(hashlib.sha256(p.read_bytes()).hexdigest(), p)
D = load(district)
p = D['plots']['Riana']
assert p['style']=='dres' and p['z']==D['spaces']['Hearing']['z']==19.2 and p['height']==8
assert '.061)' in (root/'blocks/massing.py').read_text()
sw,nw,ne,se,tail = p['footprint']['coordinates'][0]
assert sw == tail and sw[0]==nw[0] and nw[1]==ne[1] and sw[1]==se[1]
front,back,depth=ne[0]-nw[0],se[0]-sw[0],nw[1]-sw[1]
# Local x positive west, t positive south, (0,0) at the north edge midpoint.
A = front/2
b = (front-back)/depth
q = math.hypot(1,b)
ct = depth*(front+2*back)/(3*(front+back))
cx = b*ct/2
print(f'north centre EN {nw[0]+A:.6f} {nw[1]:.6f}, local centroid {cx:.6f} {ct:.6f}')
print(f'north/south/depth/skew {front:.6f} {back:.6f} {depth:.6f} {b:.6f}')
def bounds(z,m):
    # massing.bulk applies linear homothety about the centroid over 8 m.
    k=.061*z/p['height']
    t0=k*ct+m
    t1=depth-k*(depth-ct)-m
    # Sloped side x = intercept + b*t. Offset m strictly normal to each edge.
    intercept=-A+k*(A+cx-b*ct)+m*q
    right=A-k*(A-cx)-m
    return t0,t1,intercept,right

def interval(t,z,m):
    t0,t1,left,right=bounds(z,m)
    assert t0-1.e-8 <= t <= t1+1.e-8
    return left+b*t, right

def spans(z,m):
    t0,t1,_,_=bounds(z,m)
    def width(t):
        x,y=interval(t,z,m)
        return y-x
    return t0,t1,width(t0),width(t1),t1-t0,(t1-t0)*(width(t0)+width(t1))/2

units=load(shelf/'roomcheck/index.json')['agent']
assert math.isclose(units['radius'],32/70) and math.isclose(units['height'],128/70)
a=load(desk/'occupied.json')
s=load(shelf/'occupied.json')
r='HomeThorn_Riana'
u='HomeThorn_Ulvarys'
for trial in (a,s):
    assert len(trial[r]['stations'])==9 and len(trial[u]['stations'])==15
    assert trial[r]['clear'] and trial[u]['clear']
assert a[r]['lines']==s[r]['lines']
common = a[r]['stations'].keys() & s[r]['stations'].keys()
assert len(common)==8 and all(a[r]['stations'][k]==s[r]['stations'][k] for k in common)
print('base stations',sorted(common))
print('additional per trial',sorted(a[r]['stations'].keys() ^ s[r]['stations'].keys()))
print('Ulvarys separate trials',len(a[u]['stations']),len(s[u]['stations']))
dr=load(desk/'Riana-room.json')
sr=load(shelf/'Riana-room.json')
reserves={v['role']:v for v in sr['reserves']}
reserves.update({v['role']:v for v in dr['reserves']})
assert dr['fixedFurnishings'][0]['fulfills'][0]==reserves['reading desk']
radius,_,h=reserves['reader access']['extent']
radius/=2
print('screen radius/height',radius,h)
print('m z t_min t_max front_clear rear_clear depth_clear area')
for m in [0,.38,.50]:
    for z in [0,1.878,3.4,5.255,6.8,8]:
        print(f'{m:.3f} {z:.3f}',*(f'{v:.4f}' for v in spans(z,m)))

print('Opening budget at the front. m, z, width, third, spare after three 2.98 m bands, spare after engaged cap set')
dw=2*(.861+.095+.349/2)
ww=2*(.704+.095+.349/2)
for m in (.38,.50):
    for z,needed in [(3.4,dw+2*ww),(6.8,3*ww)]:
        w=spans(z,m)[2]
        print(m,z,*(round(v,4) for v in (w,w/3,w-3*2.98,w-needed)))
print('Inner cap widths door/window',dw,ww)
print('Exterior threshold projection',.035+.696/2,'beyond nominal line')
print('Half-spans for unchanged stock against 1.5 m entry corridor')
for role in ('reading desk','records chest','private container'):
    row=reserves[role]
    print(role,'full extent',row['extent'],'min centre offset',.75+row['extent'][0]/2)

print('Station and object bounds at original x anchored to north facade, before any stair or internal obstacles')
print('m, role, relative x interval shift required, relative depth shift required (m), retaining yaw')
def fit_box(name,x,t,z,w,d,H,m):
    low,high,L,R=bounds(z+H,m)
    # These dx bounds apply at the current depth only. A dt movement shifts xmin by b*dt.
    print(f'{m:.2f} {name:<29} {L+b*(t+d/2)+w/2-x:+.4f} {R-w/2-x:+.4f} {low+d/2-t:+.4f} {high-d/2-t:+.4f}')
for m in (.38,.5):
    for role in ('reading desk','records chest','private container'):
        row=reserves[role]
        x,y,z,_=row['position']
        fit_box(role,x,y+4.8,z,*row['extent'],m)
    for role,(x,y,z) in (a[r]['stations']|s[r]['stations']).items():
        fit_box(role,x,y+4.8,z,2*radius,2*radius,h,m)
    fixed=sr['fixedFurnishings'][0]
    X,Y,Z,yaw=fixed['pose']
    assert math.isclose(yaw,-math.pi/2)
    limits=[v['bounds'] for v in fixed['measurements']['assembled'].values()]
    lo=[min(v[0][j] for v in limits) for j in range(3)]
    hi=[max(v[1][j] for v in limits) for j in range(3)]
    fit_box('shelf envelope',X+(hi[1]+lo[1])/2,Y+4.8-(hi[0]+lo[0])/2,Z+lo[2],hi[1]-lo[1],hi[0]-lo[0],hi[2]-lo[2],m)

line=a[r]['lines']['rise0']
run=line[2][0]-line[1][0]
leg=line[1][0]-line[0][0]
assert math.isclose(run,4.727) and math.isclose(leg,.721)
span=run+2*(leg+radius)
print('straight flight lift, risers, rise, tread, run, end-inclusive length',3.4,19,3.4/19,run/18,run,span)
for m in (.38,.50):
    z=3.4+h+.009
    t0,t1,L,R=bounds(z,m)
    w=R-L-b*t1
    print('m, rear straight spare, longitudinal spare, last admissible far t for full-width axis-parallel stair envelope',m,round(w-span,4),round(t1-t0-span,4),round((R-L-span)/b,4))
    # Guard, side posts and trimmer exceed nominal 4.119 x 4 well.
    length=4.119+.046/2+.646+radius
    width=2*(2.071+.18/2)
    service=max(st[1]+4.8+radius for name,st in a[r]['stations'].items()
                if name in ('arrival','reader access','visitor access','counter reading edge access'))
    print('m, two-flight core + socket lengths, post width, spare at rear, spare depth after lower service points at historical offsets',m,round(length,4),round(width,4),round(w-length,4),round(t1-width-service,4))
    print('max side allowance beside stair at back, minus minimum actor diameter',round(w-length-2*radius,4))
    print('max gap behind front stations if back-aligned, minus actor diameter',round(t1-width-service-2*radius,4))

print('Straight 19-rise flight. nominal soffit, assumed extra, first riser blocked, latest opening from first riser with actor radius')
for soffit in [3.4-.164-.271/2,3.4-.198-.19/2,2.736]:
    for extra in (0,.032):
        n=next(i for i in range(1,20) if i*3.4/19+h+extra>soffit)
        print(round(soffit,4),extra,n,round((n-1)*run/18-radius,4))
print('Straight endpoint-specific depth test. m, spare ground-north, spare ground-south')
for m in (.38,.5):
    ng,sg,*_=bounds(1.846,m)
    nu,su,*_=bounds(3.4+1.846,m)
    print(m,round(su-ng-span,5),round(sg-nu-span,5))
short=4.461
first=-short/2-.069+short/36
last=min(3.2-.917,short/2-.069+.721)
print('Two-bay predecessor run, foot x, landing x, diagnostic end-inclusive length',short,first,last,last-first+2*radius)
print('First tread/landing actor overhangs from edge, previous n=2 offsets',radius-short/36,radius-(last-(short/2-.069)))
for m in (.38,.5):
    W=spans(5.255,m)[3]
    print('short, full endpoint offsets, minimum compressed equal offset for flush actor boxes, max available equal offset at rear',m,
          round(W-short-2*(leg+radius),4),radius,round((W-short)/2-radius,4))
# Joint translation for each predecessor group before accounting for other furniture.
print('m group, minimum movement toward rear, minimum correction toward centre at that rear shift')
for m in (.38,.50):
    for group,roles in [('desk',['reading desk','reader access','counter reading edge access']),
                        ('chest',['records chest','visitor access']),
                        ('archive',['private container','archive access'])]:
        dy=0
        west=-math.inf
        east=math.inf
        fore=math.inf
        for role in roles:
            row=reserves[role]
            x,y,z,a=row['position']
            w,d,H=row['extent']
            low,high,L,R=bounds(z+H,m)
            dy=max(dy,low+d/2-(y+4.8))
            fore=min(fore,high-d/2-(y+4.8))
            west=max(west,L+b*(y+4.8+d/2)+w/2-x)
            east=min(east,R-w/2-x)
        assert dy <= fore and west+b*dy <= east
        print(m,group,round(dy,5),round(max(west+b*dy,min(0,east)),5))
print('desk user vs reserve, depth overlap, user vs actual nearest measured front, depth gap')
reserve=reserves['reading desk']
edge=reserves['counter reading edge access']
ded=dr['fixedFurnishings'][0]
assert ded['pose'][3]==math.pi
max_y=ded['pose'][1]-min(g['bounds'][0][1] for g in ded['measurements']['assembled'].values())
print(round(reserve['position'][1]+reserve['extent'][1]/2-edge['position'][1]+radius,6),round(edge['position'][1]-radius-max_y,6))
