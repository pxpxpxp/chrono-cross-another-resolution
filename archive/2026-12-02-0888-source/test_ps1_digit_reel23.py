"""Prove all R22 to R23 raw clip differences match native top strokes."""
from pathlib import Path
import sys

import numpy as np
from test_ps1_digit_frames23 import atlas, image, U, WIDTH

CLIPS = ('slot main serge armor kid equip elements allocate action ein book '
         'custom window pad fight memory').split()


def verify(old, new):
    # Match a whole digit on both frames, including the four lower ink rows.
    # Group by pixel transition so the timer can tick during the clip.
    options = {}
    for u,w in zip(U, WIDTH):
        a,b = [image(*atlas(root/'vfinal/trace','G2-status'),u,w) for root in (old,new)]
        ink = a!=0
        assert np.array_equal(ink,b!=0) and np.array_equal(a[1:],b[1:])
        for dx in np.flatnonzero(a[0]!=b[0]):
            key = a[0,dx],b[0,dx]
            options.setdefault(key,[]).append((dx,w,ink,a[ink],b[ink]))
    total = 0
    for name in CLIPS:
        width = 640 if name in ('slot','memory') else 512
        pairs = [np.memmap(root/f'footage/R{ver}-{name}.rgb',dtype='<u2',mode='r')
                 .reshape(120,240,width) for root,ver in ((old,22),(new,23))]
        changed = 0
        for i,(a,b) in enumerate(zip(*pairs)):
            for y,x in zip(*np.where(a!=b)):
                for dx,w,mask,p,q in options[a[y,x],b[y,x]]:
                    left = x-dx
                    if left<0 or left+w>width or y+5>240:
                        continue
                    area = np.s_[y:y+5,left:left+w]
                    if np.array_equal(a[area][mask],p) and np.array_equal(b[area][mask],q):
                        break
                else:
                    raise AssertionError((name,i,x,y))
                changed+=1
        assert bool(changed)==(name in ('main','serge','armor','kid','equip','elements'))
        total+=changed
        print(name,changed)
    print(len(CLIPS)*120,'frame pairs,',total,'changed pixels. All matched digit tops.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    verify(*map(Path,sys.argv[1:]))
