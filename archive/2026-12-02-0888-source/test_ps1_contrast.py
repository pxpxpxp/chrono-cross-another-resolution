"""R9 menu contrast. Archive measurements, sampled glyphs and host-only alternatives."""
from collections import Counter
from itertools import product
from pathlib import Path
from string import ascii_letters
import sys

import numpy as np
from scipy.ndimage import label,generate_binary_structure
from ps1_r7_compare import registered,SHOTS
from test_ps1_native_ink import (Frame, pen, extent, convert, gaps, read, table, CHARS, descriptor,
                                 VIDEO, sha256)
from ps1_letter_search import DIGEST, STEM, modules, graphics, Ink, texture
from test_ps1_vertical import HASHES

GAINS = (64,112,128)
CUTS = (96,104,112,120,128,136)


def holes(grid,cut,connect=1):
    return label(np.pad(grid<cut,1,constant_values=True),generate_binary_structure(2,connect))[1]-1


def pocket_rows(grid,cut):
    # Keep the upper and lower openings distinct. A count can match
    # even when the surviving dark region is in the opposite half.
    a,n = label(np.pad(grid<cut,1,constant_values=True))
    halves = [0,0]
    for k in range(2,n+1):
        mid = (np.where(a==k)[0].mean()-.5)/len(grid)
        halves[int(mid>=.5625)] += 1
    return tuple(halves)


def components(grid,cut):
    return label(grid>=cut,generate_binary_structure(2,2))[1]


def runs(row):
    return int(np.count_nonzero(row & ~np.r_[False,row[:-1]]))


def shape(main,code,gfx,ink,out):
    frame = Frame(main,b'',5,0,0,0)
    results,choices = [],[]
    masks = {}
    for ch in sorted(ascii_letters):
        default, = pen(code,gfx,5,ch,32,64)
        for gain in GAINS:
            cmd = (0x2c000000+0x10101*gain,*default[1:])
            src = ink.quad(cmd)[2]
            pair = frame.draw([cmd])
            assert len(pair)==2
            dst = ink.pair(pair)[2]
            primary = ink.quad(pair[1])[2]
            assert np.array_equal(primary,src[1::2])
            dim = ink.quad((0x2c000000+0x10101*(gain//2),*cmd[1:]))[2]
            assert np.array_equal(dst>0,(src[::2]>0)|np.pad(primary>0,((0,len(src)%2),(0,0))))
            masks[ch,gain] = src,dst,dim
            for level in CUTS:
                cut = gain*level/128
                def metrics(grid,base):
                    y,x = np.where(grid>=cut)
                    return (int(y.min()),int(y.max()),holes(grid,cut),holes(grid,cut,2),
                            components(grid,cut),runs(grid[base]>=cut))
                a,b,c = metrics(src,13),metrics(dst,6),metrics(primary,6)
                if ch in 'Mm':
                    assert a[-1]==b[-1]==c[-1]==3 and (b[1]==c[1]==6 or level==96)
                results.append((ch,gain,level,*a,*b,*c))
    assert len(results)==936
    assert {r[0] for r in results if r[2]==112 and r[5]!=r[11]}==set('as')
    cols = ' '.join(prefix+'_'+k for prefix in ('native','dual','primary')
                    for k in ('first','last','holes4','holes8','components8','stems'))
    table(out/'ps1-r9-contrast.csv','letter gain relative '+cols,results)
    for gain in GAINS:
        part = [row for row in results if row[1:3]==(gain,112)]
        print('Gain',gain,'changed counters (four / eight)',
              *[''.join(r[0] for r in part if r[k]!=r[k+6]) for k in (5,6)],
              'M/m stem runs',[(r[0],r[8],r[14],r[20]) for r in part if r[0] in 'Mm'])
    # Compare all choices of which member of each source pair receives
    # full gain. Only nonempty pairs of a/s vary. No texels or code edited.
    for ch in 'as':
        for bits in product((0,1),repeat=6):
            rows = 2*np.arange(8)+np.array((0,0,*bits))
            error4,error8,broken,moved,weight,mae,wrong,wrong112 = (0,)*8
            for gain in GAINS:
                src,base,half = masks[ch,gain]
                fore = src[rows^1]
                trial = np.where(fore>0,fore,half[rows])
                if not any(bits):
                    assert np.array_equal(trial,base)
                area = src.reshape(8,2,-1).mean(axis=1)
                mae += np.mean(abs(trial-area))*128/gain
                assert np.array_equal(trial>0,base>0)
                for level in CUTS:
                    cut = level*gain/128
                    mismatch = int(pocket_rows(trial,cut)!=pocket_rows(src,cut))
                    wrong += mismatch
                    wrong112 += int(level==112)*mismatch
                    error4 += abs(holes(trial,cut)-holes(src,cut))
                    error8 += abs(holes(trial,cut,2)-holes(src,cut,2))
                    broken += int(components(trial,cut)>components(src,cut))
                    # Track both the normal pass and its foreground-only fallback.
                    for a,b in ((trial,base),(fore,src[1::2])):
                        old,new = [np.flatnonzero((g>=cut).any(axis=1)) for g in (b,a)]
                        moved += int(old[0]!=new[0] or old[-1]!=new[-1])
                    weight += abs(int((trial>=cut).sum())-int((base>=cut).sum()))
            choices.append((ch,'+'.join(str(k+2) for k,b in enumerate(bits) if b) or 'R9',
                            error4,error8,broken,moved,weight,round(float(mae/3),4),wrong,wrong112))
        group = [r for r in choices if r[0]==ch]
        base = group[0]
        good = [r for r in group if r[2]<base[2] and r[3]<base[3] and r[4]<=base[4]
                and not r[5] and r[7]<=base[7] and not r[9]]
        assert not good
        # Flipping pair 3 alone fixes the count by painting over the
        # hollow, not by maintaining a channel through the left side.
        for gain in GAINS:
            src,base,half = masks[ch,gain]
            assert (src[6,:6]>=112*gain/128).all()
            assert (base[3,2:4]<112*gain/128).all()
        print(ch,'R9',group[0],'improved counters, no worse fragmentation or mean error, fixed span and pocket match at 112',good)
    table(out/'ps1-r9-phase.csv','letter flipped_rows error4 error8 fragmented shifted weight_delta mean_abs wrong_pair wrong_at_112',choices)


def grid_at(video,time):
    yy = ((np.arange(432)+.5)*480/432).astype(int)
    xx = ((np.arange(512)+.5)*640/512).astype(int)
    return read(time,video)[np.ix_(yy,xx)]


def scenes(stock,main,code,gfx,ink,video,out):
    ids = {descriptor(gfx[0x8d3c:],CHARS[ch])[2]:ch for ch in ascii_letters}
    frame = Frame(main,b'',5,0,0,0)
    data,letters = [],[]
    for scene in ('field','battle','custom'):
        photo = grid_at(video,SHOTS[scene])
        old,new = [registered(c,gfx,{},scene) for c in (stock,code)]
        assert len(old)==len(new)
        for i,(ref,cmds) in enumerate(zip(old,new)):
            assert len(ref)==len(cmds)
            gain = cmds[0][0]&255
            assert gain in GAINS and all(c[0]==cmds[0][0] for c in cmds)
            # Blue isolates letters on the orange option bar. Dim labels
            # have lower contrast against the textured background.
            image = photo[:,:,2] if gain==112 else photo.mean(axis=2)
            level = {64:67,112:84,128:112}[gain]
            cut = 112*gain/128
            source = [ink.quad(c) for c in ref]
            active = convert(frame,cmds,ink)
            hits = []
            for j,(p,q,(x,y,m),(u,v,a)) in enumerate(zip(ref,cmds,source,active)):
                assert p[::2]==q[::2] and v==y//2
                sample = image[y:y+len(m),x:x+m.shape[1]]
                mask = sample>=level
                hits.append((x,y,sample))
                ch = ids.get(p[2]&65535)
                if not ch:
                    continue
                dice = 2*int((mask&(m>=cut)).sum())/(int(mask.sum())+int((m>=cut).sum()))
                letters.append((scene,i,j,ch,gain,x,y,u,v,round(dice,4),holes(sample,level),
                                holes(m,cut),holes(a,cut),runs(a[6]>=cut),u*1.25,v+8))
            photo_box = extent(hits,level)
            native = extent(source,cut)
            bright = extent(active,cut)
            gap = min(gaps(active,1),default=999)
            assert gap>=1
            data.append((scene,i,gain,len(cmds),*photo_box,*native,*bright,gap,
                         bright[0]*1.25,bright[1]+8,bright[2]*1.25,bright[3]+8))
    assert len(data)==59 and len(letters)==699
    print('Rows',len(data),'letter instances',len(letters),'minimum horizontal gap',min(r[16] for r in data))
    for gain in GAINS:
        for ch in 'asMm':
            part = [r for r in letters if r[3:5]==(ch,gain)]
            if part:
                print('Observed',gain,ch,len(part),'minimum fit',min(r[9] for r in part),
                      'captured / native / R9 pockets',dict(Counter(r[10:13] for r in part)))
    table(out/'ps1-r9-tones.csv','menu row gain cells video_x video_y video_end video_bottom '
          'native_x native_y native_end native_bottom r9_x r9_y r9_end r9_bottom gap x640 y240 end640 bottom240',data)
    table(out/'ps1-r9-samples.csv','menu row cell letter gain stock_x stock_y r9_x r9_y dice '
          'video_holes native_holes r9_holes stems6 x640 y240',letters)


PROFILES = [
    ('Kid',157.375,('Mysterious Traveler','Age: 16 (F)','Origin: Unknown',
                     'Height: 5\'5"','Weight: 99lbs.','Build: Slender','Ambidextrous')),
    ('Serge',37.5,('Silent Protagonist','Age: 17 (M)','Origin: Arni',
                   'Height: 5\'7"','Weight: 128lbs.','Build: Ordinary','Right-handed')),
]


def profiles(stock,main,code,gfx,ink,video,out):
    frame = Frame(main,b'',1,0,0,0)
    results = []
    ids = {descriptor(gfx[0x8d3c:],CHARS[ch])[2]:ch for ch in ascii_letters}
    for actor,t,words in PROFILES:
        image = grid_at(video,t).mean(axis=2)
        previous = None
        for i,word in enumerate(words):
            x,y = 54,196+24*i
            old,new = [pen(c,gfx,1,word,x,y) for c in (stock,code)]
            assert len(old)==len(new)
            src = [ink.quad(c) for c in old]
            dst = convert(frame,new,ink)
            right = max(u+m.shape[1] for u,v,m in src)
            # Limit the fit to the text run. The moving character model
            # can overlap the far right of the otherwise empty first row.
            ref = np.zeros((20,right-x))
            for p,q,(u,v,m),(a,b,g) in zip(old,new,src,dst):
                assert p[::2]==q[::2] and b==v//2
                if ids.get(q[2]&65535) in ('M','m'):
                    assert runs(g[6]>=112)==3
                ref[v-y:v-y+len(m),u-x:u-x+m.shape[1]] = m
            def fit(dx,dy):
                photo = image[y+dy:y+dy+20,x+dx:right+dx]>=112
                return 2*int((photo&(ref>=112)).sum())/(int(photo.sum())+int((ref>=112).sum()))
            score = fit(0,0)
            assert score==max(fit(dx,dy) for dx in range(-3,4) for dy in range(-2,3)) and score>.89
            a,b,r,z = extent(dst,1)
            gap = min(gaps(dst,1))
            assert gap>=1 and r<215 and (previous is None or b-previous>=2)
            bright = extent(dst,112)
            results.append([actor,t,i,len(src),round(score,4),*extent(src,112),*bright,
                            a,b,r,z,gap,215-r,b-previous if previous else '',a*1.25,b+8,r*1.25,z+8])
            previous = z
    table(out/'ps1-r9-profiles.csv','actor time row cells dice stock_x stock_y stock_end stock_bottom '
          'bright_x bright_y bright_end bright_bottom x y end bottom gap inset clear_rows x640 y240 end640 bottom240',
          results)
    print('Profiles',len(results),'lines',sum(r[3] for r in results),'cells. Minimum Dice',min(r[4] for r in results),
          'right inset',min(r[18] for r in results),'clear rows',min(r[19] for r in results if r[19]!=''))


def load_pair(r2,r9):
    for disc in (1,2):
        old = (r2/f'Chrono_Cross_PS1_Layout_480i_R2_Disc{disc}.bps').read_bytes()
        new = (r9/STEM.format(9,disc)).read_bytes()
        assert sha256(old).hexdigest()==HASHES[disc-1] and sha256(new).hexdigest()==DIGEST[disc]
        main,_,_,code = modules(new)
        gfx = graphics(new)
        # The older comparison overlay supplies the pre-R5 pen. The
        # Controller message content is the restored R9 bank on both sides.
        args = (modules(old)[3],main,code,gfx)
        colors,page,drp = texture(new)
        if disc==1:
            first = args,drp
        else:
            assert first==(args,drp)
        print('Verified US disc',disc,'R2/R9 and R9 texture',flush=True)
    return (*args,Ink(colors,page,drp))


if __name__=='__main__':
    r2,r9,video,out = map(Path,sys.argv[1:])
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    out.mkdir(exist_ok=True)
    data = load_pair(r2,r9)
    profiles(*data,video,out)
    scenes(*data,video,out)
    shape(*data[1:],out)
    print('Stock references and R9 host projections only. No live game or hardware test.')
