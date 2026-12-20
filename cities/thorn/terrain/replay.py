"""Regenerate Thorn's accepted mask and smoothed contour in an isolated process."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

import numpy as np
from PIL import Image

from coast import trace
from survey import survey
from window import cut


def reconstruct(game, output, scratch):
    sys.path.insert(0, str(game.resolve()))
    from tools.newworld import consolidate, frame, raster, terrain, tiles

    root = game / 'newworld/story/data/db'
    def table(name):
        return list(map(json.loads, (root / (name + '.jsonl')).read_text().splitlines()))

    # Historical tile reads use the original PT3 grid. Restore the migrated frame
    # immediately after computing glyph centres so no shift is applied twice.
    with patch.object(frame, 'X0_PX', frame.SOURCE_X0_PX), patch.object(frame, 'Y0_PX', frame.SOURCE_Y0_PX):
        symbols = [s for s in consolidate.reads() if s.get('glyph') == 'settlement']
    consolidate.snap_settlements(symbols, np.asarray(Image.open(frame.BASE_MAP).convert('RGB')))
    symbols = consolidate.merge_duplicates(symbols)
    for s in symbols:
        s.update(px=round(s['px'], 1), py=round(s['py'], 1))
    (scratch / 'symbols.json').write_text(json.dumps(symbols))
    with patch.object(frame, 'OUT', scratch):
        water = raster.classify(raster.load())['water']
    target = scratch / 'water.png'
    Image.fromarray((water * 255).astype(np.uint8)).convert('1').save(target)
    site = survey(game, target)  # validates accepted water hash
    scope = sorted(tiles.scope_cells())
    grid = terrain.make_grid(scope)
    record, = table('terrain_build')
    if (grid.rows, grid.cols, grid.ox, grid.oy) != (record['height'], record['width'],
                                                     record['origin_world_x'], record['origin_world_y']):
        raise ValueError('Build origin or extent changed')
    past = tiles.beyond_cells()
    base = terrain.make_grid([cell for cell in scope if cell not in past])
    i = round((grid.oy - base.oy) / terrain.ts.STEP)
    j = round((base.ox - grid.ox) / terrain.ts.STEP)
    terrain.tr.anchor((grid.rows, grid.cols), i, j, (base.rows, base.cols))
    places = {p['id']:p for p in table('place')}
    islands = [(r['place_id'], places[r['place_id']]['px'], places[r['place_id']]['py'], r['radius_m'])
               for r in table('place_terrain_need') if r['terrain_need_id'] == 'island']
    terrain.ts.carve_islets(water, islands, frame.UNITS_PER_PX / frame.UNITS_PER_METRE)
    ext, pad = terrain.tb.extend_water(water)
    shifted = terrain.tb.shifted(grid, pad)
    terrain.tb.covers(shifted, ext.shape)
    distance = terrain.tc.sample_contour(ext, shifted, terrain.SEED)
    terrain.tc.repair(distance, shifted, ext)
    data, receipt = cut(distance, record, site)
    receipt.update(stage='terrain_coast.repair', tolerance_m=0.18,
                   land=trace(data, receipt, site['clip_radius_m']))
    output.mkdir(parents=True, exist_ok=True)
    for name, obj in [('source', site), ('coast', receipt)]:
        (output / (name + '.json')).write_text(json.dumps(obj, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        reconstruct(args.game, args.out, Path(folder))
