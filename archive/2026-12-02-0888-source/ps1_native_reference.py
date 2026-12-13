"""Private comparison inputs. Export only numeric fits into source control."""
import json
from struct import unpack_from
import numpy as np
from test_ps1_controller import pieces,packet,Frame
from test_ps1_profile_rows import PROBES,pen,read,table


def compare(data,video,folder):
    (main,_,_,code),gfx,_,ink = data
    ledger,charts = [],{}
    xx = ((np.arange(512)+.5)*640/512).astype(int)
    yy = ((np.arange(432)+.5)*480/432).astype(int)
    images = {}

    def photo(time):
        if time not in images:
            images[time]=read(time,video)[np.ix_(yy,xx)].mean(axis=2)
        return images[time]

    def check(time,name,source,level,ref):
        x,y,image = source
        mask = image>=level
        def score(dx,dy):
            sample = photo(time)[y+dy:y+dy+len(image),x+dx:x+dx+image.shape[1]]>=ref
            return round(2*int((mask&sample).sum())/(int(sample.sum())+int(mask.sum())),4)
        best,dx,dy = max((score(i,j),i,j) for i in range(-2,3) for j in range(-2,3))
        assert score(0,0)==best and best>.70
        ledger.append((time,name,x,y,level,ref,best,dx,dy))

    def board(title,time,x,y,w,h,live):
        archive = photo(time)[y:y+h,x:x+w]
        model = np.zeros((h//2,w))
        for a,b,mask in live:
            left,top = a-x,b-y//2
            assert left>=0 and top>=0
            part = model[top:top+len(mask),left:left+mask.shape[1]]
            assert part.shape==mask.shape
            part[mask>0] = mask[mask>0]
        charts[title] = [archive.astype(int).tolist(),model.astype(int).tolist()]

    def draw(frame,cmd):
        group = frame.draw([cmd])
        u,v,img = ink.art(group[0])
        for add in group[1:]:
            a,b,mask = ink.art(add)
            assert (u,v)==(a,b)
            img[mask>0] = mask[mask>0]
        return u,v,img

    frame = Frame(main,b'',5,0,0,0)
    suffix = []
    for off,rec in pieces(gfx,66):
        if rec[1]>=0:
            continue
        cmd, = packet(rec,32,306,True)
        for time in (74.1,76.8):
            check(time,hex(off),ink.art(cmd),128,64)
        # Show the dim state on the same neutral ground.
        suffix.append(draw(frame,(0x2c404040,*cmd[1:])))
    board('analog',74.1,40,298,204,22,suffix)
    frame = Frame(main,b'',3,0,0,0)
    group = []
    for offset,x,y in [(0x3af4,42,42),(0x37c0,192,121),(0x37b0,200,121)]:
        rec = unpack_from('<hhHHBBH',gfx,offset)
        cmd, = packet(rec,x,y,True)
        for time in (37.5,40.,58.5,160.):
            check(time,hex(offset),ink.art(cmd),112,112)
        group.append(draw(frame,cmd))
    board('recovery',160.,64,118,152,14,group)
    forge = []
    for n in (2,9,10):
        _,time,mode,x,y,_,text = PROBES[n]
        fr = Frame(main,b'',mode,0,0,0)
        letters = fr.draw(pen(code,gfx,mode,text,x,y))
        cells = [ink.pair(letters[i:i+2]) for i in range(0,len(letters),2)]
        if n==2:
            board('profile',time,52,242,163,24,cells)
        else:
            forge.extend(cells)
    board('forge',123.,28,322,105,38,forge)
    table(folder/'fits.csv','time piece x y native_threshold video_threshold dice dx dy',ledger)
    (folder/'private.json').write_text(json.dumps(charts))
    print('Registered analog pieces and Recovery parts',len(ledger),'fits, minimum Dice',
          min(v[6] for v in ledger[:12]),min(v[6] for v in ledger[12:]))
