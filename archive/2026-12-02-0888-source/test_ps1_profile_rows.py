"""Register transcribed US text to the archive. These are pen probes, not caller traces."""
import csv
import json
from pathlib import Path
from string import ascii_letters
import sys
import numpy as np

from test_ps1_confirm import (bounds, Frame, load, restore, sha256, STEM, DIGEST, graphics,
                             modules, VIDEO, read, trace, coverage, table, CHARS, descriptor)
from test_ps1_pen import Pen
from ps1_tracking_pixels import pair_gap

PIP = ('Guinea Pig Experiment', 'Age: Unknown (M)', 'Origin: Viper Manor Lab',
       'Height: Unknown', 'Weight: Unknown', 'Build: Unknown', 'Dominant Paw Unknown')
# Left and top in the registered 512-column archive. Right is the Profile frame or a crop limit elsewhere.
PROBES = [('Profile',160.,1,54,196+i*24,215,s) for i,s in enumerate(PIP)] + [
    ('Roster',175.5,0,24,200,98,'Zoah'), ('Roster',175.5,0,24,320,98,'Zappa'),
    ('Forge',123.,4,30,324,165,'No. equipped'), ('Forge',123.,4,30,340,165,'No. stockpiled')]


def counters(mask):
    # Four-connected dark regions, excluding everything that reaches the exterior.
    dark = set(zip(*np.where(~np.pad(mask,1))))
    pockets = -1
    while dark:
        pockets += 1
        stack = [dark.pop()]
        while stack:
            x,y = stack.pop()
            for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if p in dark:
                    dark.remove(p)
                    stack.append(p)
    return pockets


def pen(code, gfx, mode, word, x, y):
    p = Pen(code,b'',mode,0,0,0)
    p.setup(gfx)
    delta = x-32 + ((y-64)<<16)
    return [tuple(w+delta if i&1 else w for i,w in enumerate(cmd))
            for cmd in p.case(word,0x801d5c04)[2]]


def track(out, all_rows):
    def previous(path, field):
        with path.open() as f:
            return {r['letter']:int(r[field]) for r in csv.DictReader(f)}
    here = Path(__file__).resolve().parent
    prior = [previous(here/'ps1-r7-letters.csv','sampled_ink'),
             previous(here/'ps1-r8-letters.csv','instances'),
             previous(out/'card_letters.csv','samples')]
    data = []
    for ch in sorted(ascii_letters):
        counts = [v[ch] for v in prior]
        counts.extend(sum(row[3]==ch and row[0]==group for row in all_rows)
                      for group in ('Profile','Roster','Forge'))
        data.append([ch,*counts,sum(counts)])
    missing = ''.join(r[0] for r in data if not r[-1])
    print('Missing registered samples',missing)
    assert missing=='JXj'
    table(out/'coverage.csv','letter earlier_r7 earlier_r8 dialogs profile roster forge total',data)


def probe(stock, main, code, gfx, video, out):
    pictures, boards = {}, {}
    results, shapes, atlas, adjacent = [], [], {}, {}
    for n,(menu,sec,mode,x,y,edge,text) in enumerate(PROBES):
        if sec not in pictures:
            rgb = read(sec,video)
            xx = ((np.arange(512)+.5)*640/512).astype(int)
            yy = ((np.arange(432)+.5)*480/432).astype(int)
            pictures[sec] = rgb[np.ix_(yy,xx)].mean(axis=2)
        source = pictures[sec]
        fr = Frame(main,b'',mode,0,0,0)
        old, new = (pen(v,gfx,mode,text,x,y) for v in (stock,code))
        assert len(old)==len(new)==len(text.replace(' ',''))
        output = fr.draw(new)
        assert len(output)==2*len(new)
        projected = np.zeros((10,edge-x))
        masks, gaps = [], []
        for i,(ch,p,q) in enumerate(zip(text.replace(' ',''),old,new)):
            assert p[::2] == q[::2]
            a,b,d,e = bounds(p)
            u,v,r,z = bounds(output[2*i])
            assert v==b//2 and r<=edge and z<=y//2+10
            raw = source[b:e,a:d].copy()
            if menu=='Profile' and ch in 'ptk':
                atlas.setdefault(ch, raw)
            if menu=='Forge':
                # Shared rows at the stock 16-line pitch. Use isolated Profile
                # p/k/t samples instead of counting a neighbor as a second stem.
                if ch in 'pkt':
                    assert atlas[ch].shape==raw.shape
                    raw = atlas[ch]
                if ch=='q':
                    # Only the right leg continues below row 15. The left
                    # cluster belongs to the t beneath, separated at X 68.
                    assert np.all(raw[16:,4]<88)
                    raw[16:,:4]=0
                if n==10 and ch=='c':
                    raw[:3,:]=0  # top three rows cross the first p's tail
                if n==10 and ch=='o' and i==5:
                    raw[:3,:]=0  # exclude the preceding q in the same way
            mask = coverage(np.where(raw>=88,raw,0),trace(fr,q))
            assert mask.shape == (z-v,r-u)
            projected[v-y//2:z-y//2,u-x:r-x] = mask
            if (n,i) in ((9,4),(9,7),(10,4),(10,7)):
                adjacent[n,i] = (u,v,mask)
            if masks and u-masks[-1][0]-masks[-1][2].shape[1]==1:
                gap = pair_gap(masks[-1],(u,v,mask),88)
                if gap is not None:
                    gaps.append(gap)
            masks.append((u,v,mask))
            if ch not in ascii_letters:
                continue
            assert descriptor(gfx[0x8d3c:],CHARS[ch])[2]==(q[2]&65535)
            assert raw.max()>=135 and mask.max()>=112
            values = []
            for cut in (100,112,128):
                values.extend([counters(raw>=cut),counters(mask>=cut)])
            def stems(row):
                lit = row>=112
                return int(np.count_nonzero(lit & ~np.r_[False,lit[:-1]]))
            if ch in 'Mm':
                assert stems(raw[13]) == stems(mask[6]) == 3
            shapes.append([menu,n,i,ch,a,b,d,e,u,v,r,z,*values,stems(raw[13]),stems(mask[6]),
                           int(np.where(raw>=112)[0].max()),int(np.where(mask>=112)[0].max())])
        assert min(gaps)>=1
        if menu=="Profile":
            assert edge-bounds(new[-1])[2]>=2
        end = bounds(new[-1])[2]
        ink_end = int(np.where(projected>=112)[1].max())+x+1
        results.append([menu,n,sec,x,y,bounds(old[-1])[2],x,y//2,end,edge-end if menu=="Profile" else "",
                        round(x*1.25),y//2+8,round(end*1.25),ink_end,len(gaps),min(gaps)])
        if menu=='Profile':
            assert (source[y:y+18,edge]>110).all()
        if n in (0,1,2,6,7,8,9,10):
            boards[n] = [source[y:y+20,x:edge].astype(int).tolist(),projected.astype(int).tolist()]
    pairs = []
    # An isolated sensitivity test only. The frame at this registration
    # leaves no room below the lower p descender.
    assert all(pictures[123.][yy,30:209].min()>110 for yy in (319,359))
    for cut in (88,100,112,128):
        q,p,t,k = [adjacent[key] for key in ((9,4),(9,7),(10,4),(10,7))]
        for tag,offset,lift in [('pre_t',-1,0),('R8',0,0),('probe',0,1)]:
            distances = []
            for left,right in (((t[0]+offset,t[1],t[2]),(q[0],q[1]-lift,q[2])),
                               ((p[0],p[1]-lift,p[2]),(k[0]+offset,k[1],k[2]))):
                distances.append(pair_gap(left,right,cut))
            pairs.append((tag,cut,*distances))
    assert all(g is None or g>=1 for tag,cut,*gaps in pairs if tag=='R8' and cut>=112 for g in gaps)
    assert all(g is None or g>=1 for tag,cut,*gaps in pairs if tag=='probe' for g in gaps)
    print('Projected shared-row gaps at the forge',pairs)
    table(out/'tails.csv','variant cutoff t_to_q p_to_k',pairs)
    assert sum(row[3]=='Z' for row in shapes)==2
    print('Extra enclosed regions at 112', [v[3] for v in shapes if v[14]<v[15]])
    print('Lost enclosed regions at 112', [v[3] for v in shapes if v[14]>v[15]])
    print('Rows',len(results),'letters',len(shapes),'pairs',sum(r[-2] for r in results))
    track(out,shapes)
    table(out/'registered.csv','menu row seconds ref_x ref_y ref_end x y end gap x640 y240 end640 '
          'ink_end pairs min_gap',results)
    table(out/'shapes.csv','menu row index letter ref_x ref_y ref_end ref_bottom x y end bottom '
          'holes100 proj100 holes112 proj112 holes128 proj128 stems13 stems6 last112 proj_last112',shapes)
    (out/'strips.json').write_text(json.dumps(boards))


def check(r2,r6,r7,r8,video,out):
    if not __debug__:
        raise RuntimeError("Run without -O")
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    stock, parts, _, old = load(r2,r6,r7)
    gfx = restore(old)
    for d in (1,2):
        patch = (r8/STEM.format(8,d)).read_bytes()
        assert sha256(patch).hexdigest()==DIGEST[d]
        assert modules(patch)==parts and graphics(patch)==gfx
    probe(stock,parts[0],parts[3],gfx,video,out)


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
