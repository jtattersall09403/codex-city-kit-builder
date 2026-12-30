"""Regenerate the explorer cameras and the build schedule from local metre plans."""
import importlib
import json
import math

import ground

# title, room, use, clients, requirement numbers, local start, people
PLANS = {
    "theatre": ("The singers’ stair", "KeystoneHall", "A broken bronze door behind the stage leads down to the last glowing keystone.",
                ["loriasel", "mine-25-m68"], [1,2,3,4,5,6,7,8,12,13,14,15,17,28], (-2.5,-5.2,4.61,25), "barsaebic"),
    "sculptor": ("The court below the reeds", "SculptorsCourt", "Relic hunters sleep beside the sculptor’s tools at the foot of the light well.",
                 ["ayleid-ruin-m15-m69","tribal-camp-m7-m80","joxhi"], [1,2,3,4,5,6,7,8,10,11,15,17,18,19,22], (-1.2,18,None,180), "barsaebic"),
    "bath": ("The flooded baths", "BathHalls", "Hold Q to dive between halls. Surface by the ledges and look for the bather’s ring.",
             ["ayleid-ruin-m8-m65","ayleid-ruin-m18-m71","stormhold"], [1,2,3,4,5,6,7,9,15,16,17,19,22], (3.4,-19.5,None,350), "barsaebic"),
    "library": ("The broken dome", "BookTunnels", "Books spill into the marsh above a passage to the Fenlord’s tomb.",
                ["gandranen","orestheia","kothringi-ruin-m23-m76"], [1,2,3,4,5,6,7,8,15,17,20,21,23], (-13,-25,None,30), "barsaebic"),
    "gemin": ("The listening vaults", "VaultsOfGemin", "A ridge worn smooth by Orma hands guides visitors through the rock.",
              ["gemin"], [24,25,26], (1.3,11,None,185), "orma"),
    "arches": ("A house in the causeway", "ArchHouse", "A river family sells salvage and lets beds beneath the old road.",
               ["stormhold","hixinoag","umpholo","gul-tej"], [1,3,4,9,27,28], (9.5,-16.5,None,325), "gideon-frontier"),
}
YARDS = {"bath":"WestSpring", "sculptor":"ShaftFoot", "theatre":"StageFloor", "library":"ReadingFloor", "arches":"ArchYard"}


def write():
    scenes, order = [], []
    for name, (title, room, use, clients, parts, start, people) in PLANS.items():
        module = importlib.import_module(name)
        x, y = ground.AT[name]
        def world(p):
            return [round(p[0]+x, 4), round(p[1]+y, 4), round(p[2], 4)]
        views = []
        for side, cameras in module.VIEWS.items():
            for label, (eye, look, lens, *_) in cameras.items():
                v = dict(name=label, eye=world(eye), look=world(look), lens=lens)
                if side == "inside":
                    v.update(room=room, eye=eye, look=look)
                views.append(v)
        a, b, z, yaw = start
        if z is None:
            z = max(.05, float(ground.ground(x+a, y+b)))
        scenes.append(dict(id=name, title=title, peoples=[people], review=name in ("theatre","bath","gemin","arches"),
                           line=use, centre=[x,y], radius=62, rooms=[room], start=[*world([a,b,z]),yaw],
                           hour=module.HOUR, water=0., views=views, stands_for=clients, covers=parts))
        if name in YARDS:
            order.append({"space":YARDS[name], "made_by":name+".py:outside", "for":use, "triangles":40000})
        order.append({"space":room, "made_by":name+".py:inside", "for":use, "triangles":100000 if name!="arches" else 40000})
    assert set().union(*(set(s["covers"]) for s in scenes)) == set(range(1,29))
    for i,s in enumerate(scenes):
        assert 6 <= len(s["views"]) <= 10
        assert all(math.dist(s["centre"], t["centre"]) >= 150 for t in scenes[:i])
    for path, data in [("scenes",dict(kit="ayleid",anchor=[0,0],scenes=scenes)), ("order",order)]:
        (ground.HERE/(path+".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")


if __name__ == "__main__":
    write()
