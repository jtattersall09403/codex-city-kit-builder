"""Each contact is in the same site frame as plan.json. Z zero is the loading deck."""
from math import pi


def dress(lib,place,local,plan):
    from graincourt import inventory
    inventory(lib)
    by_name={b['id']:b for b in plan['buildings']}
    house=by_name['TwoLanterns']
    put=local('TwoLanterns',house['x'],house['y'],house['z'],house['a'])
    for sign in (-1,1):
        put('PairLamp',1.471*sign,-1.6*house['d']-.103,2.541)
    for x,y in [(-60.13,-65.96),(-46,-66),(-100,-86),(-39,-80),(-19,-80),
                (41,-80),(41,-72),(58,-73),(58,-79),(-131,-94)]:
        place('CourtLight',x,y,-.026,0,'Way lights')
    for x in [-58.4,-55.2,-48.8,-45.6]:
        place('ThreshWall',x,-68,-.026,0,'Hearing gate')
    for x in (-61.6,-43.2):
        for y in ((-62.4,) if x < -50 else (-62.4,-65.6)):
            place('ThreshWall',x,y,-.026,pi/2,'Petition court')
    for x in (-102.4,-99.2,-96,-92.8,-85.4,-82.2):
        place('KeepWall',x,-69.7,-.026,0,'Keep return')
    place('OldNiche',-57.9,-66.87,-.025,pi,'First burning')
    place('OldNiche',-83,-69.154,-.025,pi,'Nine precinct')
    place('QuenchHood',-101.2,-82.88,-.02,0,'WestForge')
    for x in (-101.6,-98.4,-95.2):
        place('GrainPaving',x,-83.72,.018,0,'Forge court')
    for y in (-87,-83.8):
        place('HideRail',57.6,y,-.02,pi/2,'Hide quay')
    for x in (-58.4,-55.2,-52,-48.8,-45.6):
        for y in (-61.6,-64.8):
            if x==-52 and y==-64.8:continue
            place('GrainPaving',x,y,.012,0,'Hearing court')
    # Straight joint to the dry edge of the loading quay. Leave the mouths free.
    for i in range(5):
        for j in range(2):
            place('GrainPaving',45.8+3.2*i,
                  -77.6+3.2*j,.007,0,'Weigh yard')
