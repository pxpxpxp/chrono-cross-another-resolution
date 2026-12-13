"""Compare the miniature cyan grids on two direct, uncompressed emulator outputs."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np


def count(path, width, lines, frames, x, y):
    """Y specified in 240-line space. Input is little-endian RGB565, no padding."""
    if path.stat().st_size != 2 * frames * lines * width:
        raise ValueError(f'Unexpected source size for {path}')
    if lines not in (480, 240) or width != 512:
        raise ValueError('This probe only covers 512-column menu captures')
    scale = lines // 240
    video = np.memmap(path, mode='r', dtype='<u2', shape=(frames, lines, width))
    roi = video[:, y * scale:(y + 9) * scale, x:x + 33].astype(np.int32)
    red = (roi >> 11) * 255 // 31
    green = ((roi >> 5) & 63) * 255 // 63
    blue = (roi & 31) * 255 // 31
    lit = (green - red > 38) & (green > 96) & (blue > red + 23) & (blue > 60)
    pixels = lit.sum(axis=(1, 2))
    return int(pixels.min()), int(pixels.max())


def boxes(view):
    if 1 <= view <= 4:
        return [(377 + 16*i, 35 + 42*i) for i in range(1 if view == 4 else 3)]
    if 5 <= view <= 22:
        return [(169, 35)]
    if view == 24:
        return [(174, y) for y in (28, 94, 160)]
    return []


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    args = cli.parse_args()
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('view,group,card,x,y240,frames,stock_min,stock_max,r12_min,r12_max'.split(','))
    with Path(__file__).with_name('ps1-r12-views.csv').open(encoding='utf-8') as f:
        for row in csv.DictReader(f):
            view, frames = int(row['view']), int(row['frames60'])
            for slot, (x, y) in enumerate(boxes(view), 1):
                result = [view, row['group'], slot, x, y, frames]
                for side, height in [('A', 480), ('B', 240)]:
                    source = args.folder / f"{side}{row['capture']}.rgb"
                    result.extend(count(source, int(row['width']), height, frames, x, y))
                out.writerow(result)


if __name__ == '__main__':
    main()
