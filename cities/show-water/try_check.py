"""python cities/show-water/try_check.py     The hall's furnishing and every fall's clear air, in seconds, with no model written."""
import build
import scene
for b in [*build.check({'out': scene.outdoors(), 'hall': (H := scene.hall())}), *build.room(H)]: print(b[:260])
