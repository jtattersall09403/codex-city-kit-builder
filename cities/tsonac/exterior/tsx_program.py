"""What each plot is. Heights in metres above the inlet; every front is named by the public space it faces.

front kinds   wall      door(s) and windows in a plain wall
              porch     a deep open front on piers, a back wall with doors and windows behind it
              shop      a porch whose back wall opens over a stone counter
              open      a pavilion or arcade: piers on this side, open right through
              blank     no openings
`door` is where the leaf stands: a point near the wall line. `upper` are set-back storeys: (inset polygon or box, height).
"""

P = {}


def plot(name, floor, roof, fronts, title, use, who, enter, upper=(), stairs=(), **more):
    P[name] = dict(floor=floor, roof=roof, fronts=fronts, title=title, use=use, who=who, enter=enter, upper=list(upper), roofstairs=list(stairs), **more)


S, M, C, H = 7.7, 5.0, 9.5, 11.2
plot('Xanmeer', S, 24.7, {}, 'Xanmeer', 'Seat of the council of elders; open shrine on the summit', 'The council of elders', True)
plot('PyramidSkirt', S, S + 1.25, {}, 'Pyramid plinth', 'Planted plinth and drain course', None, False)
plot('ListeningRoom', S, 12.3, {'HistSquare': dict(kind='porch', depth=2.2), 'DreamCourt': dict(kind='wall', door=(-2, -24)), 'ThornCauseway': dict(kind='wall'), 'PupilPass': dict(kind='blank')},
     'Listening Room', 'Students and dream visitors', "The tree-minder's students", True, title_door='DreamCourt')
plot('TreeMindersHall', S, 13.1, {'HistSquare': dict(kind='porch', depth=3.0, door=(-10.5, -13)), 'DreamCourt': dict(kind='wall')},
     "Tree-Minders' Hall", 'Teaching hall, spell trader and home', 'Akeeta-Sul and the pupil', True, upper=[((-16.6, -28.6, -8.5, -18.5), 3.1)])
plot('HighWatch', H, 15.0, {'WestWay': dict(kind='wall', door=(-28.6, 26.0)), 'Fountain': dict(kind='porch', depth=1.8), 'PetitionCourt': dict(kind='wall'), 'EldersTurn': dict(kind='blank'), 'WaterRun': dict(kind='blank')},
     'High Watch', 'Watch shelter and shared cistern', "The elders' watch", True, upper=[((-49.5, 23.5, -42.2, 33.5), 2.9)])
plot('ElderWest', C, 13.5, {'PetitionCourt': dict(kind='porch', depth=1.8, door=(-42, 15)), 'CouncilWalk': dict(kind='wall')},
     "Elder's House", 'Elder household and yard', 'Elder household A', True)
plot('ElderEast', C, 13.9, {'PetitionCourt': dict(kind='wall', door=(-36, 15)), 'EldersTurn': dict(kind='wall'), 'CouncilWalk': dict(kind='wall'), 'WestWay': dict(kind='wall'), 'HistSquare': dict(kind='blank')},
     "Elder's House", 'Elder household and petition threshold', 'Elder household B', True, upper=[((-38.6, 10.3, -30.5, 14.7), 2.8)])
plot('QuarryHouse', C, 14.6, {'BreakersCourt': dict(kind='porch', depth=1.9, door=(-8, 28)), 'WestWay': dict(kind='wall'), 'RoofWalk': dict(kind='wall'), 'MasonsLane': dict(kind='wall'), 'HistSquare': dict(kind='blank'), 'ToolPass': dict(kind='blank')},
     "Quarrymen's House", 'The quarry crew’s lodge backing onto the splitting yard', 'The Kaochalit quarry crew', True)
plot('MasonWest', C, 13.2, {'MasonsLane': dict(kind='wall', door=(2, 18.9)), 'HistSquare': dict(kind='shop', depth=2.4, low=True), 'BreakersCourt': dict(kind='wall'), 'ToolPass': dict(kind='wall')},
     "Mason's House", 'Mason household; workbench fronts on the square', 'Mason family A', True, upper=[((-9.6, 15.8, -2.5, 18.8), 2.7)])
plot('Forge', S, 12.7, {'HistSquare': dict(kind='open', depth=5.2, door=(8.4, 18.2)), 'MasonsLane': dict(kind='wall'), 'WaterStair': dict(kind='open', depth=5.2), 'HearthPass': dict(kind='blank'), 'HearthCourt': dict(kind='blank')},
     "Gam-Meesh's Forge", 'Open forge, trade counter and smithing teacher', 'Gam-Meesh, the mason-smith', True, flue=(17.5, 18.4))
plot('MasonEast', C, 13.7, {'MasonsLane': dict(kind='wall', door=(5.15, 24.75)), 'RoofWalk': dict(kind='wall'), 'HearthCourt': dict(kind='wall'), 'HearthPass': dict(kind='blank')},
     "Mason's House", 'The rival mason’s household', 'Mason family B', True)
plot('GamMeeshHouse', C, 13.3, {'HearthCourt': dict(kind='porch', depth=1.7, door=(14.5, 24)), 'RoofWalk': dict(kind='wall'), 'CartPass': dict(kind='wall')},
     "Gam-Meesh's House", 'The smith’s home', "Gam-Meesh's household", True, upper=[((17.2, 21.0, 21.7, 25.6), 2.6)])
plot('QuarryBunks', H, 16.2, {'WestWay': dict(kind='wall', door=(-27.5, 41.2), sill=12.9), 'RoofWalk': dict(kind='porch', depth=2.0)},
     'Quarry Bunks', 'Second sleeping wing and porters’ stair', 'Quarry porters', True, upper=[((-26.5, 39.5, -17.5, 46.8), 2.8)])
plot('CookRow', H, 14.9, {'RoofWalk': dict(kind='porch', depth=2.4, door=(-4.9, 36.2))},
     'Cook Row', 'Shared kitchens and roof ovens', 'Three households', True, flue=(-6, 43))
plot('HuntersHouse', H, 15.3, {'RoofWalk': dict(kind='wall', door=(11.0, 34.4))},
     "Hunters' House", 'Hunters and hide preparation', 'The hunters', True, upper=[((7.0, 38.8, 14.5, 43.0), 2.6)])
plot('SmokeHouse', 7.8, 12.6, {'CartPass': dict(kind='porch', depth=1.9, door=(29.2, 29.8)), 'RoofWalk': dict(kind='wall')},
     'Smokehouse', 'Hides, drying racks and smoke lofts', 'The hunters', True, flue=(28, 34))
plot('RaftStore', 5.1, 9.2, {'CartPass': dict(kind='wall', door=(41.6, 25.8))},
     'Raft Store', 'Pole and rope loft', 'The raft-master', True)
plot('CartStore', 7.8, 11.5, {'CartPass': dict(kind='wall', door=(29.6, 25.6)), 'WaterStair': dict(kind='wall')},
     'Cart Store', 'Caravan tools and tack', 'The caravan owners', True)
plot('Wheelwright', 5.1, 9.0, {'CartPass': dict(kind='wall', door=(37.6, 23.5)), 'WaterStair': dict(kind='wall'), 'Cargo': dict(kind='shop', depth=1.6, low=True)},
     'Wheelwright', 'Axle bench and wheel shop', 'The wheelwright', True)
plot('CarversYard', 1.6, 7.0, {'Cargo': dict(kind='open', depth=5.2), 'RootLanding': dict(kind='open', depth=3.0), 'WaterStair': dict(kind='wall')},
     "Carvers' Yard", 'Open cutting and amulet pavilion, stock room behind', 'The carver family', True, door_at=(31.9, 9.0))
plot('QuayHouse', M, 9.7, {'MarketStair': dict(kind='porch', depth=2.4, door=(23.4, -1.0)), 'RootLanding': dict(kind='porch', depth=1.6, low=True), 'HistSquare': dict(kind='blank')},
     'Quay House', 'Lodging house: food, a room, the hearth', 'The innkeeper; Thorn buyers lodge here', True, upper=[((15.6, 3.2, 23.5, 7.8), 2.7)])
plot('CaravanHouse', 6.0, 10.4, {'WaterStair': dict(kind='wall', door=(20.3, 10.9)), 'HistSquare': dict(kind='blank'), 'RootLanding': dict(kind='blank')},
     'Caravan House', 'Owners’ house, ledger and guards’ families', 'The caravan owners', True)
plot('SapSeller', 2.0, 6.5, {'RootLanding': dict(kind='shop', depth=2.6, door=(37.4, -9)), 'Quay': dict(kind='wall'), 'BankWalk': dict(kind='wall'), 'ResinLane': dict(kind='blank')},
     'The Sap-Seller', 'Apothecary, home and alchemy lab', 'The sap-seller', True)
plot('LowerMarket', M, 9.6, {'Arcade': dict(kind='open', depth=5.6), 'MarketStair': dict(kind='open', depth=5.6), 'ResinLane': dict(kind='wall', door=(24.5, -20))},
     'Lower Market', 'Stone arcade: cloth, fruit, tools, stone goods', 'Stall keepers', True)
plot('ApothecaryStores', M, 8.9, {'ResinCourt': dict(kind='porch', depth=1.6, door=(30.0, -25.5)), 'BankWalk': dict(kind='wall'), 'ResinLane': dict(kind='blank')},
     'Resin Stores', 'Potter and resin workrooms', "The sap-seller's household", True)
plot('FruitReturn', M, 9.3, {'ThornCauseway': dict(kind='open', depth=3.6), 'BankWalk': dict(kind='wall', door=(18.6, -35)), 'ResinCourt': dict(kind='wall')},
     'Fruit Arcade', 'Loading arcade and fruit store round the market bend', 'The fruit seller', True, upper=[((14.0, -30.5, 21.5, -23.0), 2.7)])
plot('CarversHomes', S, 12.0, {'TempleBack': dict(kind='wall', door=(-39.6, -32), door2=(-31.6, -32))},
     "Carvers' Homes", 'Two carver households', "Carvers' kin", True, upper=[((-40.5, -38.2, -30, -34.2), 2.6)])
plot('DreamLodgings', S, 12.3, {'TempleBack': dict(kind='porch', depth=1.8, door=(-21.8, -32))},
     'Dream Lodgings', 'Sleeping gallery for visiting families', 'Visitors to the Hist', True)
plot('MarketHomes', S, 12.0, {'DreamCourt': dict(kind='porch', depth=1.8, door=(-5.5, -32))},
     'Market Homes', 'Stall keepers’ homes', 'Two stall-keeper households', True, upper=[((-11.5, -40.0, -4.0, -35.0), 2.6)])
plot('LowWatch', M, 10.9, {'ThornCauseway': dict(kind='wall', door=(9, -39.0)), 'PupilPass': dict(kind='blank'), 'DreamCourt': dict(kind='blank')},
     'Low Watch', 'Stone watch shelter and communal cistern', "The elders' watch", True)
