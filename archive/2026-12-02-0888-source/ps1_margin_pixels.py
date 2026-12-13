"""Project a short native Items suffix using matching samples in the archived Equipment frame."""
from pathlib import Path
import json
import sys

import numpy as np
from cached_text import CHARS, extract
from native_items import graphics, descriptor, Native
from ps1_alignment import source, coverage
from ps1_margins import STEM, DISCS
from ps1_reference_cells import trace
from test_ps1_layout import Frame
from test_ps1_margins import panel, box
from test_origins import modules
from hashlib import sha256
import verify_r6

# Registered Equipment samples from the description and the equipped weapon.
SAMPLES=[('o',329,344),('w',136,216),('e',449,344),('r',457,344),('.',463,356)]


def sample(root,rev,src):
    p=(root/STEM.format(rev,1)).read_bytes()
    assert sha256(p).hexdigest()==(DISCS if rev==5 else verify_r6.DISCS)[1][1]
    m,_,_,c=modules(p)
    gfx=graphics(p)
    f=Frame(m,b'',4,0,0,0)
    cmds=Native(c,b'',4,0,0,0).trace(gfx,extract(p)[4],6)[0][-5:]
    text=np.zeros((224,512))
    frame=np.zeros_like(text)
    for (letter,sx,sy),cmd in zip(SAMPLES,cmds):
        _,_,uv,cl,w,h,page=descriptor(gfx[0x8d3c:],CHARS[letter])
        assert uv|cl<<16==cmd[2] and page&511==cmd[4]>>16
        raw=src[sy:sy+h,sx:sx+w]
        assert raw.shape==(h,w) and raw.max()>150
        ink=coverage(np.where(raw>=88,raw,0),trace(f,cmd))
        x,y,_,_=box(f.draw([cmd])[0])
        text[y:y+len(ink),x:x+w]=ink
    # Use the exact subset of the Equipment vertical strip shared by Items.
    # Frame list 54 starts at V 10 and spans 72 rows. List 62 starts at V 16.
    eq=panel(gfx,c,3)
    wall,=[k for k in eq if k[1]==486|(340<<16) and k[7]==489|(412<<16)]
    item,=[k for k in panel(gfx,c,4) if k[1]==491|(338<<16) and k[7]==494|(398<<16)]
    assert wall[2]+6*256==item[2] and wall[4]+6*256==item[4]
    assert wall[6]-6*256==item[6] and wall[8]-6*256==item[8]
    x,y,r,z=box(f.draw([item])[0])
    frame[y:z,x:r]=coverage(src[350:410,487:490],trace(f,item))
    assert frame[y:z,x:r].min()>=136 and (x,y,r,z)==(491,169,494,199)
    values=[]
    for cut in (64,88,112,128,136):
        mask=text>=cut
        overlap=int((mask & (frame>=cut)).sum())
        gap=int(x-np.nonzero(mask)[1].max()-1)
        values.append((cut,overlap,gap))
    print('R'+str(rev),'cutoff, shared bright cells, clear columns',values)
    if rev==5:
        assert all(n>0 and d<0 for _,n,d in values)
    else:
        assert all(n==0 and d>=2 for _,n,d in values)
    return {name:a[191:199,451:494].astype(int).tolist() for name,a in [('text',text),('wall',frame)]}


if __name__=='__main__':
    old,new,out=map(Path,sys.argv[1:])
    src=source('equipment').mean(axis=2)
    data={'R5':sample(old,5,src),'R6':sample(new,6,src)}
    assert data['R5']['wall']==data['R6']['wall']
    assert all(a[4:]==b[:-4] for a,b in zip(data['R5']['text'],data['R6']['text']))
    out.write_text(json.dumps(data))
    print('Registered Equipment pixels and CPU packet sampling. No Items capture or GPU compositing.')
