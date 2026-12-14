"""Read-only measurements of the US Status comparison and nine party cards.

Requires private R23 reel inputs and matching GPU traces. No patcher calls.
All y coordinates include the scanout border. Measure bounding ink and
same-row clearances separately, without resizing the frames.
"""
import csv
from pathlib import Path
import sys

import numpy as np
import test_ps1_font_trace as gpu
from test_ps1_live_caption import quads, check_hp


def green(image):
    return (image>>5)&63


def horizontal(a,b):
    return min(int(np.flatnonzero(right)[0]-np.flatnonzero(left)[-1]-1)
               for left,right in zip(a,b) if left.any() and right.any())


def stats(image,cmds,s):
    details=[]
    for y,fields in [(109,'STR 2 6 ACC 8 7 MAG 1 6'),
                     (125,'RES 2 1 AGL 1 1 M.RES. 1 3'),
                     (141,'STAMINA_RECOVERY 1 0')]:
        top=y*s//2
        ends=sorted(set((x,x+w,c,u) for x,v,w,h,c,u,_,_ in quads(cmds)
                        if 40<x<214 and c in (0x1832,0x34f6) and
                        v+10*s==top and h==5*s))
        assert len(ends)==len(fields.split()),(top,ends)
        last=None
        for name,(x,end,c,u) in zip(fields.split(),ends):
            mask=np.zeros((5*s,512),bool)
            mask[:,x:end]=green(image[top:top+5*s,x:end])>=32
            rows,cols=np.where(mask)
            assert len(cols)
            gap=horizontal(last,mask) if last is not None else None
            details.append((name,x,top,end-x,c,u,cols.min(),cols.max(),
                            top+rows.min(),top+rows.max(),gap))
            last=mask
    return details


def inspect(stock,active,footage,out):
    panel=[]
    refs={}
    photos={}
    for key,root,s in [('A1',stock,2),('G2',active,1),('G8',active,1)]:
        gpu.root=root
        photo=key+'-status'
        image=gpu.pixels(photo)
        assert image.shape==(s*240,512)
        photos[key]=image
        prefix='A1' if s==2 else 'R23'
        movie=np.memmap(footage/(prefix+'-serge.rgb'),mode='r',dtype='<u2').reshape(120,240*s,512)
        sel=np.s_[43*s:79*s,40:215]
        assert all(np.array_equal(frame[sel],image[sel]) for frame in movie)
        samples=[stats(image,cmd,s) for cmd in gpu.frames(photo)
                 if any(q[4]==0x1832 for q in quads(cmd))]
        assert len(samples)==(15 if s==2 else 10) and all(a==samples[0] for a in samples)
        refs[key]=samples[0]
        for screen,count in [('party',3),('status',1),('kid',1),('gear',1),('elements',3)]:
            name=key+'-'+screen
            g=green(gpu.pixels(name))
            # Locate each INNATE quad by its palette, width and first UV.
            origins=[sorted((x,y+10*s) for x,y,w,h,c,u,v,k in quads(cmd)
                            if (w,c,u,v)==(35,0x1832,202,102)) for cmd in gpu.frames(name)]
            origins=[o for o in origins if o]  # Some ticks retain the last draw.
            assert origins and all(v==origins[0] for v in origins) and len(origins[0])==count
            for x,y in origins[0]:
                region=g[:,x+4:x+35]
                bottom=max(i for i in range(y-4,y) if region[i].min()>=24)
                assert region[y].max()>=20
                gap=y-bottom-1
                if gap:
                    assert region[bottom+1:y].max()<20
                contact=int(np.count_nonzero(region[y]>=32)) if not gap else 0
                panel.append((key,screen,x,y,bottom,gap,contact))
    assert refs['G2']==refs['G8']
    check_hp(photos['A1'],photos['G2'],photos['G8'],'status')
    for old,new in zip(refs['A1'],refs['G2']):
        assert old[0]==new[0] and old[3:6]==new[3:6]
        assert new[1]==old[1]-(old[0]=='M.RES.') and new[2]==old[2]//2
    for key,rows in refs.items():
        pitch=2 if key=='A1' else 1
        assert [j for j,row in enumerate(rows) if row[-1]==0]==[2]
        zone=green(photos[key])[:,69:207]
        baseline=rows[-1][9]
        rule=next(i for i in range(baseline+1,baseline+6) if zone[i].min()>=30)
        assert rule-baseline-1==pitch
        print(key,'M.RES. gaps on shared rows',rows[15][-1],rows[16][-1],
              'clear rows below stamina',rule-baseline-1)
    assert len(panel)==27
    for key in refs:
        sub=[p for p in panel if p[0]==key]
        print(key,'INNATE gaps',sorted(set(p[-2] for p in sub)),
              'contacts',sum(p[-1]>0 for p in sub),'of',len(sub))
    with (out/'ps1-r23-gauge.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('capture scene x innate_top gauge_bottom clear_rows adjacent_bright_pixels'.split())
        w.writerows(panel)
    with (out/'ps1-r23-status.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('capture field x y width palette u ink_left ink_right ink_top ink_bottom shared_row_gap'.split())
        for key,rows in refs.items():
            w.writerows((key,*row) for row in rows)
    return photos


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    inspect(*map(Path,sys.argv[1:]))
