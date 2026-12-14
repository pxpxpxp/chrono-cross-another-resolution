"""Create a temporary Disc 1 control for verifying newly transparent pixels only."""
from mmap import mmap, ACCESS_READ
from pathlib import Path
import sys
from ps1_digit24 import build, STEM


if __name__=='__main__':
    source,parent,private=map(Path,sys.argv[1:])
    private.mkdir(exist_ok=False)
    with source.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
        patch=build(src,(parent/STEM.format(23,1)).read_bytes(),1,blank=True)
    (private/STEM.format(24,1)).write_bytes(patch)
