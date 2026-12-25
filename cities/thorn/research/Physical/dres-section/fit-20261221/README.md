# Canal25 · vault, door crown and fitted collision · 21 December 2026

[First trial and twelve-cell findings](../review-20261221/) · [Gideon controls](../baseline/) · [Second generated study](study.png) · [Prompt](prompt.txt) · [Independent physical checks](../checks/) · [Riana constraints](riana-constraints.md)

This is a one-storey Dres home section for L1-01. It exercises the actual surveyed WDW entrance and the existing game contracts for the chest, resident, single bed, wake position, nine windows and separate exterior door. The room generator remains isolated from the default city. No review score.

## Design question

The first vault broke up the ceiling grid but the central stone looked pasted over the arch. The new study uses the approved overview, merchants, the first study and the [actual grey mesh](../review-20261221/Control-0-grey.jpg), in that order. The side view shows the rib seated in a flared capital, a deep radial key linking two arch rings and a jade lozenge standing off a bronze rim. Keep the load opening unchanged. Retain supporting stone underneath every projecting ledge. At both cuts the ceiling must enclose every ray, keep its underside within 30 mm of collision on the central grid and avoid crossing the adjacent party wall. Measure the connection at both the top and bottom of each rib. Require continuous texture coordinates over the curve, distinct stone and plaster in the actual geometry and a functional domestic work area before acceptance.

## What failed in between

![Intermediate built room showing broken plaster pattern](intermediate.jpg)

The [first correction](intermediate.patch) moves the two outer ribs 216 mm inside the party wall, adds an inner arch ring and tapered key, and fits eight inclined boxes per span. The [intermediate measurements](intermediate-ceiling.json) show two near outliers over 30 mm. The [front view](intermediate-front.jpg) still has radial streaks. The tilted boxes project 35.55 mm into the next house. Moving the edge ribs onto the slope leaves up to 59.11 mm of air above their shoulders. The [second correction](chart.patch) trims the concealed box ends within the wall and unrolls the plaster surface using its integrated curve length. The [source](chart-uv.json) and [game-profile](chart-game-uv.json) UV checks find zero jumps. Preserve these patches as sequential steps from workshop revision 9f5b34e. They reproduce failed intermediates only.

The candidate raises the edge rib top from 2.990 to 3.076 m. Its lower face remains at 2.760 m on the capital. It locks the exposed edge of the stone moulding to its collision width and protects the party planes from relief. A first game-profile attempt failed before packing because the normal guide collection was immutable and the timber operator appends its own guides. The candidate appends to the existing list. Check both profiles on every change.

| Central floor test | First | Intermediate | Candidate |
|---|---:|---:|---:|
| Near collision error p95, mm | 254.415 | 6.403 | 6.403 |
| Near maximum, mm | 530.343 | 173.871 | 14.115 |
| Near over 30 mm, of 36,531 | 23,362 | 2 | 0 |
| Mid maximum, mm | 527.307 | 9.954 | 9.954 |
| Maximum near to mid, mm | 173.918 | 173.918 | 10.002 |

The [source grid](ceiling.json) runs from x = −4.45 to +4.45 and y = −2.65 to +2.65 m. It excludes the walls and outer ribs. The remaining source extents reach 1.821 mm beyond nominal width near and 0.907 mm mid. The [texture check](uv.json) goes from [752 broken stations near and 46 mid](first-uv.json) to zero at both cuts. It groups shared downward-facing plaster vertices in the packed room by XYZ and compares the largest UV difference modulo whole repeats. It cannot establish pigment quality or visibility in game.

## Replay

From work/Thorn, prepared with the pinned dependencies, run each profile into its own fresh directory. Use the material scales catalogue for these source comparisons. Full native material and engine checks remain separate.

```sh
for profile in source game; do
  root=/tmp/CanalTrial-$profile
  KIT_PROFILE=$profile python src/dres_trial.py "$root/rooms"
  room="$root/rooms/HomeThorn_Canal25"
  python src/dres_profile.py "$room"
  python src/dres_soffit_uv.py "$room/atlas"
  python src/dres_control.py audit "$root/rooms" "$root/views" --only HomeThorn_Canal25
done
```

The [map recipe](maps.py) is an isolated low-resolution diffuse and normal diagnostic. Run it from the repository root with work/Thorn and an empty destination as arguments. Use the [Control pose](../review-20261221/poses.json) with thorn_lens, width 960, AO 6, levels 0 and 1, once in grey and once with the diagnostic materials directory. Keep the lighting identical. Check all listed sampled hashes for the comparison. Rerun the [Riana section screen](riana-constraints.py) from the workshop root.

## What survives the correction

| Actual mesh | Grey | Diagnostic finish |
|---|---|---|
| Source near | ![Near](Control-0-grey.jpg) | ![Near with maps](Control-0.jpg) |
| Source forced mid | ![Mid](Control-1-grey.jpg) | ![Mid with maps](Control-1.jpg) |

I opened every study crop with both corresponding actual crops at original pixel scale. [Grey findings](matches-grey.json) and [finish findings](matches.json) share the same rectangles. Run `python cities/thorn/research/Physical/dres-section/compare.py fit-20261221 /tmp/compare-fit` from the prepared workshop, then run `sha256sum -c` against [the pair list](pairs.sha256) from that output directory. The previous attachment register in review-20261221 describes 9f5b34e, before the first finish review was appended.

The left support bears visibly under the span but its jade tablet crowds the underside. Over the door, both rings meet the tapered key. The line through the stepped stone and jade works better than the old plate. The wall border still overshoots the datum at its lower intersections. The new plaster mapping removes the radial streaks, but the dark damage patches overwhelm the ceiling. The right rib hides the window head. Both sills have visible brackets. The panes still look like Gideon's diamond glass. The staggered floor reads in grey, while the repeated streaks and sudden pale replacement need work. The source mid loses the door pulls and straps. There is still no domestic work area.

[Game-profile ceiling](game-ceiling.json) and [UVs](game-uv.json) repeat the check on 39,713 near and 13,324 mid triangles. The largest central ceiling miss is 15.469 mm near and 9.954 mm mid. [Independent tests](../checks/) confirm all 792 cap contacts and at least 2.724 m headroom on the sampled routes. Across **both** horizontal axes, relief still projects 1.821 mm near in source, 1.315 mm near in game and 1.087 mm mid in both. Collision stays inside. These are offline measurements. No packed NIF, runtime activation or actual distance switch is certified here.

Next test a smooth relief falloff at the four wall planes. Reject any outward projection, new collapsed triangle, open rib contact, lost reservation, UV seam or central miss above 30 mm. Recheck game hardware and daylight, the return view and domestic use. See the [separate native crop catalogue audit](flora-audit.md) for the linked integration change.

### Game-profile door check

[Near grey](game/Control-0-grey.jpg) · [Near mapped](game/Control-0.jpg) · [Mid grey](game/Control-1-grey.jpg) · [Mid mapped](game/Control-1.jpg)

The game profile keeps both rings, four straps and studs at forced mid. The grey view shows fine vertical cuts dying out across the left leaf in both cuts. The key flattens slightly at mid and the edge of the right rib becomes more angular. These are static matching cameras. Actual transitions and native door use remain open.
