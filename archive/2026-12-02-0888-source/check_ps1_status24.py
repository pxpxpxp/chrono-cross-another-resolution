"""Measure label weight, numeral weight and gaps on both native US Status profiles."""
import sys
from pathlib import Path

import numpy as np

from check_ps1_status23 import horizontal, green
from test_ps1_digit_frames23 import U
from test_ps1_live_caption import quads
from test_ps1_preflight18 import gpu, write

PROFILES={
    'status':('26','87','16','21','11','13','10'),
    'kid':('20','91','14','15','14','14','12'),
}
FIELDS=('STR','ACC','MAG','RES','AGL','M.RES.','STAMINA_RECOVERY')


def profile(folder,tag,scale,values):
    gpu.root=folder
    pic=gpu.pixels(tag)
    assert pic.shape==(240*scale,512)
    rows=[]
    for frame in gpu.frames(tag):
        run=[]
        for y in (109,125,141):
            top=y*scale//2
            run.extend(sorted(set((top,x,c,u,w) for x,v,w,h,c,u,_,_ in quads(frame)
                                  if 40<x<214 and c in (0x1832,0x34f6) and
                                  v+10*scale==top and h==5*scale)))
        if run:
            rows.append(run)
    assert rows and len(rows[0])==21 and all(row==rows[0] for row in rows)
    ink=[[],[]]
    result=[]
    for j,(field,pair) in enumerate(zip(FIELDS,values)):
        parts=rows[0][3*j:3*j+3]
        assert parts[0][2]==0x1832 and all(c==0x34f6 for _,_,c,_,_ in parts[1:])
        assert ''.join(str(U.index(u)) for _,_,_,u,_ in parts[1:])==pair
        masks=[]
        for i,(y,x,c,u,w) in enumerate(parts):
            data=green(pic[y:y+scale*5,x:x+w])//2
            mask=np.zeros((5*scale,512),bool)
            mask[:,x:x+w]=data>=16
            assert mask[0].any() and mask[-1].any()
            ink[int(i!=0)].extend(data[data>=16])
            masks.append(mask)
        a,b,c=masks
        assert horizontal(a,b)>=1
        result.append((field,pair,parts[0][0],parts[1][1],parts[2][1],
                       horizontal(a,b),horizontal(b,c)))
    return result,tuple(np.mean(p) for p in ink),pic


def measure(stock,prev,now,out):
    ledger=[]
    for scene,values in PROFILES.items():
        for label,folder,key,s in [('US',stock,'A1',2),('R23',prev,'G2',1),('R24',now,'G2',1),
                                   ('R24-8',now,'G8',1)]:
            fields,weights,pic=profile(folder,key+'-'+scene,s,values)
            if label=='US':
                reference=fields
            else:
                for a,b in zip(reference,fields):
                    assert a[:2]==b[:2] and a[2]//2==b[2] and a[3:5]==b[3:5]
            if label=='R23':
                prior=weights
            if label=='R24':
                capture=fields,weights
            if label.startswith('R24'):
                assert (fields,weights)==capture
                assert all(r[-1]>=1 for r in fields)
                assert weights[0]==prior[0] and abs(weights[0]-weights[1])<abs(prior[0]-prior[1])
            print(label,scene,'mean G at 16/31 and above, labels %.3f, digits %.3f'%weights,
                  'pair gaps',*(r[-1] for r in fields))
            ledger.extend((label,scene,*row) for row in fields)
    write(out/'ps1-r24-status.csv','build scene field value y x1 x2 label_gap pair_gap',ledger)


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    measure(*map(Path,sys.argv[1:]))
