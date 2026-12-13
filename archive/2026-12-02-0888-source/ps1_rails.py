"""R14 standalone BPS. Use stock name origins for every underlined gear row."""
from mmap import ACCESS_READ, mmap
from pathlib import Path
import sys

from ps1_bars import build, STEM


def build_pair(r12, disc1, disc2, out):
    pair = {}
    for d,path in enumerate((disc1,disc2),1):
        with path.open('rb') as f, mmap(f.fileno(),0,access=ACCESS_READ) as src:
            pair[d] = build((r12/STEM.format(12,d)).read_bytes(),src,d,original_origins=True)
    out.mkdir(exist_ok=False)
    for d,patch in pair.items():
        (out/STEM.format(14,d)).write_bytes(patch)


if __name__ == '__main__':
    build_pair(*map(Path,sys.argv[1:]))
