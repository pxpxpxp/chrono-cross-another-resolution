"""Compare R14 (D) and R15 (F) live RGB565 clips and PPMs. No reference artwork required."""
from pathlib import Path
import sys

import numpy as np
from ps1_headings import letters

# Absolute bounds in the matching native 512 x 240 views. Each mask covers
# the union of the old and new word boxes, ending before the frame rule.
LIST={'equip':'Weapons','armor':'Armor','kidgear':'Weapons','slots':'Weapons',
      'slot1':'Accessories','slot2':'Accessories','slot3':'Accessories'}
CLIPS={'serge':'serge','dagger':'kidstatus','armor':'armor','kidgear':'kidgear',
       'acc':'acc','slots':'slot1'}


def read(p):
    header,raw=p.read_bytes().split(b'255\n',1)
    assert header==b'P6\n512 240\n'
    return np.frombuffer(raw,np.uint8).reshape(240,512,3)


def check(a,b,view):
    y=107 if view in LIST else 99
    boxes=[('Weapon',78,y,74,120),('Armor',80,y+24,77,113),
           ('Accessories',78,y+48,75,147)]
    if view in LIST:
        boxes.extend({'Weapons':[('Weapon',289,22,285,331),('s',331,23,331,337)],
                      'Armor':[('Armor',291,22,289,325)],
                      'Accessories':[('Accessories',289,22,286,358)]}[LIST[view]])
    changed=np.any(a!=b,axis=-1)
    n=changed.sum()
    ink=np.zeros_like(changed)
    for name,x,y,left,right in boxes:
        expected=np.array(letters(name))>0
        h,w=expected.shape
        assert x+w<=right
        ink[y:y+h,x:x+w]|=expected
        # All three color channels must clear the dark background. The
        # lightest background in these word boxes is below 90 in at least
        # one channel. Check weak edge pixels as well as bright strokes.
        actual=b[y:y+h,x:x+w].min(axis=2)>=90
        assert np.array_equal(actual,expected),(view,name,np.argwhere(actual!=expected))
        assert changed[y:y+h,left:right].any(),(view,name)
        changed[y:y+h,left:right]=False
    assert not changed.any(),(view,np.argwhere(changed)[:5])
    return n,ink


def test(folder):
    still,movie=folder/'still',folder/'movie'
    def pair(view):
        return [still/(k+'1'+view+'.ppm') for k in 'DF']
    masks={}
    for view in ['serge','kidstatus','acc',*LIST,*('retgear'+str(i) for i in range(6))]:
        a,b=map(read,pair(view))
        count,ink=check(a,b,view)
        print(view,count,'changed pixels, all inside headings')
        masks[view]=np.any(a!=b,axis=-1),ink
    for view in ['party','retmenu',*('retfield'+str(i) for i in range(6))]:
        a,b=pair(view)
        assert a.read_bytes()==b.read_bytes(),view
    print('Initial party, six returns and reopened party pixel-identical')
    for tag,view in CLIPS.items():
        a,b=[np.memmap(movie/(k+'1'+tag+'.raw'),mode='r',dtype='<u2').reshape(-1,240,512)
             for k in 'DF']
        assert len(a)==len(b)==165
        region,ink=masks[view]
        assert np.all((a!=b)==region)
        # Require the complete newly drawn lettering to stay fixed, including
        # strokes that happened to have the same color in the old version.
        frame=read(pair(view)[1])
        rgb565=((frame[:,:,0].astype('uint16')>>3)<<11) | ((frame[:,:,1].astype('uint16')>>2)<<5) | (frame[:,:,2]>>3)
        assert np.all(b[:,ink]==rgb565[ink])
        print(tag,len(a),'paired frames, stable delta and no other changed pixels')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test(Path(sys.argv[1]))
