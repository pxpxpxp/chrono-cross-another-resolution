"""Check live R22/R23 WIND digits, including the restored top rows and retained frames."""
from pathlib import Path
import sys
import numpy as np

import test_ps1_font_trace as gpu
from test_ps1_live_caption import SCENES
from test_ps1_preflight18 import write

U = (6,14,22,31,39,47,56,64,72,80)
WIDTH = (7,6,8,8,8,8,7,8,8,8)
CAPS = (9,25,26,33,34,59,60,75,76,83,84)


def read(folder, tag):
    gpu.root = folder
    frames = gpu.frames(tag)
    assert not any(gpu.white(f) for f in frames)
    packets = []
    for frame in frames:
        digits = []
        for c in frame:
            if c[0]>>24 != 0x2c or c[2]>>16 != 0x34f6:
                continue
            x,y,u,v = c[1]&65535, c[1]>>16, c[2]&255, (c[2]>>8)&255
            if u not in U or v not in (20,21):
                continue
            w = WIDTH[U.index(u)]
            assert c[4]>>16 & 0x19f == 13 and c[0]&0xffffff == (78 if v==20 else 128)*0x10101
            for j,(dx,dy) in enumerate(((0,0),(w,0),(0,5),(w,5))):
                assert c[1+2*j]==((y+dy)<<16)+x+dx
                assert c[2+2*j]&65535==((v+2*dy)<<8)+u+dx
            digits.append((x,y+10,u,v))
        assert len(digits)%2==0
        assert [(x,y,u,20) for x,y,u,_ in digits[1::2]]==digits[::2]
        assert all(q[3]==21 for q in digits[1::2])
        packets.append(digits[::2])
    return gpu.pixels(tag),packets


def atlas(folder,tag):
    vram = np.fromfile(folder/(tag+'.vrm'),'<u2').reshape(512,1024)
    tex = np.stack([(vram[20:30,832:854]>>i)&15 for i in (0,4,8,12)],-1).reshape(10,88)
    pal = vram[211,864:880]
    return tex,np.stack([(pal>>i)&31 for i in (0,5,10)],-1).astype(int)


def image(t,pal,u,w):
    m = np.zeros((5,w),int)
    for phase,gain in enumerate((78,128)):
        ix = t[phase::2,u:u+w]
        rgb = (pal*gain//128) @ np.array([2048,64,1])
        m = np.where(ix,rgb[ix],m)
    return m


def check(old,new,out):
    rows=[]
    total=0
    for key in ('G2','G8'):
        for scene in SCENES:
            tag=key+'-'+scene
            a,prev=read(old,tag)
            b,curr=read(new,tag)
            assert prev==curr and a.shape==b.shape,tag
            # Use the last draw even when the final frame reuses a previous buffer.
            last=next((d for d in reversed(curr) if d),[])
            assert bool(last)==(scene in ('party','status','kid','gear','elements')),tag
            prediction=a.copy()
            changed=0
            if last:
                t,pal=atlas(old,tag)
                nt,npa=atlas(new,tag)
                assert np.array_equal(pal,npa)
                expected=t.copy()
                for x in CAPS:
                    g0,g1=pal[t[0:2,x],1]
                    assert g0==24 and 0<g1<20
                    expected[1,x]=np.flatnonzero(pal[:,1]==(3*g0+g1+2)//4)[0]
                assert np.array_equal(nt,expected),tag
                for x,y,u,_ in last:
                    w=WIDTH[U.index(u)]
                    p,q=image(t,pal,u,w),image(expected,pal,u,w)
                    area=np.s_[y:y+5,x:x+w]
                    mask=p!=0
                    assert np.array_equal(mask,q!=0) and not (p[1:]!=q[1:]).any()
                    assert np.array_equal(a[area][mask],p[mask]),(tag,x,y,u)
                    prediction[area][mask]=q[mask]
                    changed+=int((p!=q).sum())
            yy,xx=np.where(prediction!=b)
            assert not len(xx),(tag,len(xx),list(zip(xx[:5],yy[:5])))
            assert changed==(a!=b).sum()
            total+=changed
            rows.append((key,scene,len(curr),sum(map(len,curr)),len(last),changed))
    write(out,'mode scene frames digit_draws final_digits changed_pixels',rows)
    print(len(rows),'snapshots,',sum(r[3] for r in rows),'digit draws,',sum(r[4] for r in rows),
          'final digits,',total,'predicted top-row pixels, zero other differences.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    check(*map(Path,sys.argv[1:]))
