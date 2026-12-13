"""US Elements assigned slots. Host traces using synthetic inventory and archived anchors."""
from pathlib import Path
from struct import unpack_from
from hashlib import sha256
import sys
import subprocess
import json
from test_ps1_contrast import holes, components
from ps1_native_ink import texture
from test_ps1_allocate import TITLES

import numpy as np

from native_items import BASE, BUTTONS, graphics, descriptor
from ps1_tablet import modules, STEM
from test_ps1_allocate import (ListTrace, FORMAT, DATA, put, WHITE, PINK, single, both,
                               rows, packet, extent, gaps, mask, vertical, fit, table,
                               grid_at, VIDEO, load_pair, trial, verify_r10)
from test_ps1_controller import pieces

SLOT,COUNT,MAP = 0x800dd878,0x800dca94,0x801dffe0
SUJI = 0x800a0000
PARTY = 0x8006ebc8


class Grid(ListTrace):
    stops = (0x801e1c84,)

    def start(self,r,m):
        super().start(r,m)
        self.requests,self.slots = [],[]
        m.update({0x801f32f4:10,0x801f32f8:27,0x801f32cc:self.offset,
                  0x801f32bc:int(self.selected<0),0x801f32c4:0,0x801f32d0:0,0x801f330c:0,
                  0x801f4110:1,0x801f4134:max(self.selected,0),0x801f4124:self.reveal,
                  0x801f43d0:self.level,0x801f43c8:0,0x801f409c:SUJI,
                  PARTY+11748:0,PARTY:0x400})
        for i,(_,num,count) in enumerate(self.items):
            for a in (0x801f4390,PARTY+64):
                put(m,a+i*2,num.to_bytes(2,'little'))
            m[DATA+44*num] = 16 if self.counts[i] is not None else 0
            m[DATA+44*num+4] = (4<<(i%6))<<8 | self.natural<<16
        return 0x801e162c

    def instruction(self,pc):
        for stub in (SLOT,COUNT,MAP):
            if pc in (stub,stub+4):
                return 0x03e00008 if pc==stub else 0
        return super().instruction(pc)

    def observe(self,pc,r,m):
        if pc==FORMAT:
            pos = r[5]-BASE
            assert self.main[pos:pos+3]==b'%d\0'
            put(m,r[4],b'%d\0'%r[6])
            return
        if pc==SLOT:
            assert r[4:7]==[0,self.level,len(self.slots)]
            r[2] = r[6]
            self.slots.append(r[6])
        elif pc==COUNT:
            assert r[4:6]==[0,self.slots[-1]]
            r[2] = self.counts[r[5]]
        elif pc==0x8004257c:
            self.requests.append((len(self.slots)-1,*r[4:8],m[r[29]+24]))
        elif pc==0x801e1928:
            self.widths.append(r[2])
        super().observe(pc,r,m)

    def trace(self,gfx,items,level=0,natural=1,offset=0,selected=-1,reveal=11,actor='Pip'):
        assert len(items)==11 and 0<=level<8 and 1<=natural<=8
        self.counts = [v for _,_,v in items]
        self.level,self.natural,self.offset,self.reveal = level,natural,offset,reveal
        return self.capture(gfx,0,[(name,num,count or 0) for name,num,count in items],
                            selected=selected,actor=actor)



def run_grid(code,gfx,items=None,**kw):
    if items is None:
        items = [('',0,None)]*6+[('@Tablet',1,5)]+[('',0,None)]*4
    return Grid(code,b'',2,0,0,0).trace(gfx,items,**kw)



def archive_240(video):
    """Older 0.999e pane, separate from both stock and R10."""
    p = subprocess.check_output(['ffmpeg','-v','error','-threads','2','-ss','47','-i',str(video),
                                 '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
    pic = np.frombuffer(p,np.uint8).reshape(600,1320,3)
    return pic[83:563,668:1308][np.ix_(((np.arange(216)+.5)*480/216).astype(int),
                                       ((np.arange(512)+.5)*640/512).astype(int))]


def symbol(gfx,req):
    i,x,y,k,v,g = req
    assert k==SUJI and g in (WHITE,PINK)
    d = descriptor(gfx[0x2aa8:],v)
    c, = packet(d,x,y,True)
    return (0x2c000000|g,*c[1:])


def read_symbol(ink,c,phase=1):
    # Only indices 0,1,15 in this bank. Derive selected/unselected RGB
    # from the same archived palette and keep dark outline pixels.
    x,y,a = ink.art((0x2c808080,*c[1:]),phase,suji_origin=(832,0))
    assert set(np.unique(a))<=set((0,8,584/3))
    gain = np.array([c[0]>>k&255 for k in (0,8,16)])
    for base,rgb in [(8,[1,1,1]),(584/3,[25,24,24])]:
        a[a==base] = np.minimum(31,gain*rgb//128).mean()*8
    return x,y,a


def full_height(req,cmd):
    """Local FT4 output experiment, after conversion. No shared asset changes."""
    i,x,y,k,v,g = req
    assert k==SUJI and 1<=v<=20 and 0<=i<11 and y==157+i*24
    assert 100<=x<192
    assert cmd[2]>>16==0x3636 and cmd[4]>>16==13
    top = y//2+(-2 if v<10 else 1 if v==10 else -1)
    h = [0,11,10]+[12]*7+[7]+[10]*10
    h = h[v]
    assert cmd[6]-(cmd[2]&65535)==h*256
    q = list(cmd)
    for j in (1,3,5,7):
        q[j] = (cmd[j]&65535) | ((top+(h if j>3 else 0))<<16)
    return tuple(q)


def symbols(main,gfx,ink,q):
    data = {}
    for req in q.requests:
        i,x,y,k,v,g = req
        if k!=SUJI:
            continue
        c = symbol(gfx,req)
        active, = both(main,[c])
        test = full_height(req,active)
        before = read_symbol(ink,c)
        after = read_symbol(ink,test)
        assert c[::2]==active[::2]==test[::2]
        assert before[0]==after[0] and np.array_equal(before[2],after[2])
        assert np.array_equal(after[2],read_symbol(ink,test,0)[2])
        data.setdefault(i,[]).append((v,before,read_symbol(ink,active),after))
    return data


def panel(main,gfx,ink,q):
    fields = {}
    for i,x,y,k,v,g in q.requests[:2]:
        assert k==BUTTONS and g==0x808080
        for j,(_,d) in enumerate(list(pieces(gfx,v))[:2 if v==56 else 1]):
            cmd, = packet(d,x,y,True)
            active = both(main,[cmd])
            cells = [ink.art(c) for c in active]
            u,w,grid = cells[0]
            if len(cells)>1:
                assert len(cells)==2 and cells[1][:2]==(u,w)
                top = cells[1][2]
                grid = np.where(top>0,top,grid)
            elif v==56:
                assert len(cells)==1
            fields[('element','level')[j] if v==56 else 'number'] = ink.art(cmd),(u,w,grid)
    return fields


def reference_grid(stock,main,code,gfx,ink,video,out):
    orig = grid_at(video,47.0)
    historical = archive_240(video)
    a,b = [run_grid(c,gfx) for c in (stock,code)]
    assert a.requests==b.requests and a.boxes==b.boxes and len(a.boxes)==10
    assert a.rows[0][1:3]==(80,301) and b.rows[0][1:3]==(79,301)
    fields = {k:([u],[v],[v]) for k,(u,v) in panel(main,gfx,ink,b).items()}
    cells = single(main,ink,b.commands)
    fields['tablet'] = ([ink.quad((0x2c808080,*c[1:])) for c in a.commands],cells,cells)
    for key,(n,src,active,trial_cell) in zip(('times','five'),symbols(main,gfx,ink,b)[6],strict=True):
        fields[key] = ([src],[active],[trial_cell])
    records = []
    for k,(src,active,candidate) in fields.items():
        scale = 140 if k=='tablet' else 170 if k in ('times','five') else 112
        match = fit(src,orig.mean(2)*112/scale)
        assert match[2:]==(0,0) and match[0]>.75,(k,match)
        old = ('',)*4
        if k in ('times','five'):
            old = fit(active,historical.mean(2)*112/180)
            assert old[2:]==(0,0) and old[0]>.90,(k,old)
        l,t,r,bottom = extent(active,1)
        records.append((k,*match,*extent(src,112),*extent(active,112),l,t,r,bottom,
                        l*1.25,t+8,r*1.25,bottom+8,*old,*extent(candidate,112)))
    table(out/'ps1-r10-grid.csv','part dice best dx dy stockX stockY stockEnd stockBottom '
          'brightX brightY brightEnd brightBottom x y end bottom x640 y240 end640 bottom240 '
          'old240Dice old240Best old240dx old240dy trialX trialY trialEnd trialBottom',records)
    print('47 s stock fits',[(v[0],v[1]) for v in records],'0.999e archived fits',
          [(v[0],v[21]) for v in records[-2:]])
    return fields,orig,historical


def instrument(main):
    """Inject a virtual branch into a private host copy, with no claim of free RAM."""
    from ps1_asm import assemble
    from build_ps1_layout import BASE as START, DETAIL, ENTRY
    root = Path(__file__).parent
    prefix = (root/'ps1_clearance.s').read_text()
    src = (root/'ps1_layout.s').read_text()
    pc = 0x801a0000  # fictitious host address only
    probe = (root/'ps1_grid_probe.s').read_text()
    prev = assemble([(DETAIL,prefix),(ENTRY,src)])
    assert all(main[addr-START:addr-START+len(data)]==data
               for addr,data in zip((DETAIL,ENTRY),prev))
    # Do not write past the displaced loop. Use the existing mismatch branch
    # instead and discriminate by page again at the probe.
    changed = src.replace('text_check:\n    bne $at,$zero,emit',
                          'text_check:\n    bne $at,$zero,grid_probe')
    probe = probe.replace('grid_probe:', '''grid_probe:
    xori $at,$t0,13
    bne $at,$zero,emit
    nop''')
    a,b,extra = assemble([(DETAIL,prefix),(ENTRY,changed),(pc,probe)])
    assert a==prev[0] and len(b)==len(prev[1]) and changed!=src
    image = bytearray(main)
    image[ENTRY-START:ENTRY-START+len(b)] = b
    assert len(image)<pc-START
    print('Virtual probe',len(extra),'bytes. No installation address.')
    return bytes(image).ljust(pc-START,b'\0')+extra


def sweep(main,code,gfx,ink,out,renderer=instrument):
    new = renderer(main)
    counts,totals,coverage = set(),[],{}
    for j in range(22):
        delta = j%15-7
        level,natural = max(0,delta),1+max(0,-delta)
        sel = j%11
        items = [(s,i+1,(11*j+i)%100) for i,s in enumerate(TITLES)]
        q = run_grid(code,gfx,items,level=level,natural=natural,selected=sel)
        assert len(q.rows)==len(q.slots)==11 and q.slots==list(range(11))
        title = panel(main,gfx,ink,q)
        test_title = panel(new,gfx,ink,q)
        for k,(_,v) in title.items():
            assert test_title[k][1][:2]==v[:2] and np.array_equal(test_title[k][1][2],v[2])
        assert len(gaps([v[1] for v in title.values()],1))==2
        assert min(gaps([v[1] for v in title.values()],1))>=3
        symbols_by_slot = symbols(main,gfx,ink,q)
        assert both(new,q.commands)==both(main,q.commands)
        request = [v for v in q.requests if v[3]==SUJI]
        cmds = [symbol(gfx,v) for v in request]
        assert both(new,cmds)==[full_height(r,c) for r,c in zip(request,both(main,cmds),strict=True)]
        prev = None
        for i,(row,cmds) in enumerate(zip(q.rows,rows(q),strict=True)):
            count = items[i][2]
            counts.add(count)
            assert row[2:4]==(157+24*i,PINK if i==sel else WHITE)
            cells = single(main,ink,cmds)
            sy = symbols_by_slot[i]
            ids = ([1 if delta>0 else 2,abs(delta)+2] if delta else [])+[10]
            assert [s[0] for s in sy]==ids+[11+int(d) for d in str(count)]
            for v,orig,active,candidate in sy:
                def metrics(a):
                    return int((a[2]>=112).sum()),components(a[2],112),holes(a[2],112)
                assert metrics(orig)==metrics(candidate)
                stats = (*metrics(orig),*metrics(active),*metrics(candidate))
                assert coverage.setdefault(v,stats)==stats
            suffix = [v[3] for v in sy]
            combined = cells+suffix
            l,t,r,b = extent(combined,1)
            assert 22<=l and r<=198 and 76+12*i<=t and b<=88+12*i
            assert min(gaps(combined,112))>=1 and min(gaps(combined,1))>=0
            assert not mask(cells,1)&mask(suffix,1)
            if prev:
                assert vertical(prev,combined,112)>=1 and vertical(prev,combined,1)>=0
            totals.append((j,sel,i,delta,count,l,t,r,b,min(gaps(suffix,1)),
                           min(gaps(suffix,112)),vertical(prev,combined,112) if prev else ''))
            prev = combined
    assert counts==set(range(100)) and set(coverage)==set(range(1,21))
    assert coverage[2][3]==0 and coverage[2][0]==7
    print('Rows',len(totals),'counts 0-99, adjustments -7..7, minimum bright gaps',
          min(r[-2] for r in totals),min(r[-1] for r in totals if r[-1]!=''))
    print('Changed quantity components',[i-11 for i in range(11,21) if coverage[i][1]!=coverage[i][4]],
          'changed holes',[i-11 for i in range(11,21) if coverage[i][2]!=coverage[i][5]])
    table(out/'ps1-r10-grid-rows.csv','case selection slot delta count left top end bottom '
          'suffixGap brightSuffixGap brightRowGap',totals)
    table(out/'ps1-r10-grid-shapes.csv','id stockPixels stockParts stockHoles activePixels '
          'activeParts activeHoles probePixels probeParts probeHoles',
          [(v,*coverage[v]) for v in sorted(coverage)])
    # Confirm the first 11 reveals and zero-delta override on ID 238.
    for reveal in range(11):
        q = run_grid(code,gfx,items,reveal=reveal)
        assert len(q.rows)==reveal+1
    q = run_grid(code,gfx,[('A',238,None)]+[('',0,None)]*10,level=6)
    assert len(q.rows)==1 and not any(v[3]==SUJI for v in q.requests)
    # Guard against a broader match, including the existing detail header signs.
    controls = []
    for x,y,n in [(313,338,1),(313,344,2),(313,342,1),(313,348,2),(190,301,16)]:
        c = symbol(gfx,(6,x,y,SUJI,n,WHITE))
        controls.append((0x2c808080,*c[1:]))
        if x>200:
            controls.append(c)
    for index,change in [(2,1<<16),(4,1<<16),(7,1<<16),(3,4),(0,1)]:
        variant = list(c)
        variant[index] ^= change
        controls.append(tuple(variant))
    assert both(main,controls)==both(new,controls)
    print('11 reveal states, ID 238, and',len(controls),'unaffected control packets passed')


def diagnostic(fields,orig,historical,main,code,gfx,ink,out):
    # Numeric arrays for local inspection only. No compositing into the video.
    def crop(cells,x,y,w,h):
        base = np.full((h,w),94)
        for u,v,a in cells:
            zone = base[v-y:v-y+len(a),u-x:u-x+a.shape[1]]
            assert zone.shape==a.shape
            zone[a>0] = a[a>0]
        return base.tolist()
    pairs = []
    for index in (1,2):
        cells = sum([fields[k][index] for k in ('tablet','times','five')],[])
        pairs.append(crop(cells,74,147,128,14))
    examples = []
    for delta in (-2,4):
        q = run_grid(code,gfx,level=max(delta,0),natural=1-min(delta,0))
        sy = symbols(main,gfx,ink,q)[6][:2]
        examples.append([crop([v[k] for v in sy],128,147,24,14) for k in (2,3)])
    data = dict(archive=[orig[294:322,74:202].mean(2).astype(int).tolist(),
                         historical[147:161,74:202].mean(2).astype(int).tolist()],
                model=pairs,adjust=examples)
    (out/'private-grid.json').write_text(json.dumps(data))


def verify(r2,r9,r10):
    stock,main,prior,gfx,ink = load_pair(r2,r9)
    code = trial(prior)
    for d in (1,2):
        patch = (r10/STEM.format(10,d)).read_bytes()
        assert sha256(patch).hexdigest()==verify_r10.DISCS[d][1]
        m = modules(patch)
        assert m[0]==main and m[3]==code and graphics(patch)==gfx
        assert texture(patch)[2]==ink.archive
        print('US R10 pinned Disc',d,'main, graphics, texture and overlay checked',flush=True)
    records = [a+4 for a in unpack_from('<42I',ink.archive,12)]
    assert all(unpack_from('<II',ink.archive,a+8) in ((16,8),(16,9)) for a in records)
    for off in records:
        x,y,w,h = unpack_from('<4H',ink.archive,off+20)
        assert not (x<=512<x+w and y<=177<y+h)
    pos, = [i for i in records if ink.archive[i:i+4]==b'suji']
    assert unpack_from('<16H',ink.archive,pos+28)==(0,0x421)+(0x300,)*13+(0x6319,)
    print('42 TIM palettes checked, no embedded CLUT at (512,177)')
    return stock,main,code,gfx,ink


if __name__=='__main__':
    r2,r9,r10,video,out = map(Path,sys.argv[1:])
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    out.mkdir(exist_ok=True)
    args = verify(r2,r9,r10)
    ref = reference_grid(*args,video,out)
    sweep(*args[1:],out)
    diagnostic(*ref,*args[1:],out)
    print('PASS host only. No new game capture or physical disc test.')
