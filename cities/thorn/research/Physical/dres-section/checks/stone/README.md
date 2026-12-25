# Worn paving and stepped wall return · 21 December 2026

The [independent check](verify.py) reads the two baked room buffers and placed collision boxes. It tests travel before and after reserving the chest and bed, support, seated capitals, visible intersections, rib seams and the four party planes. To repeat it from the prepared site, set the environment as described in [the first measurements](../README.md). Supply matching profiles for the old room and the trial.

```sh
python -B ../../cities/thorn/research/Physical/dres-section/checks/stone/verify.py \
  --control "$OLD" --room "$NEW" --out Review/stone-room.json
```

| Baked atlas including independent leaf | Near | Mid | Collision |
| --- | ---: | ---: | ---: |
| [Separate returns, source](source.json) | 149,129 | 13,660 | 4,020 |
| [Separate returns, game](game.json) | 44,171 | 14,524 | 4,020 |
| [Mitred return, source](hook-source.json) | 145,609 | 13,340 | 4,020 |
| [Mitred return, game, actual NIF](../native/hook.json) | 40,651 | 14,204 | 4,020 |

The three source-only receipts find no material or collision vertex beyond the four boundary planes by over 1 µm and no degenerate triangles. Worst measured overshoot is 0.000191 mm in X and 0.000048 mm in Y. The previously observed millimetre-scale overshoot has gone. Internal and external rib ends bear on all eight capitals. The minimum measured end embed is 17.01 mm across these trials. The hidden near faces still require the separate exposed edge witnesses. All four stations and the return to the load leaf pass in all three geometry streams before and after filling the two reserved objects. Minimum sampled headroom is 2.724 m. Native contact replay, limits and the additional cost of the mid cut are recorded [separately](../native/).
