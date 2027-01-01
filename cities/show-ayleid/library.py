"""The split dome at Gandranen. A fern path over the fallen half, two galleries and the stacks below."""
import math

import numpy as np

import ground
import bays
import sets
import works_ay as W
import library_ay as L
from library_ay import book_door
from halls import Halls, Place

G = .95                                                     # the island's top


def reading(P, G):
    P.add(sets.reading(), at=(0, 0, G+5.))
    for word,x,y,turn,why in (
            ("chest",-2.85,1.48,-.12,"Stormhold scholars keep their dry wrappings beside the path"),
            ("urn",2.87,3.1,1.79,"a lidded jar keeps the salvaged rolls away from the wet stone")):
        key,make,_,role,top,size,tried=sets.PIECES[word]
        P.thing("salvage-"+word,key,make,x,y,G+5.,turn,role=role,top=top,
                size=size,why=why,tried=tried)


def heap(x, y):
    """Reading floor, rubble slope and side cut. Heights are relative to G."""
    def ease(t):
        t = min(max(0.,t),1.)
        return t*t*(3.-2.*t)

    if y >= 0.:
        return 5.*(1.-ease((math.hypot(x,y)-8.18)/.54))
    front = ease(1.+y/16.75)
    width = 8.18-.23*y
    # Let the east shoulder run out in talus below the blind arch.
    # The reading floor and the jamb keep their original datums.
    toe = ease((x-7.9)/1.6)*ease(-y/1.25)*ease((y+11.)/4.)
    run = .54-.22*y+toe*(2.12+.48*math.sin(2.*y)+.24*math.sin(4.*x+y))
    fade = 1.-ease((abs(x)-width)/run)
    shoulder = ease(abs(x-L.trail(y))/1.43)
    wave = .23+.086*math.sin(2.23*x-y)+.13*math.cos(.85*y+.51*x)
    level = 5.*front+wave*shoulder*math.sin(math.pi*front)
    side, out = L.passage(x,y)
    # The channel is a little wider than the doorway so that even the
    # corners of the adjacent facets stay below the entrance threshold.
    cut = ease((abs(side)-1.39-.18*(1.-ease(out-1.)))/1.32)
    return level*fade*(1.-ease((out+1.66)/.94)*(1.-cut))


def outside():
    P = Place("Library")
    spalls=L.Mesh()
    P.put("AyHalfDome",lambda:L.shell(spalls=spalls),0,0,G)
    P.put("AyTornCourses",lambda:spalls,0,0,G)
    for hand in (-1,1):
        end="East" if hand==1 else "West"
        P.put("AySplitPier"+end,lambda hand=hand:L.split_pier(hand),0,0,G)
        P.put("AyShellBreak"+end,lambda hand=hand:L.exposed_end(hand),0,0,G)
        for k in range(3):
            P.put(f"AyCleftRoots{end}{k}",lambda hand=hand,k=k:L.shell_roots(hand,index=k),0,0,G)
    deck,grid = L.slope(heap)
    P.put("AyDomeBank",lambda: deck,0,0,G)
    import fall_ay
    fall_ay.scatter(P,grid)
    for side,hand in (("West",-1),("East",1)):
        P.put("AyClay"+side,lambda hand=hand:L.washout(grid,hand),0.,0.,G)
    for j in range(20):
        P.put(f"AyGore{j}",lambda j=j:L.web_edge(j),0.,0.,G,j*math.pi/20)
        if j<5 or j>=15:
            P.put(f"AyRaisedWeb{j}",lambda j=j:L.carved_web(j),0.,0.,G,j*math.pi/20)
    for j in range(4):
        P.put(f"AyLitter{j}",lambda j=j:L.margin(grid,j),0.,0.,G)
    P.put("AyClayToe",lambda:L.outwash(grid),0.,0.,G)
    P.shelf_tops = []
    lessons = [
        ("01B236","09E2A8","Breathing Water and Oakflesh"),
        ("01B011","0A270F","The Black Arts On Trial and Muffle"),
        None,
        ("02F83B","01AFCC","Catalogue of Armor Enchantments and Reality & Other Falsehoods"),
        ("01AFCD","0A26E3","The Lunar Lorkhan and Stoneflesh"),
    ]
    for i,a in enumerate((math.pi/2+.6*j for j in range(-2,3))):
        dx,dy=math.cos(a),math.sin(a)
        yaw=a+math.pi/2
        bottom=G+5.
        P.put("AyReadingGallery",L.gallery,0,0,bottom,a-math.pi/2)
        P.put("AyBalconySpring",L.bracket,6.7*dx,6.7*dy,bottom,yaw)
        # The central lower bay is the surviving press with its own inventory.
        if i!=2:
            x,y=7.26*dx,7.26*dy
            P.put("AyLowerPress",lambda: W.cabinet(3.28,2.78,.52,5),x,y,bottom,yaw)
            P.put(f"AyLowCodices{i}",lambda i=i:L.codices(3.28,2.78,5,i,(2,)),x,y,bottom,yaw)
            key=f"teaching-shelf-{i}"
            height=.16+2*(2.78-.36)/5
            P.shelf_tops.append(dict(id=key,role="top",position=[7.01*dx,7.01*dy,bottom,yaw],
                                     extent=[2.87,.4,height],top=height,built=True))
            first,second,title=lessons[i]
            P.goods(key,["Skyrim.esm:"+first,"Skyrim.esm:"+second],title,"papers","few")
            P.put(f"AyShelfDrift{i}",lambda i=i:L.drift(i),x,y,bottom,yaw)
        x,y=5.86*dx,5.86*dy
        P.put("AyLibraryCanopy",L.canopy,x,y,bottom+3.15,yaw)
        P.put("AyLibraryVaultRib",L.vault_rib,0,0,G,a)
        if i in (0,4):
            P.put(f"AyTornArch{i}",lambda i=i:L.torn_arch(-1 if i==0 else 1),0,0,G,a)
            P.put(f"AyKeyHaunch{i}",lambda i=i:L.haunch(-1 if i==0 else 1),x,y,bottom+3.15,yaw)
            P.put(f"AyIndexKey{i}",lambda i=i:L.pendant(-1 if i==0 else 1),x,y,bottom+3.15,yaw)
            P.put(f"AyTornLip{i}",lambda i=i:L.fractured_lip(-1 if i==0 else 1),0,0,G,a)
        if i in (0,1,4):
            P.put(f"AyPressClimber{i}",lambda i=i:L.shadow(i),x,y,bottom,yaw)
        P.put("AyUpperPress",lambda: W.cabinet(2.93,2.48,.52,5),x,y,bottom+3.15,yaw)
        P.put(f"AyUpperCodices{i}",lambda i=i:L.codices(2.93,2.48,5,i+5),x,y,bottom+3.15,yaw)
    # Just three books survived on the fallen masonry.
    for i,(y,side,item) in enumerate([(-13.,1,"Skyrim.esm:01ACFD"),(-9.,-1,"Skyrim.esm:01B019"),(-4.,1,"Skyrim.esm:01AFB3")]):
        x = L.trail(y)+1.36*side
        z = G+L.height_at(grid,x,y)-.185
        key = f"shelf-slide-{i}"
        P.put("AyShelfEnd",L.shelf_end,x,y,z)
        P.shelf_tops.append(dict(id=key,role="top",position=[x,y,z,0.],
                                 extent=[.64,.5,.56],top=.56,built=True))
        P.goods(key,[item],"A rain-wet book lies on a broken block.","papers","few")
    reading(P,G)
    P.stands = {"reading": (0., 1., G+5.)}
    P.put("AyStairHood",L.stair_hood,0,0,G)
    P.put("AyBrokenShoulder",L.return_wall,0,0,G)
    turn = math.pi-.55
    P.put("AyEastRespond",L.east_respond,7.1,-8.,G,turn)
    P.put("AyPaperGate",L.throat,7.1,-8.,G,turn)
    P.put("AyIndexCrown",L.door_crown,7.1,-8.,G,turn)
    for hand in (-1,1):
        end="Left" if hand==1 else "Right"
        P.put("AyIndexJamb"+end,lambda hand=hand:L.gate_jamb(hand),7.1,-8.,G,turn)
    import bloom_ay as bloom
    P.put("AyIndexRoots",lambda: bloom.hanging(7,3.64,1.97),7.1,-8.,G+4.69,turn)
    P.put("AyIndexGravel",lambda: L.verge(grid),0.,0.,G)
    P.put("AyBookDoor",book_door,7.1,-8.,G+.02,turn)
    P.doors.append(dict(slot="ayleid/library",base="AyBookDoor",at=[7.1,-8.,G],turn=turn,
                        to="BookTunnels",says="into the stacks"))
    soil = ground.sampler("library")

    # Remains of an outlying walk. The western break is low enough to
    # read the silhouette of the shell behind it from the island shore.
    def remnant(h,i):
        m=W.column(5.6,.36,h,i,.5 if i==0 else 0,torn=True)
        for rows in m.parts.values():
            for p,_,c,_ in rows:
                x,y,z=p.transpose(2,0,1)
                drip=.5+.5*np.sin(12*x+3*y+i+z*.4)
                wet=(.39+.53*drip)*(.42+.54*np.exp(-z/.74))
                c*=1.-wet[...,None]*[.88,.72,.92]
        return m
    for i,(x,y,h,t) in enumerate(((-11.6,1.4,3.1,.4),(-12.8,-5.3,1.65,1.3),
                                  (12.2,1.5,3.3,2.2),(-10.4,5.2,1.4,3.),(11.4,7.4,0.,.1))):
        P.put(f"AyLibraryColumn{i}",lambda h=h,i=i: remnant(h,i),
              x,y,soil(x,y)-.11,t)
    for i,a in ((1,.86),(2,1.98)):
        P.put(f"AyLibraryRoot{i}",lambda i=i: W.drape(5,i,(2.6,6.5),.85),
              8.66*math.cos(a),8.66*math.sin(a),G+6.64,a+math.pi/2)
    P.put("AyDrums3",lambda: W.drums(3,.33),10.2,-13.5,soil(10.2,-13.5)-.08,-.5)
    P.put("AyRubble11",lambda: W.rubble(2.7,16,11,big=.83),-11.5,-.2,soil(-11.5,-.2)-.09)

    g = bays.rng("library-planting")
    def plant(key,kind,x,y,h,w):
        x,y = round(x,2),round(y,2)
        z = soil(x,y)
        if z < .026 or math.hypot(x,y)<9.6:
            return
        if y < -6 and abs(x)<2.85 or abs(x-7.1)<2.8 and -13.<y< -6.:
            return
        if y< -8 and abs(x-5.7-.54*(y+10.4))<1.7:
            return
        if y < -7. and h>2.3 and abs(x)<23.:
            return
        if L.height_at(grid,x,y)>.025:
            return
        P.plants.append(dict(id=key,kind=kind,at=[x,y,round(z,3)],tall=round(h,2),wide=w))

    # Ferns root between wet courses on the low banks. Use the actual
    # facet height, between fallen ribs and clear of the path.
    # Two silt pockets either side of the fallen rib. Leave room for the
    # full arch of the fronds on both sides of the coping.
    pockets={60:(1.30,-4.10),68:(1.76,-4.19),90:(2.02,-7.38),64:(3.81,-7.98)}
    # Test the full frond radius against each fallen rib in its local
    # frame. A fern rooted under a rib can otherwise reappear in several
    # disconnected pieces across the moulding.
    ribs=[(x,y,math.cos(a),math.sin(a),*P.PIECES[key].bounds())
          for key,x,y,z,a in P.refs if key.startswith("AyTornRib")]

    def clear(x,y,r):
        for u,v,c,s,lo,hi in ribs:
            dx,dy=(x-u)*c+(y-v)*s,(y-v)*c-(x-u)*s
            if math.hypot(max(lo[0]-dx,0.,dx-hi[0]),max(lo[1]-dy,0.,dy-hi[1]))<r:
                return False
        return True

    for i in range(115):
        y = g.uniform(-15.6,-.65)
        x = L.trail(y)+(-1 if i%2 else 1)*g.uniform(1.7,7.78)
        x,y=pockets.get(i,(x,y))
        side,out = L.passage(x,y)
        if abs(side)<2.45 and out> -1.9:
            continue
        h = L.height_at(grid,x,y)
        if h < .055:
            continue
        tall=round(g.uniform(.51,.91),2)
        if not clear(x,y,1.25*tall):
            # Search outward in the same strip of wet silt. Keep the
            # original random stream for the rest of the island.
            for j in range(1,33):
                a=(i+j)*2.4
                r=.36*math.sqrt(j)
                u,v=x+r*math.cos(a),y+r*math.sin(a)
                if not (-15.6<v<-.65 and 1.7<abs(u-L.trail(v))<7.78):
                    continue
                side,out=L.passage(u,v)
                if abs(side)<2.45 and out> -1.9:
                    continue
                if L.height_at(grid,u,v)>=.055 and clear(u,v,1.25*tall):
                    x,y,h=u,v,L.height_at(grid,u,v)
                    break
            else:
                continue
        P.plants.append(dict(id=f"slide-{i}",kind="fern",at=[x,y,G+h],
                             tall=tall,wide=1.36,
                             fixture="joint",why="Wet silt between the blocks catches spores."))
    for i in range(355):
        a,r = g.uniform(.05,math.pi),g.uniform(24.,53.)
        x,y = r*math.cos(a),r*math.sin(a)
        kind,h,w = (("tree",12.6,8.),("slim",10.,5.),("banana",8.,4.),
                    ("tree",11.,7.),("tallpalm",16.,11.))[i%5]
        plant(f"grove-{i}",kind,x,y,h*g.uniform(.74,1.),w)
    for i in range(300):
        a,r = g.uniform(0.,math.tau),g.uniform(10.,23.)
        kind,h,w = (("fern",.58,1.1),("leafy",1.17,1.),("shrub",1.43,1.27))[i%3]
        plant(f"reed-{i}",kind,r*math.cos(a),r*math.sin(a),h,w)
    return P


def inside():
    import deposits_ay as D
    import reach_ay
    h = Halls("BookTunnels", mix=dict(plain=3, arch=4, niche=1, begun=.001), seed=5, ceilings=dict(coffer=10, broken=.4))
    pi = math.pi
    import aisles_ay as A
    import bloom_ay as B
    # The old wall positions are the backs of the shelves. Only level
    # courses are reserved for real books. All sides use the same datum.
    h.shelf_tops = []
    def titles(key,x,y,z,t,row,width,ids,why):
        height = .19+.45*row
        key = "shelf-"+key
        h.shelf_tops.append(dict(id=key,role="top",position=[x-.227*math.sin(t),y+.227*math.cos(t),z,t],
                                 extent=[width-.32,.414,height],top=height,built=True))
        h.goods(key,["Skyrim.esm:"+id_ for id_ in ids],why,"papers","some")

    # The upper aisle gathers the histories of the lands around the marsh.
    # Beyond it the scribes kept vellum rolls, then the old clay archive.
    strata = (
        (-27.,5.,2.5,0.,"books",0,(.96,.94),(),{}),
        (-24.5,5.,2.5,0.,"books",0,(.94,.66),(-1,),{1:2}),
        (-22.,5.,2.1,.9,"books",0,(.43,.98),(),{}),
        (-19.9,4.1,2.8,0.,"books",-1,(0.,.96),(),{1:1}),
        (-17.1,4.1,3.1,1.35,"rolls",0,(.97,.65),(),{}),
        (-14.,2.75,3.1,1.35,"rolls",0,(.37,.84),(),{}),
        (-10.9,1.4,2.8,0.,"rolls",1,(.96,0.),(),{}),
        (-8.1,1.4,3.2,1.4,"clay",0,(.56,.91),(),{}),
        (-4.9,0.,2.9,0.,"clay",0,(.96,.4),(),{}))
    for i,(y,z,d,dz,layer,branch,full,lost,clear) in enumerate(strata):
        for word,part in A.members(d,dz,layer,i,branch,fullness=full,failed=lost,clear=clear,
                                   setback=1.24 if i==0 else 0.).items():
            if dz and word=="Flight":
                part=L.archive_steps(d,dz,i)
            h.put(f"AyArchive{i}{word}",lambda part=part:part,0,y,z)
    titles("ruins",1.4,-23.25,5.,pi/2,2,2.385,["01AD09","01ADB4","01B22F"],
           "Last King of the Ayleids, Treatise on Ayleidic Cities and Antecedants of Dwemer Law")
    titles("marsh",1.4,-18.5,4.1,pi/2,1,2.685,["01AFD7","01ACE7","01AFFC","01ACE8"],
           "all four volumes of the Argonian Account")
    h.put("AyTombSill",D.sill,0,-2.)
    h.put("AyGateLily",D.lintel_gem,0,-2.,0.,pi)
    h.put("AyCourtReveal",A.court_reveal,0,-2.,0.,pi)
    h.light((0,-2.36,3.13),(.32,.8,1.),74,5.2,"crystal over the tomb gate")
    h.put("AyArchiveEntry",lambda:A.wall(2.8,3.6),-1.4,-27.,5.)
    h.put("AyBookDoor",book_door,0,-26.6,5.02)
    h.put("AyTuskDoor",lambda:W.tusk_arch(1.7,2.9,.42,.9,drop=False),0,-26.5,4.98)
    h.doors.append(dict(slot="ayleid/library/in",base="AyBookDoor",at=[0,-26.6,5.],turn=0.,to="outside",says="out to the reeds"))

    for s,y,z,layer,name in ((-1,-18.5,4.1,"books","old reading room"),(1,-9.5,1.4,"rolls","side burrow")):
        x = s*9.4
        tag = layer.title()
        h.zones.append(dict(zone=name,lo=[x-2.76,y-2.76,z],hi=[x+2.76,y+2.76,z+3.6]))
        h.put("AyReadingFloor",D.landing,x,y,z)
        for dx in (-1,1):
            for dy in (-1,1):
                h.put("AyReaderCoffer",lambda:B.relief(2.96),x+1.5*dx,y+1.5*dy,z+3.59,dy*pi/2)
        for k in range(2):
            clear = {1:1+k} if s<0 else {}
            for word,part in A.members(2.5,0.,layer,12+k,fullness=(.88,.49 if k else .95),
                                       failed=(-1,) if k and s<0 else (),clear=clear).items():
                h.put(f"AyArm{tag}{k}{word}",lambda part=part:part,s*(1.4+k*2.5),y,z,-s*pi/2)
        for a in (-1,1):
            h.put("AyReadingLintel",A.gateway,s*(3.9+a*2.5),y-1.4*a*s,z+A.SPRING,a*s*pi/2)
        for u,v,angle in ((-3.,-3.,0.),(3.,3.,pi),(3.*s,-3.*s,s*pi/2)):
            for j in (0,1):
                h.put("AyArchiveNiche",A.wall,x+u+j*3*math.cos(angle),y+v+j*3*math.sin(angle),z,angle)
        for j in (-1,1):
            h.put("AyArchiveReturn",lambda:A.wall(1.6),x-s*3,y+s*(3. if j>0 else -1.4),z,-s*pi/2)
    titles("travels",-2.65,-17.1,4.1,pi,1,2.385,["01B22D","01AFF3","01AFC0"],
           "Ancestors and the Dunmer, Ahzirr Traajijazeri and A Dance in Fire, v1")
    titles("sky",-5.15,-17.1,4.1,pi,2,2.385,["0EB090","0FF227","083B3B"],
           "Olaf and the Dragon, Atlas of Dragons and The Wispmother")

    for i,(x,y,t,items,why) in enumerate((
            (-9.4,-15.78,pi,["0ED04F","01ACE4","086EFB"],"The Third Era Timeline, 2920 Evening Star and Mythic Dawn Commentaries 4"),
            (-12.15,-18.5,-pi/2,["0F68AD","09DE3D","01B000"],"The Nightingales Vol. 2, The Dreamstride and The Rear Guard"))):
        h.thing(f"case-{i}",f"AyReaderPress{i}",lambda i=i:A.cabinet(1.86,31+i),
                x-.23*math.sin(t),y+.23*math.cos(t),4.1,t,role="store",top=(1.47,.4,.64),size=(1.86,.46,2.03),
                why="a press uncovered by scholars, the second board still dry",tried="held shelves are timber")
        h.goods(f"case-{i}",["Skyrim.esm:"+key for key in items],why,"papers","some")

    h.put("AyReedRelief",A.reed_panel,-10.9,-21.5,4.1)
    h.put("AySplitBrow",A.drowned_brow,12.4,-8.,1.4,pi/2)
    h.put("AyReedRelief",A.reed_panel,12.4,-11.,1.4,pi/2)
    h.thing("reading-stand","AyReaderStand",A.lectern,-10.46,-20.02,4.1,-.39,
            top=(.56,.47,1.04),size=(.82,.625,1.04),why="the last dry place for a reader beside the bench",
            tried="held lecterns have a sloping surface")
    h.goods("reading-stand",["Skyrim.esm:0A26E6"],
            "Spell Tome: Waterbreathing, an Adept Alteration tome alone on the desk","papers","few")
    h.light((-10.32,-20.2,5.66),(.63,.89,1.),28,3.8,"paired welkynds on the reading stand")
    for i,(a,w) in enumerate(((.34,"scrolls"),(.5,"soul gems"),(.66,"gold"))):
        h.held(f"brother-{i}","tied sack","store",dict(against="e",**{"in":"zone:side burrow"},along=a),
               "a brother's abandoned pack of "+w,owner="the three brothers",must=True)
    h.goods({"against":"n","in":"zone:side burrow","along":.73},
            ["Skyrim.esm:0218F2",sets.GOLD,"Skyrim.esm:02E4E5","Skyrim.esm:02E4E3"],
            "the fallen scroll, gold and two soul gems from the packs","stores","some","the three brothers",wide=1.8)
    h.thing("reader","AyBench",W.bench,-8.42,-20.93,4.1,role="seat",size=(1.6,.46,.44),
            why="a seat for scholars",tried="timber seats rot in the ruins")
    for i,(x,y,t) in enumerate(((8.39,-6.84,pi),(10.72,-12.2,0.))):
        h.thing(("lost-press","buried-side")[i],f"AyVellumPress{i}",
                lambda i=i:A.press(1.8,"rolls",15+i,.58 if i else .53,portable=True),x,y,1.4,t,role="store",size=(1.8,.46,2.03),
                why="scroll niches in the brothers' refuge",tried="no held press fits this stone library")
    for i,(x,y,z,t) in enumerate(((-1.,-24.49,6.9,-pi/2),(1.,-19.88,6.02,pi/2),
                                  (-1.,-14.,4.6,-pi/2),(-1.,-9.5,3.35,-pi/2),(1.,-4.9,1.91,pi/2),
                                  (-3.9,-19.89,6.01,0.),(3.9,-8.11,3.34,pi),
                                  (-11.12,-15.61,6.05,pi),(12.31,-9.5,3.24,pi/2),
                                  (7.45,-12.39,3.36,0.))):
        if i<5:
            h.put("AyShelfBracket",A.bracket,x,y,z,t)
        h.put("AyWelkWall",W.lamp_wall,x,y,z,t)
        h.light((x-.54*math.sin(t),y+.54*math.cos(t),z+.27),(.64,.82,1.) if i>=3 else (1.,.66,.37),42,5.2,"welkynd at the spring of the archive vault")
    h.light((0,-26.28,7.15),(1.,.86,.69),105,6.5,"day coming through the slatted door",True)
    h.room(0, 0, 1, 2, name="tomb door").room(-1, 2, 3, 5, high=6., name="finished hall")
    h.hall(0, 7, 1, 1).room(-1, 8, 3, 4, high=6., name="last hall")
    h.hall(2, 4, 1, 1).room(3, 3, 3, 3, name="half-cut hall")
    h.open((0, 1), (0, 2), "wide"), h.open((0, 6), (0, 7), "door"), h.open((0, 7), (0, 8), "door"), h.open((1, 4), (2, 4), "door")
    h.wall((0, 0), "s", "door"), h.wall((0, 11), "n", "arch")
    for i, j in ((3, 3), (4, 3), (5, 3), (3, 5), (4, 5), (5, 5), (5, 4), (3, 4)):
        h.set(i, j, ceil="raw" if i > 3 else "plain")
        for s, on in (("s", j == 3), ("n", j == 5), ("e", i == 5), ("w", i == 3 and j != 4)):
            if on:
                h.wall((i, j), s, "raw" if i == 5 or (i, j) == (4, 5) else "begun")
    h.set(4, 4, ceil="raw"), h.set(5, 4, ceil="raw")
    for j in (3, 5):
        h.wall((-1, j), "w", "niche"), h.wall((1, j), "e", "grate") if j != 4 else None
    h.wall((-1, 10), "w", "niche"), h.wall((1, 10), "e", "niche")
    for c, s in (((0, 0), "e"), ((-1, 2), "s"), ((1, 6), "n"), ((-1, 6), "n"), ((3, 5), "w"), ((-1, 8), "s"), ((1, 8), "s"), ((-1, 11), "n"), ((1, 11), "n")):
        h.lamp(c, s)
    h.finish()
    h.bearing(*[(i,j) for i,j,f in h.cells])
    h.thing("throne", "AyThrone", W.throne, 0, 31.32, 0, math.pi, role="seat", size=(1.9, 1.7, 2.9), why="the Fenlord sits here", tried="held high seats are timber or Dunmer")
    h.light((0,31.35,2.51),(.38,.77,1.),10,5.2,"crystal in the Fenlord's throne")
    h.thing("fenlord", "AyCoffer", W.coffer, 0, 33.7, 0, math.pi, role="container", size=(1.2, .7, .75), why="glass arms and gold, behind his throne", tried="held ayleid reliquary: a record only")
    for q in (-1, 1):
        h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 10.5), h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 16.5), h.put("AyColumnHall6", lambda: W.column(6., .32), q*2.3, 28.5)
        h.thing(f"tomb-{q}", "AyTomb", W.tomb, q*3.25, 14.25 if q>0 else 13.5, 0, q*math.pi/2, role="container", size=(3.1, 1.75, 1.35), why="his captains", tried="the game's stone coffins are Nordic")
    for i, (x, y, t) in enumerate(((-3.6, 25., -math.pi/2), (3.6, 25.4, math.pi/2))):
        h.thing(f"seat-{i}", "AyBench", W.bench, x, y, 0, t, role="seat", size=(1.6, .46, .44), why="a place for a court that never came", tried="held benches are timber", top=(1.4, .4, .44) if i else None)
    h.goods("seat-1", ["Skyrim.esm:0319E3", "Skyrim.esm:063B45"], "a cup and one garnet, set out for a guest", "offerings", "few")
    h.put("AyRubble12", lambda: W.rubble(1.8, 20, 12, big=.7, offcuts=True), 15.4, 14.6), h.put("AyRubble13", lambda: W.rubble(1.3, 12, 13, "AyDark", .6, offcuts=True), 14.2, 10.)
    h.thing("block", "AyMasonBlock", D.mason_block, 11.4, 10.6, 0, .3, top=(1.1, .7, .8), size=(1.3, .85, .8), why="the block they are working: the drafted edge is half done", tried="held half-carved block is wood")
    h.goods("block", ["Journey to Baan Malur.esp:04EF1F", "Skyrim.esm:034CDD"], "a chisel, and the dust of the one who held it", "tools", "few")
    h.light((14.4, 12, 2.6), (.9, .95, 1.), 160, 7, "a crystal the masons work by"), h.put("AyClusterB", lambda: W.cluster(2, 1.2), 14.6, 12.6)
    for sign in (-1,1):
        for j in range(2):
            h.thing(f"burial-{sign}-{j}","AyUrn",sets.urn,sign*3.74,28.8+j*2.44,0,sign*pi/2,role="store",size=(.7,.7,1.),why="the remains of the Fenlord's court",tried="held clay urns have no carved white collars")
        h.thing(f"veil-{sign}","AyBearer",sets.bearer,sign*3.72,30.,0.,sign*pi/2,role="dressing",
                size=(1.04,.95,2.54),why="a veiled watcher over the ashes",tried="held mortuary statues depict the Nine")
        h.light((sign*3.08,30.,1.54),(.5,.81,1.),38,4.6,"a light cradled by the watcher")
    sets.dress(h, "finished hall", "books", .8,most=4), sets.dress(h, "last hall", "shrine", .9), sets.dress(h, "half-cut hall", "work", .6,most=1)
    h.free += [dict(id="nave", at="zone:finished hall", why="the way to the throne"), dict(id="cut", at="zone:half-cut hall", why="room for the masons to swing")]
    for i,(zone,side,why) in enumerate((("last hall","e","a bare wall behind the court's stone seat, opposite the veiled figure"),
                                         ("last hall","w","a bare wall behind the court's stone seat, opposite the offering stand"),
                                         ("old reading room","s","the dry bench beside the reading stand"),
                                         ("side burrow","n","the spill from the packs lies under this cut"),
                                         ("side burrow","e","the three packs must be reachable"),
                                         ("side burrow","s","the scroll niches end beside the wall light"))):
        h.free.append(dict(id=f"pressed-{i}",at="zone:"+zone,wall=side,why=why))
    return reach_ay.fit(h)


VIEWS = dict(outside={"the broken dome": ((2.05,-18.75,2.46),(-.52,-3.4,5.83),19),
                      "up the path": ((1.4,-15.6,2.7),(0.,3.,6.6),18),
                      "the shelves that stand": ((-2.4,-1.6,G+6.7),(2.6,6.4,G+6.52),15),
                      "the tunnel mouth": ((3.6,-14.6,2.6),(7.6,-7.2,2.8),24)},
             inside={"through the books": ((.11,-25.61,6.6),(-.16,-18.4,5.99),14,-.83),
                     "the old reading room": ((-6.75,-19.72,5.75),(-10.35,-17.17,5.3),15),
                     "the packs": ((6.86,-10.18,3.05),(11.65,-9.42,2.38),17),
                     "the finished hall": ((.8,4.9,1.65),(-.6,18,1.7),15,-.88),
                     "the half-cut hall": ((7.9,13.6,1.7),(15.6,11,1.4),14,-.75),
                     "before the throne": ((2.89,29.34,1.65),(-.15,31.8,1.53),16,-1.37)})
HOUR = "dawn"
EXPOSURE = dict(outside=.39, inside=1.7)

CLOSE = dict(outside={
    "the-galleries": ((-1.3,-2.67,7.43),(.8,5.82,9.),18),
    "upper-press": ((1.7,2.13,10.),(.1,5.62,10.45),19),
    "in-the-drift": ((3.47,4.13,6.65),(4.17,5.69,6.61),25),
    "the-rib": ((-3.49,-14.74,2.26),(-3.23,-6.82,4.83),21),
    "island": ((-8.92,-23.73,3.45),(1.,-.5,6.1),24),
    "through-the-gap": ((-.44,-6.67,6.37),(.37,1.,8.37),17),
    "the-branches": ((-.46,3.13,7.45),(3.37,4.8,8.62),22),
    "broken-side": ((15.,-13.73,4.18),(5.52,-4.93,5.8),20),
})

CLOSE["inside"] = {
    "the fallen press": ((-1.64,-18.36,5.67),(-5.75,-18.91,5.22),15,-.66),
    "vellum rolls": ((.12,-15.82,5.21),(-.15,-9.46,2.54),15,-.77),
    "the tablet aisle": ((-.34,-9.17,2.99),(.15,-2.02,1.65),15,-.77),
    "the reading stand": ((-9.,-18.92,5.61),(-10.58,-20.05,5.12),26),
}

CLOSE["outside"].update({
    "the-earthen-path": ((.08,-17.6,2.41),(.23,-1.27,5.87),17),
    "at-the-arch": ((4.74,-11.9,2.67),(7.12,-7.95,3.53),21),
    "from-the-water": ((-6.52,-19.8,2.12),(1.08,-1.22,6.66),21),
    "along-the-wall": ((5.14,-16.97,2.49),(-.23,-.46,6.42),18),
    "old-silver": ((6.12,-9.97,2.57),(7.13,-8.27,3.92),24),
    "across-the-press": ((-.87,2.3,10.18),(3.05,4.51,10.27),21),
})
CLOSE["inside"].update({
    "gilts": ((.22,-23.14,6.39),(1.12,-22.61,6.44),26,-1.02),
    "pages": ((.32,-24.77,6.23),(1.36,-25.44,5.87),29,-1.08),
    "fallen": ((.19,-23.94,5.89),(-1.15,-23.31,5.31),24,-.97),
    "the-three-levels": ((-.12,-21.79,6.53),(.39,-15.57,4.14),20,-1.08),
    "roll-ends": ((-.24,-15.98,5.04),(-1.15,-16.24,4.77),28,-1.16),
    "on-clay": ((.26,-4.02,1.14),(1.1,-3.5,1.12),28,-.92),
    "the-king": ((-.67,-6.08,2.13),(.15,.07,1.72),19,-.88),
    "vault-ribs": ((.29,-18.86,5.62),(-.19,-15.6,7.42),18,-1.17),
})
CLOSE["outside"].update({
    "the-hem": ((-5.6,-4.3,8.29),(-6.23,1.2,11.9),29),
    "ribs-of-the-shell": ((10.23,-1.69,7.07),(7.21,1.59,10.21),25),
    "the-western-shoulder": ((-12.,-4.27,6.83),(-6.92,.2,9.7),24),
    "where-the-rib-fell": ((-4.67,-13.1,4.94),(-3.43,-9.78,3.36),23),
    "the-banks": ((-.02,-16.53,1.86),(1.62,-12.47,1.41),26),
    "along-the-worn-edge": ((.46,-14.94,2.19),(-2.,-11.68,2.02),28),
    "eastern-shore": ((-2.27,-20.99,1.71),(.87,-9.,4.21),22),
})
CLOSE["outside"]["both-banks"]=((.23,-23.25,2.17),(.1,-4.61,5.36),19)
CLOSE["inside"]["down-the-treads"]=((-.57,-22.21,5.86),(.21,-20.94,4.68),24,-.95)
CLOSE["outside"].update({
    "over-the-buttress": ((-15.32,2.74,4.68),(-7.98,3.04,6.44),19),
    "broken-rind": ((-11.52,7.27,9.74),(-6.51,3.88,9.35),27),
    "above-the-breach": ((-6.75,-5.36,14.57),(-3.96,.94,13.21),32),
    "silt-and-shingle": ((-.56,-12.17,3.5),(1.12,-10.19,2.84),26),
})
CLOSE["inside"]["inside-the-jamb"]=((.11,-25.99,6.23),(1.13,-25.74,6.12),23,-1.03)
CLOSE["inside"]["the-wet-joint"]=((-.43,-23.09,5.53),(-.956,-23.43,5.18),28,-.97)
CLOSE["outside"]["over-the-key"]=((-4.28,-.64,13.86),(-4.52,1.73,13.1),24)
CLOSE["outside"]["under-the-vault"]=((.39,.38,7.66),(-.59,4.06,12.53),19)
CLOSE["outside"]["crossing-ribs"]=((1.1,-5.2,9.16),(-.34,4.1,12.68),27)
CLOSE["inside"]["threshold-reeds"]=((-.19,-3.68,1.4),(.56,-1.84,2.2),24,-.92)
CLOSE["outside"]["at-the-sill"]=((5.45,-10.71,2.23),(6.78,-8.41,1.04),28)
CLOSE["outside"]["the-open-flowers"]=((-9.61,6.34,10.65),(-6.63,4.55,10.17),33)
CLOSE['outside'].update({
    'the-east-return':((15.8,-12.8,7.6),(8.5,-4.2,5.),27),
    'from-the-split':((.66,-7.51,6.7),(7.68,-4.26,5.67),22),
    'under-the-roots':((3.91,-12.4,1.98),(7.12,-8.03,4.19),31)})
