"""Compare private Disc 1 US 480i, 1.5 and candidate heading captures.

Arguments are the original trace directory, 1.5 and candidate roots
(each containing trace, still and counts), the 1.5 race directory and output CSV.
"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from test_ps1_card20 import sample
from test_ps1_live_caption import SCENES, green, letters, quads
from test_ps1_preflight18 import write
from test_ps1_speed15 import Clip

SCANS = dict(party=15,status=10,kid=10,elements=15)
# Bounds are exclusive on the right and bottom, with scanout borders included.
ORIGINAL = dict(party=(381,22,490,27),elements=(357,22,490,27))


def rgb(pal,gain):
    levels = np.stack([(pal>>i)&31 for i in (0,5,10)],-1).astype(int)
    return np.minimum(31,levels*gain//128) @ [2048,64,1]


def texture(vram,page):
    assert page&0x180==0
    x,y = (page&15)*64,(page&16)*16
    tile = vram[y:y+256,x:x+64]
    return np.stack([(tile>>i)&15 for i in (0,4,8,12)],-1).reshape(256,256)


def palette(vram,clut):
    x,y = (clut&63)*16,clut>>6
    return vram[y,x:x+16]


def heading(c):
    # The region is empty outside these titles and the brown tiled ground.
    return c[0]>>24==0x2c and (c[1]&65535)>=330 and 7<=(c[1]>>16)<20


def render(root,tag,cmds,img):
    vram = np.fromfile(root/(tag+'.vrm'),'<u2').reshape(512,1024)
    tile = texture(vram,14)[128:192:2,:64]
    bg = np.tile(rgb(palette(vram,0x3038),128)[tile],(8,8))[(np.arange(240)-10)%32,:]
    pred = bg.copy()
    boxes = np.zeros_like(pred,bool)
    for c in cmds:
        x,y = c[1]&65535,(c[1]>>16)+10
        w,h = (c[3]&65535)-x,(c[5]>>16)+10-y
        u,v = c[2]&255,(c[2]>>8)&255
        assert 330<=x<x+w<=512 and 17<=y<y+h<=30,(tag,x,y,w,h)
        source_h = ((c[6]>>8)&255)-v
        step = source_h//h
        assert source_h in (h,2*h,2*h+1) and step in (1,2)
        assert c[2]>>16==0x34f6 and (c[4]>>16)&0x19f==13
        assert (c[0]&0xffffff)==(c[0]&255)*0x10101
        for k,(dx,dy,dv) in enumerate(((0,0,0),(w,0,0),(0,h,source_h),(w,h,source_h))):
            assert c[1+2*k]==((y-10+dy)<<16)+x+dx
            assert c[2+2*k]&65535==((v+dv)<<8)+u+dx
        field = texture(vram,c[4]>>16)
        ix = field[v:v+h*step:step,u:u+w]
        colors = rgb(palette(vram,c[2]>>16),c[0]&255)
        dest = pred[y:y+h,x:x+w]
        dest[:] = np.where(ix,colors[ix],dest)
        boxes[y:y+h,x:x+w] = True
    region = np.s_[17:30,330:512]
    diff = np.argwhere(pred[region]!=img[region])
    assert not len(diff),(tag,len(diff),diff[:8])
    yy,xx = np.where(boxes)
    return boxes,(xx.min(),yy.min(),xx.max()+1,yy.max()+1)


def layout(key,frames):
    # Discard only unused high UV halves when comparing repeated title draws.
    def norm(c):
        return (*c[:6],c[6]&65535,c[7],c[8]&65535)
    commands = [[norm(c) for c in f if heading(c)] for f in frames]
    draws = [d for d in commands if d]
    assert draws and all(d==draws[0] for d in draws),key
    return draws[0],[bool(d) for d in commands]


def game(stock,old,new,out):
    rows = []
    for mb in (2,8):
        origins = []
        count = samples = 0
        for scene in SCENES:
            key = f'G{mb}-'+scene
            orig,ref = sample(stock,'A1-'+scene)
            a,prev = sample(old,key)
            b,curr = sample(new,key)
            assert a.shape==b.shape==(240,orig.shape[1]) and orig.shape[0]==480
            assert len(prev)==len(curr)==15
            origins.extend(letters(list(quads(ref[0])),list(quads(curr[0])),scene))
            title = scene in SCANS
            for f,g in zip(prev,curr):
                def fixed(frame):
                    return list(quads(c for c in frame if not title or not heading(c)))
                first,second = fixed(f),fixed(g)
                assert first==second,key
                count += len(first)
            diff = a!=b
            if not title:
                assert not diff.any(),(key,diff.sum(),np.argwhere(diff)[:5])
                rows.append((mb,scene,len(curr),0,'','','','',0))
                continue
            p,po = layout(key,prev)
            q,qo = layout(key,curr)
            assert po==qo and sum(po)==SCANS[scene],key
            samples += sum(po)
            cover,base = render(old,key,p,a)
            edit,box = render(new,key,q,b)
            assert base==ORIGINAL['elements' if scene=='elements' else 'party']
            assert not (diff & ~(cover|edit)).any(),key
            assert diff.any(),key
            assert (box[0],box[2])==(base[0],base[2]),(key,box)
            assert box[1] in (19,20) and box[3]==28,(key,box)
            left,top,right,stop = box
            parts = [(x,y,w,h,u,v) for x,y,w,h,c,u,v,g in quads(ref[0])
                     if x>=330 and y in (25,26) and c==0x34f6]
            assert parts==([(357,25,114,10,112,95),(471,26,19,9,186,76)] if scene=='elements'
                           else [(381,25,109,10,8,85)])
            assert list(quads(q))==[(x,top-10,w,stop-top,0x34f6,u,v,128)
                                   for x,y,w,h,u,v in parts],key
            for cmd in q:
                assert ((cmd[6]>>8)&255)-((cmd[2]>>8)&255)==stop-top
            assert np.all(green(orig[54,left:right])==18)
            assert np.array_equal(b[stop-1,left:right],orig[54,left:right]),key
            rows.append((mb,scene,len(curr),sum(qo),*box,int(diff.sum())))
        assert len(origins)==912 and samples==50
        print(mb,'MiB,',samples,'title samples,',count,'other matched menu primitives,',
              len(origins),'US glyph origins, zero off-title differences.')
    assert [r[1:] for r in rows[:11]]==[r[1:] for r in rows[11:]]
    write(out,'MiB scene samples title_samples x y right_exclusive bottom_exclusive changed_pixels',rows)
    return rows


def ppm(path):
    img = np.asarray(Image.open(path)).astype(np.uint16)
    return ((img[:,:,0]>>3)<<11)|((img[:,:,1]>>2)<<5)|(img[:,:,2]>>3)


def returns(old,new,race,rows):
    for mb in (2,8):
        key = f'H{mb}'
        draw = f'G{mb}-party'
        logs = [(folder/(key+'.counts')).read_text().splitlines() for folder in (old,new)]
        for log in logs:
            seq = [r.split() for r in log]
            assert [r[0] for r in seq]==['boot','name','intro']+['party','status','return']*6+['reopen']
            assert all(int(n)>0 and int(w)==0 for _,n,w in seq)
        p,q = [sample(root/'trace',draw)[0] for root in (old,new)]
        mask = p!=q
        entry = next(r for r in rows if r[0:2]==(mb,'party'))
        assert mask.sum()==entry[-1]
        crop = np.s_[17:30,330:512]
        pose = np.s_[50:210,258:430]
        clip = Clip(race,f'C{mb}')
        phases = {}
        for scene in ['name','field']+[s+str(i) for i in range(6) for s in ('party','gear','field')]+['reopen']:
            tag = key+scene+'.ppm'
            a,b = [ppm(folder/'still'/tag) for folder in (old,new)]
            assert a.shape==b.shape and b.any(),tag
            if scene.startswith('field') or scene=='name':
                assert np.array_equal(a,b),tag
                if scene.startswith('field'):
                    assert b.shape==(240,320),tag
            else:
                assert np.array_equal(a[crop],p[crop]) and np.array_equal(b[crop],q[crop]),tag
                predicted = a.copy()
                predicted[mask] = q[mask]
                if scene.startswith('gear') and not np.array_equal(a[pose],b[pose]):
                    # The idle animation can land on a different frame. Do
                    # not mask the sprite. Require the entire region to match
                    # an independent 1.5 capture of the same party member.
                    for i in range(660,821):
                        baseline = clip.frame(i)
                        if baseline.shape==b.shape and np.array_equal(baseline[pose],b[pose]):
                            predicted[pose] = baseline[pose]
                            phases[tag] = i
                            break
                assert np.array_equal(predicted,b),tag
        print(mb,'MiB, six Status returns plus reopen, 13 stable menu headings and unchanged field snapshots.')
        print(mb,'MiB, differing idle poses matched to independent 1.5 race steps',phases)


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    stock,old,new,race,out = map(Path,sys.argv[1:])
    rows = game(stock,old/'trace',new/'trace',out)
    returns(old,new,race,rows)
