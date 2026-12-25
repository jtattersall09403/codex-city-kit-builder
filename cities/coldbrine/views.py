"""Where look.py stands: eye, aim, lens, and light added. Metres."""
from land import GAP, hedge

h = hedge
VIEWS = dict(
    hedge_north=(h(GAP+11, 28, 3.5), h(GAP-6, 0, 6.2), 24), hedge_gap=(h(GAP+1.5, 20, 3.2), h(GAP, 0, 5.2), 24), hedge_south=(h(GAP+12, -30, 3.2), h(GAP-4, 0, 6.2), 24),
    hedge_roots=(h(20.5, 11.5, 3.1), h(24.5, 3, 2.7), 24, .3), hedge_lake=((-30, -78, 2.2), h(70, 0, 6), 26), tunnel=(h(70, .3, .75), h(58, 0, 1.75), 18, 2.7), tunnel_gap=(h(56, -.4, .75), h(44, .3, 1.9), 20, 2.4),
)
MORNING = ("hedge_south", "hedge_lake", "house_back")
VIEWS.update(house=(h(GAP-9, 15, 6.5), h(GAP, 3, 9.6), 24), house_in=(h(GAP-4.0, 1.7, 9.7), h(GAP+3.5, 5, 9.0), 17, 1.9), stair=(h(GAP+4.5, 14.5, 3.1), h(GAP-4, 7, 5.6), 24), bridge=(h(GAP-.8, 10.5, 3.0), h(GAP+.3, 0, 2.6), 24, .5),
             under_bridge=(h(GAP-9, .2, .8), h(GAP, 0, 1.2), 22, 1.8), rope=(h(GAP-8, -.9, .9), h(GAP-3.7, .2, 1.4), 20, 2.7), bar=(h(GAP+1.5, 19, 3.1), h(GAP-3, 10, 2.4), 24), hedge_afar=(h(GAP+8, 62, 6.5), h(GAP, 0, 6), 26))
VIEWS.update(pans_road=((22, 34, 9.5), (-6, 36, 4.6), 22), pans_down=((26, 86, 9.5), (-8, 25, 3.), 24), pans_low=((6, -4, 3.9), (-14, 40, 5.), 22), white=((-7.5, 5.5, 4.6), (-30, 10, 3.2), 22), track=((-19, 10.2, 4.7), (-24.5, 10.6, 3.2), 24), wallend=((1.5, 45.5, 5.9), (-8, 41, 4.4), 22), mend=((9, 35.5, 5.4), (2, 42.5, 4.1), 24), pangate=((-5, 26, 5.2), (-8.3, 32.5, 4.0), 26), well=((25, 86.5, 8.2), (30, 92, 7), 26))
VIEWS.update(yard=((-38, -28.5, 5.), (-16, -9, 3.8), 20), panhouse=((-37, -17.5, 3.9), (-24, -8, 4.4), 22), headframe=((-17, -16.5, 3.7), (-9.2, -7.5, 5.4), 20), pit=((-16.6, -11.6, 4.3), (-9.6, -7.6, 1.4), 22, .3), hut=((-21.5, -19., 3.4), (-14, -22.4, 3.), 24), hutdoor=((-15.5, -15., 3.4), (-14, -21, 3.), 24), shed=((-26.5, -29.5, 3.2), (-30, -23, 3.), 24), cookfire=((-19.5, -18.7, 3.5), (-24.4, -15.2, 2.3), 24))
VIEWS.update(hollow=((-64.5, -3., 2.9), (-51, 4.2, 2.7), 22), hollow_in=((-54.3, 2.3, 2.7), (-47.6, 5.9, 2.1), 18, .8), adit=((-66.5, 27.2, 3.2), (-55.5, 31.4, 2.9), 22), west=((-84, -4, 5.), (-48, 18, 3.5), 24))
VIEWS.update(afar=((60, 118, 22), (-5, 25, 2), 24), afar_west=((-150, 40, 14), (-20, 10, 4), 26), hedge_far=((-40, 60, 12), (22, -22, 6), 26))
LATE, LOW = ("tunnel", "tunnel_gap", "rope", "under_bridge"), (17, 303)          # the low sun comes in between the roots and lies in slats on the water
VIEWS.update(pans_low=((24, 58, 7.6), (-4, 40, 4.6), 22))
for k, up in dict(hedge_roots=1., bridge=.7, bar=.5, stair=.4).items():             # what stands in the hedge's own shade
    e, a, l, *m = VIEWS[k]
    VIEWS[k] = (e, a, l, sum(m)+up)
