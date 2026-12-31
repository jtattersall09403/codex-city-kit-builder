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
    "library": ("The broken dome", "BookTunnels", "Climb over the fallen dome to the reading floor. The stacks below lead to the Fenlord’s tomb.",
                ["gandranen","orestheia","kothringi-ruin-m23-m76"], [1,2,3,4,5,6,7,8,15,17,20,21,23], (-.8,-16.35,None,6), "barsaebic"),
    "gemin": ("The listening vaults", "VaultsOfGemin", "Your light catches a worn ridge. Follow it down. Hold Q to dive between landings.",
              ["gemin"], [24,25,26], (0,13.2,.14,180), "orma"),
    "arches": ("A house in the causeway", "ArchHouse", "A river family sells salvage under the arches and lets beds in the loft above.",
               ["stormhold","hixinoag","umpholo","gul-tej"], [1,3,4,9,27,28], (-1.24,-15.9,None,4), "gideon-frontier"),
}
YARDS = {"gemin":"WardenBank", "bath":"WestSpring", "sculptor":"ShaftFoot", "theatre":"StageFloor", "library":"ReadingFloor", "arches":"ArchYard"}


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
        # The owner’s gallery shows the first eight. Keep the longer walks
        # available in the explorer and show their destinations on the page.
        extra = {"gemin":{"the way out","the low hum"}, "theatre":{"from behind","before the witnesses"},
                 "bath":{"under the hood","at the altar"}, "arches":{"the stair","the beds to let"}}
        if name == "arches":
            views = [v for v in views if v["name"] != "from the stair"]
        views.sort(key=lambda v: v["name"] in extra.get(name, ()))
        if name == "theatre":
            views.sort(key=lambda v: v["name"] != "from the top row")
        if name == "sculptor":
            # The wide browser crop cuts both tips off the nearer approach.
            views.sort(key=lambda v: v["name"] != "from the marsh")
        a, b, z, yaw = start
        if z is None:
            z = max(.05, float(ground.ground(x+a, y+b)))
        scenes.append(dict(id=name, title=title, peoples=[people], review=True,
                           line=use, centre=[x,y], radius=62, rooms=[room], start=[*world([a,b,z]),yaw],
                           hour=module.HOUR, water=0., views=views, stands_for=clients, covers=parts))
        if name in YARDS:
            order.append({"space":YARDS[name], "made_by":name+".py:outside", "for":use})
        order.append({"space":room, "made_by":name+".py:inside", "for":use})
    assert set().union(*(set(s["covers"]) for s in scenes)) == set(range(1,29))
    for i,s in enumerate(scenes):
        assert 6 <= len(s["views"]) <= 10
        assert all(math.dist(s["centre"], t["centre"]) >= 150 for t in scenes[:i])
    for path, data in [("scenes",dict(kit="ayleid",anchor=[0,0],scenes=scenes)), ("order",order)]:
        (ground.HERE/(path+".json")).write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")


if __name__ == "__main__":
    write()
