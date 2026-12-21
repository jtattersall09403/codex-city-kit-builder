"""The two turned bucklers in Thornmoth. +Z in the lathe faces the player."""
from fabric import turn_sides


def _spun(f,metal,section):
    # The workshop halves n at distance. Bound the largest chord to 3 mm
    # there, and retain a finer forged edge on the playable mesh.
    sides=turn_sides(section,.003)
    f.turn(metal,0,0,section,2*sides if f.lod else 12,game_error=.00094)


def shield(f,*,practice):
    if practice:
        # Shoulder tenon runs back to the crossbar. Only the timber disc
        # reaches the iron, whose two stop cuts lie inside the oak.
        f.box('oak',0,.068,-.038,.122,.113,.229,.007)
        f.turn('oak',0,0,[(.065,.32),(.117,.325)],48)
        _spun(f,'iron',[(.082,.302),(.075,.345),(.139,.34),(.139,.307),(.096,.304)])
        _spun(f,'bronze',[(.104,.135),(.157,.121),(.208,.045)])
    else:
        _spun(f,'iron',[(-.033,.242),(.034,.234),(.064,.184)])
        _spun(f,'bronze',[(.041,.101),(.088,.097),(.136,.043)])
