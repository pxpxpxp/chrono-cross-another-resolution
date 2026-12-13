"""Compare traced R6/R7 Controller lines against the original panel of the private video."""
from pathlib import Path
from hashlib import sha256
import csv,json,sys
import numpy as np
from cached_text import CHARS
from native_items import descriptor
from ps1_trials import read,VIDEO
from test_ps1_controller import load,controller,metrics,rows,Frame

# half-open 640 x 480 crop windows for individual lines
WINDOWS=[
    (0,0,'Field title',74,40,414,73),
    (1,0,'Battle title',74,40,414,73),
    (0,2,'Cancel action',136,132,421,159),
    (0,3,'Key Items',136,161,421,187),
    (0,11,'Right stick',161,387,421,412),
    (0,14,'R3 action',161,440,407,464),
]
TIMES=(74.1,76.8)


def title_model(gray,original,versions,frame,shared):
    # Estimate the glyph samples from the US reference using center-of-cell registration.
    # Use the companion's pre-tracking pen with the recovered US records.
    samples={}
    for row in [0,4,3,2,1]:
        for cmd in rows(original)[row]:
            x,y=cmd[1]&65535,cmd[1]>>16
            w,h=(cmd[3]&65535)-x,(cmd[5]>>16)-y
            xs=((np.arange(w)+x+0.5)*640/512).astype(int)
            ys=((np.arange(h)+y+0.5)*480/432).astype(int)
            ink=gray[np.ix_(ys,xs)]
            samples.setdefault((cmd[2],w,h),np.where(ink>=88,ink,0))
    shared.update(samples)
    models=[]
    for q in versions:
        grid=np.zeros((11,320))
        seq=rows(q)[0]
        stage=frame.draw(seq)
        assert len(stage)==2*len(seq)
        for i,cmd in enumerate(seq):
            x,y=cmd[1]&65535,cmd[1]>>16
            key=(cmd[2],(cmd[3]&65535)-x,(cmd[5]>>16)-y)
            atlas=shared[key]
            for packet in stage[2*i:2*i+2]:
                left=(packet[1]&65535)-32
                top=(packet[1]>>16)-21
                h=(packet[5]>>16)-(packet[1]>>16)
                first=((packet[2]&65535)-(cmd[2]&65535))//256
                assert first in (0,1)
                pixels=atlas[first::2]
                assert pixels.shape==(h,key[1])
                area=grid[top:top+h,left:left+key[1]]
                area[:]=np.where(pixels,pixels*(packet[0]&255)/128,area)
        models.append(grid.astype(int).tolist())
    return models


def check(r2,r6,r7,video,out):
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    out.mkdir(exist_ok=True)
    stock,(main,_,_,code),before,after=load(r2,r6,r7)
    fr=Frame(main,b'',5,0,0,0)
    shared={}
    evidence=[]
    logs=[]
    for mode,time in enumerate(TIMES):
        rgb=read(time,video)
        (out/f'{mode}.rgb').write_bytes(rgb.tobytes())
        gray=rgb.mean(axis=2)
        a,b=[controller(code,gfx).go(mode,controller=0) for gfx in (before,after)]
        original=controller(stock,after).go(mode,controller=0)
        original_rows=rows(original)
        models=title_model(gray,original,(a,b),fr,shared)
        (out/f'{mode}.json').write_text(json.dumps(models))
        r7rows=rows(b)
        base=metrics(fr,a)
        candidate=metrics(fr,b)
        # Original lettering with the 480i companion pen provides a coordinate
        # reference, distinct from both the supplied 480i patch and video.
        m_uv=descriptor(after[0x8d3c:],CHARS['M'])[2]
        for i,(old,row) in enumerate(zip(original_rows,r7rows)):
            assert len(old)==len(row)
            for j,(u,v) in enumerate(zip(old,row)):
                assert u[::2]==v[::2] and u[1]>>16==v[1]>>16
                if (v[2]&65535)==m_uv:
                    gaps=[(v[1]&65535)-(row[j-1][3]&65535) if j else None,
                          (row[j+1][1]&65535)-(v[3]&65535) if j+1<len(row) else None]
                    print('Page',mode,'row',i,'M gaps',gaps)
        for page,k,label,x,y,r,z in WINDOWS:
            if page!=mode:
                continue
            crop=gray[y:z,x:r]
            # Active 512 x 224. Map X to 640. The centered 240-line model
            # adds eight output rows. The archived video uses a different crop.
            l,t,end,d=candidate[k]
            left=round(l*1.25)
            e6=round(base[k][2]*1.25)
            e7=round(end*1.25)
            old_end=round((original_rows[k][-1][3]&65535)*1.25)
            assert left==round(base[k][0]*1.25) and t==base[k][1]
            if k==0:
                # Locate the red arrowheads only in the two sampled stock frames.
                red,green,blue=rgb[40:69].astype(int).transpose(2,0,1)
                _,ax=np.where((red>110)&(red-green>65)&(red-blue>65))
                gap_left=left-int(ax[ax<80].max())-1
                gap_right=int(ax[ax>410].min())-e7
                assert gap_left>0 and gap_right>0
                print(label,'estimated gaps to recorded red arrows',gap_left,gap_right)
            cuts=(72,78,84) if y>300 else (108,120,132)
            for cutoff in cuts:
                yy,xx=np.where(crop>=cutoff)
                low,high=int(xx.min()+x),int(xx.max()+x+1)
                logs.append((page,k,label,cutoff,low,high,left,e6,e7,old_end,t+8,d+8))
                assert abs(high-e7)<abs(high-e6)
                if cutoff==cuts[1]:
                    evidence.append(dict(mode=mode,row=k,label=label,box=[x,y,r,z],
                                         stock=[low,high],start=left,R6=e6,R7=e7))
                    print(label,'stock ink',low,high,'R6 and R7 right edges',e6,e7,
                          '480i pen with restored text',old_end,'240-line model Y',t+8,d+8)
        # Only compare the two letterforms on rows where both have visible ink.
        # The split is at X 297 in the dim 640-wide recording.
        for cut in (70,74,76):
            gaps=[]
            for row in gray[335:341]:
                tm=np.flatnonzero(row[284:297]>=cut)+284
                paren=np.flatnonzero(row[297:303]>=cut)+297
                if len(tm) and len(paren):
                    gaps.append(int(paren.min()-tm.max()-1))
            print('Page',mode,'analog suffix shared-row gaps at',cut,gaps)
    with (out/'controller.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('page row label cutoff stock_left stock_end x640 R6_end R7_end restored_480i_pen_end R7_y240 R7_bottom240'.split())
        writer.writerows(logs)
    (out/'controller.json').write_text(json.dumps(evidence))
    print('Right edge error decreased in all',len(logs),'threshold comparisons. Video ink vs command bounds only.')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
