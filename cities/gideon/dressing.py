"""One stone for the dressings of Gideon's outside: what the kits call ivory is cut from the city's own freestone.

The ivory sheet is half as bright again as any other stone here and almost bare, so in the game a face of it reads as
plastic. Indoors, where it is lit by lamps, it stays: the rooms are never built with KIT_PROFILE=game.
"""
def weathered(build):
 def stone(f):
  build(f)
  if f.profile=='game' and 'ivory' in f.faces:f.faces['freestone'].extend(f.faces.pop('ivory'))
 return stone
def install(lib):
 for k,b in list(lib.items()):lib[k]=weathered(b)
