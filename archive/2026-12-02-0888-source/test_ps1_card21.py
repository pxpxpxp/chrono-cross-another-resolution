"""Compare matching PS1, R20 and R21 card draws, visible rows and loading clocks."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

import numpy as np

import test_ps1_font_trace as gpu
from test_ps1_card20 import bright, sample, target as r20
from test_ps1_preflight18 import SCENES, write


ROUNDED = {0x1786:'S', 0x1751:'O', 0x2c1:'C', 0x179f:'U'}


def r21(q):
    x,y,end,b,u,v,l,k = r20(q)
    if u in ROUNDED and l-u==4096 and b-y==8:
        return (x,y,end,b-1,u+256,v+256,l-256,k-256)
    return r20(q)


def edges(pixels):
    rows = np.flatnonzero(bright(pixels).any(axis=1))
    assert rows.size
    return int(rows[0]),int(rows[-1])


def card(stock,old,new,out):
    results = []
    for d,mb,key in [(1,2,'H1'),(1,8,'H8'),(2,2,'H2'),(2,8,'H9')]:
        a,_ = sample(old,key+'-choice',False)
        b,_ = sample(new,key+'-choice',False)
        assert np.array_equal(a,b)
        for scene in ('selector','second','empty1','empty2'):
            tag = key+'-'+scene
            orig,reference = sample(stock,f'A{d}-'+scene)
            prev,baseline = sample(old,tag)
            now,commands = sample(new,tag)
            assert orig.shape==(480,640) and prev.shape==now.shape==(240,640)
            assert gpu.page(tag,15)==gpu.page(key+'-selector',15)
            assert len(commands)==len(baseline)==len(reference)==15
            selector = scene in ('selector','second')
            quads = gpu.quads(reference[0],0x2c3c)
            assert len(quads)==(59 if selector else 35)
            for before,after in zip(baseline,commands):
                assert gpu.quads(before,0x2c3c)==sorted(map(r20,quads))
                assert gpu.quads(after,0x2c3c)==sorted(map(r21,quads))
            counts = Counter()
            edit = np.zeros_like(now,bool)
            words = defaultdict(list)
            for q in quads:
                x,y,r,b,u,v,l,k = q
                top,bottom = y//2+10,b//2+10
                area = np.s_[top:bottom,x:r]
                if u==0x0e2c:  # ellipsis
                    assert np.array_equal(now[area],prev[area])
                    continue
                a = orig[y+20:b+20,x:r]
                if u in ROUNDED:
                    assert edges(a)==(1,14)
                    assert edges(prev[area])==(1,7)
                    assert r21(q)!=r20(q)
                    counts[ROUNDED[u]] += 1
                    edit[area] = True
                else:
                    assert np.array_equal(prev[area],now[area])
                assert edges(now[area])==(0,6), (tag,x,y,edges(now[area]))
                # Verify every letter and number against its own source rows.
                assert np.array_equal(bright(now[area])[:7],bright(a[1:14:2])),(tag,x,y)
                if selector and top in (185,194) and 387<=x<425:
                    words[top].append((x,u,edges(prev[area]),edges(now[area])))
            if selector:
                assert sorted(words)==[185,194]
                for cells in words.values():
                    cells.sort()
                    assert [c[1] for c in cells]==[0x1786,0x172e,0x1751,0x1792]
                    assert [c[2] for c in cells]==[(1,7),(0,6)]*2
                    assert [c[3] for c in cells]==[(0,6)]*4
            diff = now!=prev
            assert not (diff & ~edit).any(), (tag,int((diff & ~edit).sum()))
            assert counts==({'S':5,'O':7,'C':4,'U':1} if selector else {'S':1,'O':5,'C':2,'U':1})
            results.append((d,mb,scene,len(quads),*map(counts.get,'SOCU'),int(diff.sum()),
                            len(words),len(words)*2,0))
    write(out/'ps1-r21-rows.csv',
          'disc MiB scene placements S O C U changed_pixels slot_words R20_low_in_slot R21_low_in_slot',
          results)
    print('16 views x 15 command samples,',sum(r[3] for r in results)*15,'placements')
    print(sum(r[9] for r in results),'SLOT labels in final RGB565 frames,',
          sum(r[10] for r in results),'low letters in R20 and zero in R21')
    print('Only S/O/C/U cells differ. Every tested capital and digit spans bright rows 0 to 6.')


def clocks(old,new):
    with Path(__file__).with_name('ps1-r20-timing.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==11
    for item in rows:
        d,mb,delay,tap,fault = (item[k] for k in ['disc','MiB','delay','tap','fault'])
        key = d+('fail' if fault=='True' else '')+f'-{mb}-{delay}-{tap}'
        for ext in ('.times','.reads'):
            before = (old/('Z'+key+ext)).read_bytes()
            after = (new/('V'+key+ext)).read_bytes()
            assert before and before==after,key
    print('All 11 R20 clock and sector logs match, including both incomplete-prefix runs.')


def game(old,new):
    for mb in (2,8):
        for scene in SCENES:
            key = f'G{mb}-'+scene
            a,_ = sample(old/'trace',key)
            b,_ = sample(new/'trace',key)
            assert np.array_equal(a,b),key
        rows = [r.split() for r in (new/f'H{mb}.counts').read_text().splitlines()]
        assert [r[0] for r in rows]==['boot','name','intro']+['party','status','return']*6+['reopen']
        assert all(int(n)>0 and int(w)==0 for _,n,w in rows)
        for j in range(6):
            img = (new/'still'/f'H{mb}field{j}.ppm').read_bytes()
            assert img.startswith(b'P6\n320 240') and any(img[-320*240*3:])
        print(mb,'MiB Disc 1, 11 frames identical to R20, six Status returns and reopen,',
              sum(int(n) for _,n,w in rows),'draws, zero white runs')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    stock,old,new,out = map(Path,sys.argv[1:])
    card(stock,old/'trace',new/'trace',out)
    clocks(old/'bench',new/'bench')
    game(old,new)
