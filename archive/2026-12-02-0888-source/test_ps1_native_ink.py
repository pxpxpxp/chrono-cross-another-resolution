"""R8 ink measurements. All output is numeric, except for local diagnostic labels."""
from collections import Counter,defaultdict
from pathlib import Path
from string import ascii_letters
import sys
import numpy as np

from cached_text import CHARS
from native_items import descriptor
from ps1_native_ink import pinned
from test_ps1_stride import LineTrace, expected
from test_ps1_layout import Frame
from test_ps1_margins import panel, box
from test_ps1_profile_rows import counters, pen, PROBES
from ps1_r7_compare import table
from ps1_tracking_pixels import pair_gap
from ps1_trials import read, VIDEO, sha256

LEVELS = (1,88,100,112,128,136)


def extent(cells,level):
    pts = []
    for x,y,mask in cells:
        v,u = np.where(mask>=level)
        if len(v):
            pts.append((int(u.min())+x,int(v.min())+y,int(u.max())+x+1,int(v.max())+y+1))
    return tuple(fn(g) for g,fn in zip(zip(*pts),(min,min,max,max)))


def gaps(cells,level):
    return [v for p,q in zip(cells,cells[1:]) if (v:=pair_gap(p,q,level)) is not None]


def convert(frame,cmds,ink):
    out = frame.draw(cmds)
    assert len(out)==2*len(cmds)
    cells = []
    for i,cmd in enumerate(cmds):
        pair = out[2*i:2*i+2]
        assert pair==expected(cmd)
        cells.append(ink.pair(pair))
    return cells


def banks(data,folder):
    (main,_,_,code),gfx,bank,ink = data
    ids = {descriptor(gfx[0x8d3c:],CHARS[ch])[2]:ch for ch in ascii_letters}
    counts = defaultdict(Counter)
    ledger = []
    for mode,name in ((3,'Equipment'),(4,'Items')):
        q = LineTrace(code,b'',mode,0,0,0)
        frame = Frame(main,b'',mode,0,0,0)
        border = [box(z) for z in frame.draw(panel(gfx,code,mode))]
        lines = []
        for slot in range((len(bank[mode][1])-1)//3):
            q.lines = []
            cmds,_ = q.trace(gfx,bank[mode],slot)
            if not cmds:
                continue
            active = convert(frame,cmds,ink)
            previous = None
            for line in sorted(set(q.lines)):
                indices = [i for i,j in enumerate(q.lines) if j==line]
                cells = [active[i] for i in indices]
                source = [ink.quad(cmds[i]) for i in indices]
                letters = [ids.get(cmds[i][2]&65535,'') for i in indices]
                counts[name].update(letters)
                rare = ''.join(ch for ch in letters if ch and ch in 'JXj')
                a,b,r,z = extent(cells,1)
                bright = extent(cells,112)
                # Only compare vertical walls intersecting this row of ink.
                sides = [(l,t,e,f) for l,t,e,f in border if f-t>20 and t<z and b<f]
                left = max((e for l,t,e,f in sides if e<=a),default=None)
                right = min((l for l,t,e,f in sides if l>=r),default=None)
                for x,y,mask in cells:
                    for l,t,e,f in border:
                        if x<e and y<f:
                            assert not mask[max(t-y,0):f-y,max(l-x,0):e-x].any()
                visible = gaps(cells,1)
                strong = gaps(cells,112)
                assert min(visible,default=1)>=1
                assert previous is None or b-previous>=2
                lines.append((name,slot,line+1,len(cells),*extent(source,1),a,b,r,z,
                              *bright,round(1.25*a),round(1.25*r),b+8,z+8,
                              a-left if left is not None else '',right-r if right is not None else '',
                              b-previous if previous is not None else '',len(visible),min(visible,default=''),
                              len(strong),min(strong,default=''),rare))
                previous=z
        print(name,len(lines),'lines,',sum(r[3] for r in lines),'cells,',sum(r[23] for r in lines),
              'comparable pairs, min gap',min(r[24] for r in lines if r[24]!=''),
              'tightest right margin',min(r[21] for r in lines if r[21]!=''),
              'minimum clear rows',min(r[22] for r in lines if r[22]!=''),flush=True)
        ledger.extend(lines)
    assert len(ledger)==586 and sum(r[3] for r in ledger)==11009
    table(folder/'lines.csv','menu slot line cells source_x source_y source_end source_bottom '
          'x y end bottom bright_x bright_y bright_end bright_bottom x640 end640 y240 bottom240 '
          'left right clear_rows pairs min_gap bright_pairs bright_gap rare',ledger)
    return counts


def alphabet(data,counts,folder):
    (main,_,_,code),gfx,_,ink = data
    frame = Frame(main,b'',4,0,0,0)
    ledger = []
    for ch in sorted(ascii_letters):
        cmds = pen(code,gfx,4,ch,32,64)
        cmd, = cmds
        assert cmd[2]&65535 == descriptor(gfx[0x8d3c:],CHARS[ch])[2]
        src = ink.quad(cmd)[2]
        dst = convert(frame,cmds,ink)[0][2]
        both = src[::2]>0
        both[:len(src)//2] |= src[1::2]>0
        assert np.array_equal(dst>0,both)
        assert np.all(dst[:len(src)//2][src[1::2]>0]==src[1::2][src[1::2]>0])
        for level in LEVELS:
            def stats(mask,n):
                a = mask>=level
                yy,xx = np.where(a)
                stripe = a[n]
                return (int(yy.min()),int(yy.max()),len(xx),counters(a),
                        int(np.count_nonzero(stripe & ~np.r_[False,stripe[:-1]])))
            s,t = stats(src,13),stats(dst,6)
            if ch in 'Mm' and level==112:
                assert s[-1]==t[-1]==3 and s[1]==14 and t[1]==6
            ledger.append((ch,counts['Equipment'][ch],counts['Items'][ch],level,*s,*t))
    print('Counter changes at 112',[(r[0],r[7],r[12]) for r in ledger if r[3]==112 and r[7]!=r[12]])
    table(folder/'alphabet.csv','letter equipment items threshold top last pixels holes stems13 '
          'active_top active_last active_pixels active_holes stems6',ledger)


def controller_art(data,folder):
    from test_ps1_controller import controller, pieces, packet, rows
    (main,_,_,code),gfx,_,ink = data
    frame = Frame(main,b'',5,0,0,0)
    ledger = []
    for page in (0,1):
        q = controller(code,gfx).go(page,controller=1)
        x,y,_,_ = next(item for item in q.gcalls if item[-1]==66)
        title = rows(q)[0]
        native = [ink.quad(c) for c in title]
        active = convert(frame,title,ink)
        for form in (False,True):
            for phase in (0,1):
                art = {}
                for off,rec in pieces(gfx,66):
                    if off not in (0x507c,0x50c4):
                        continue
                    cmd, = (c for c in frame.draw(packet(rec,x,y,form)) if len(c)==9)
                    art[off] = ink.art(cmd,phase)
                mark,close = art[0x50c4],art[0x507c]
                assert mark[0:2]==(227,150) and close[0:2]==(238,152)
                assert mark[2][2,11]==0 and close[2][0,0]>0
                left = extent([mark],1)
                right = extent([close],1)
                assert left[2]<right[0]
                ledger.append((page,int(form),phase,*left,*right,right[0]-left[2],
                               *extent(native,112),*extent(active,112)))
    print('Controller mark and parenthesis, minimum horizontal gap',min(r[11] for r in ledger))
    table(folder/'controller.csv','page quad phase mark_x mark_y mark_end mark_bottom close_x close_y '
          'close_end close_bottom gap title_source_x title_source_y title_source_end title_source_bottom '
          'title_x title_y title_end title_bottom',ledger)


def recovery(data,folder):
    from test_recovery import Equipment,packet
    from struct import unpack_from
    from functools import lru_cache
    (main,_,head,code),gfx,_,ink = data
    frame = Frame(main,b'',3,0,0,0)
    q = Equipment(code,head,3,0,0,0)
    @lru_cache(None)
    def sprite(x,y,n):
        if n in (47,52):
            off = 0x3090+unpack_from('<H',gfx,0x3090+10+2*n)[0]+4
            assert off=={47:0x3af4,52:0x40d8}[n]
            rec = unpack_from('<hhHHBBH',gfx,off)
        else:
            rec = descriptor(gfx[0x3090:],n)
        forms = []
        for form in (False,True):
            forms.append([v for v in frame.draw(packet(rec,x,y,form)) if len(v)==9])
        assert forms[0]==forms[1]
        first,second = forms[0]
        a,b,under = ink.art(first)
        u,v,over = ink.art(second)
        assert (a,b)==(u,v) and under.shape==over.shape
        return a,b,np.where(over>0,over,under)
    diffs = []
    for value in range(10,100):
        xy = [(192,121,21+value//10),(200,121,21+value%10)]
        original = [ink.art(packet(descriptor(gfx[0x3090:],n),x,y,True)[0]) for x,y,n in xy]
        active = [sprite(*args) for args in xy]
        for cut in (1,112):
            prior,new = (pair_gap(*pair,cut) for pair in (original,active))
            if new!=prior or new==0:
                diffs.append((value,cut,prior,new,new+1))
    assert not any(cut==112 and a>0 and b==0 for _,cut,a,b,_ in diffs)
    table(folder/'digits.csv','value cutoff original_gap active_gap widened_probe',diffs)
    print('New digit contacts',[(v,k) for v,k,a,b,_ in diffs if a>0 and b==0])
    ledger = []
    assert np.array_equal(sprite(42,42,47)[2],sprite(42,42,52)[2])
    for layout in (1,2,16,0):
        samples = []
        for value in range(100 if layout else 1000):
            calls = q.number(layout,value)
            digits = [sprite(*c) for c in calls if c[1]==121 and c[0]>=178]
            assert len(digits)==len(str(value))
            if layout:
                assert calls[0]==(42,42,47 if layout==2 else 52)
                caption = sprite(*calls[0])
            for cut in (1,112):
                a,b,d,e = extent(digits,cut)
                gap = a-extent([caption],cut)[2] if layout else ''
                assert not layout or gap>=5
                samples.append((value,cut,a,b,d,e,gap,min(gaps(digits,cut),default=99)))
        for cut in (1,112):
            for length in range(1,3 if layout else 4):
                part = [s for s in samples if s[1]==cut and len(str(s[0]))==length]
                ledger.append((layout,length,cut,len(part),min(s[2] for s in part),min(s[3] for s in part),
                               max(s[4] for s in part),max(s[5] for s in part),min(s[6] for s in part),
                               min(s[7] for s in part) if length>1 else '',sum(s[7]==0 for s in part),
                               sum(s[7]<0 for s in part)))
    print('Recovery / alternate numeric minima and contacts',ledger[:4],ledger[-2:])
    table(folder/'recovery.csv','layout digits cutoff cases x y end bottom caption_gap '
          'digit_gap touching_values overlapping_values',ledger)


def register(data,stock,video,folder):
    """Use the two pens at independently registered starts and test against original footage."""
    (main,_,_,code),gfx,_,ink = data
    frames = {}
    ledger,neighbors = [],[]
    rows = {}
    for i,(menu,time,mode,x,y,limit,text) in enumerate(PROBES):
        if time not in frames:
            xx = ((np.arange(512)+.5)*640/512).astype(int)
            yy = ((np.arange(432)+.5)*480/432).astype(int)
            frames[time] = read(time,video)[np.ix_(yy,xx)].mean(axis=2)
        image = frames[time]
        old = pen(stock,gfx,mode,text,x,y)
        src = [ink.quad(c) for c in old]
        now = convert(Frame(main,b'',mode,0,0,0),pen(code,gfx,mode,text,x,y),ink)
        rows[i] = src,now
        # Limit comparison to the registered text, excluding shared rows in the forge.
        top = 3 if i==10 else 0
        stop = 16 if i==9 else 20
        ref = np.zeros((20,limit-x))
        for u,v,pixels in src:
            ref[v-y:v-y+len(pixels),u-x:u-x+pixels.shape[1]] = pixels
        mask = ref[top:stop]>=112
        def score(dx,dy):
            sample = image[y+top+dy:y+stop+dy,x+dx:limit+dx]>=112
            return round(2*int(np.sum(sample&mask))/(int(sample.sum())+int(mask.sum())),4)
        candidates = [(score(dx,dy),dx,dy) for dx in range(-2,3) for dy in range(-2,3)]
        best,dx,dy = max(candidates)
        nominal = score(0,0)
        assert nominal==best and nominal>.80,(i,candidates)
        ledger.append((menu,i,time,nominal,dx,dy,*extent(src,112),*extent(now,112)))
    # All quantities below are the two visible zeroes, captured in the weapon,
    # armor and accessory views. Their drawing route remains unknown.
    for time in (123.,130.,137.):
        if time not in frames:
            frames[time]=read(time,video)[np.ix_(yy,xx)].mean(axis=2)
        image = frames[time]
        for i,y in ((9,324),(10,340)):
            v,u = np.where(image[y:y+16,138:200]>=112)
            ref = (138+int(u.min()),y+int(v.min()),139+int(u.max()),1+y+int(v.max()))
            assert ref==(168,y+4,175,y+14)
            neighbors.append((time,i,*ref,168-extent(rows[i][1],112)[2]))
    print('Original ink fit, minimum Dice',min(z[3] for z in ledger),
          'at registered starts. Quantity gaps',sorted(set(j[-1] for j in neighbors)))
    table(folder/'registered.csv','menu row time dice112 best_dx best_dy source_x source_y source_end '
          'source_bottom x y end bottom',ledger)
    table(folder/'quantities.csv','time row quantity_x quantity_y quantity_end quantity_bottom '
          'projected_label_gap_to_stock_value',neighbors)
    results = []
    for name,k,lift in [('reference',0,0),('R8',1,0),('probe',1,1)]:
        upper = [(x,y-lift,a) for x,y,a in rows[9][k]]
        lower = rows[10][k]
        for cutoff in LEVELS:
            # The q tail is to the right of the t. Both cells start at 64 in R8.
            qt = pair_gap(lower[4],upper[4],cutoff)
            pk = pair_gap(upper[7],lower[7],cutoff)
            top = extent(upper,cutoff)[1]
            results.append((name,cutoff,qt,pk,top,top-(320 if k==0 else 160)))
    assert ('R8',112,None,0,162,2) in results
    assert ('probe',1,1,0,161,1) in results
    print('Forge at 112, reference / R8 / lift', [r for r in results if r[1]==112])
    table(folder/'forge.csv','variant threshold t_to_q p_to_k upper_ink_top '
          'clearance_from_registered_top',results)


def contacts(data,folder):
    from test_ps1_card import win,elements,bounds
    from test_ps1_controller import rows
    (main,_,_,code),gfx,_,ink = data
    results = []
    def examine(name,num,a,b,corner=False):
        x,y,upper = a
        u,v,lower = b
        left,right = max(x,u),min(x+upper.shape[1],u+lower.shape[1])
        bottom = min(y+len(upper),v+len(lower))
        if left>=right or v>=bottom:
            return
        assert y<v
        common = upper[v-y:bottom-y,left-x:right-x]
        other = lower[:bottom-v,left-u:right-u]
        assert common.shape == other.shape
        hits = int(np.count_nonzero((common>0)&(other>0)))
        assert hits==0
        gap = '' if corner else pair_gap((y,x,upper.T),(v,u,lower.T),1)
        results.append((name,num,x,y,u,v,common.size,int(np.count_nonzero(common)),
                        '' if corner else int(np.count_nonzero(other)),hits,gap))
    for state,idx in ((0,0),(0,1),(1,0),(4,0)):
        q = elements(code,gfx,state,idx)
        cells = convert(Frame(main,b'',2,0,0,0),q.commands,ink)
        assert cells and len(q.messages)==1
        for i,c in enumerate(cells):
            for prev in cells[:i]:
                if prev[1]<c[1]:
                    examine('Elements',q.messages[0],prev,c)
    frame = Frame(main,b'',5,0,0,0)
    q = win(code,gfx,8)
    letter = rows(q)[1][1]
    assert letter[2]&65535==descriptor(gfx[0x8d3c:],CHARS['Q'])[2]
    cell, = convert(frame,[letter],ink)
    for phase in range(4):
        a,b,c,d = bounds(frame.draw(win(code,gfx,8,phase=phase).art)[3])
        # Treat the entire corner rectangle as opaque, including beyond active Y.
        examine('Customize',phase,cell,(a,b,np.ones((d-b,c-a))),True)
    assert len(results)==7 and sum(z[6] for z in results[3:])==24
    print('Elements and Customize intersections',len(results),'ink collisions',sum(z[9] for z in results))
    table(folder/'contacts.csv','menu record_or_phase upper_x upper_y lower_x lower_y '
          'shared_cells upper_ink lower_ink collisions vertical_gap',results)


def main(r2,r4,r8,video,folder):
    from test_ps1_vertical import HASHES
    from test_origins import modules
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    folder.mkdir(exist_ok=True)
    data = pinned(r4,r8)
    for d in (1,2):
        patch = (r2/f'Chrono_Cross_PS1_Layout_480i_R2_Disc{d}.bps').read_bytes()
        assert sha256(patch).hexdigest()==HASHES[d-1]
        if d==1:
            stock=modules(patch)[3]
        else:
            assert stock==modules(patch)[3]
    register(data,stock,video,folder)
    from ps1_native_reference import compare
    compare(data,video,folder)
    controller_art(data,folder)
    recovery(data,folder)
    contacts(data,folder)
    alphabet(data,banks(data,folder),folder)
    print('Host measurements from installed textures and command streams. No live R8 or hardware test.')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
