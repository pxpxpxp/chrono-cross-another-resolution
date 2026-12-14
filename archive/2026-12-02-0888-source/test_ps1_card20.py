"""Check US card ink and layout, preload clocks, in-game views and returns."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np
import test_ps1_font_trace as gpu
from test_ps1_preflight18 import SCENES, write
from test_ps1_pairs19 import lookup


def sample(root, name, steady=True):
    gpu.root = root
    commands = gpu.frames(name,steady)
    assert not any(gpu.white(frame) for frame in commands)
    return gpu.pixels(name), commands


def bright(a):
    return ((a>>5)&63)>=40


def target(q):
    x,y,r,b,u,v,l,k = gpu.half(q)
    if l-u == 15*256 and b-y == 7:
        u += 256
        v += 256
    return (x,y,r,b,u,v,l,k)


def check_card(stock,old,root,ids,out):
    ledger = []
    for disc,mb,prefix in ((1,2,'H1'),(1,8,'H8'),(2,2,'H2'),(2,8,'H9')):
        a,_ = sample(old,'H1-choice',False)
        b,_ = sample(root,prefix+'-choice',False)
        assert np.array_equal(a,b)
        for scene in ('selector','empty1','second','empty2'):
            tag = prefix+'-'+scene
            original,ref = sample(stock,f'A{disc}-'+scene)
            base,prior = sample(old,'H1-'+scene)
            now,cmds = sample(root,tag)
            assert now.shape==(240,640) and original.shape==(480,640)
            original_quads = gpu.quads(ref[0],0x2c3c)
            expected = sorted(map(target,original_quads))
            assert len(expected)==(35 if scene.startswith('empty') else 59)
            assert all(gpu.quads(c,0x2c3c)==expected for c in cmds)
            assert all(gpu.quads(c,0x2c3c)==sorted(map(gpu.half,original_quads)) for c in prior)
            assert gpu.page(tag,15)==gpu.page(prefix+'-selector',15)
            edit = np.zeros_like(base,bool)
            metrics = Counter()
            touched = 0
            for q in original_quads:
                x,y,end,b,u,v,l,k = q
                top,left = 10+y//2,x
                bottom,right = 10+b//2,end
                assert bottom<=240 and end<=640
                area = np.s_[top:bottom,left:right]
                assert not edit[area].any()
                if target(q)==gpu.half(q):
                    assert np.array_equal(base[area],now[area])
                    continue
                edit[area] = True
                touched += 1
                glyph = ids.get(u,'!')
                assert glyph!='!' or u==0x410d
                source = bright(original[20+y:20+b,x:end])
                previous,new = bright(base[area]),bright(now[area])
                assert np.array_equal(previous,source[0:14:2])
                assert np.array_equal(new,source[1:14:2])
                if glyph in 'EL2':
                    assert new[-1].sum()=={'E':7,'L':6,'2':6}[glyph]
                    assert previous[-1].sum()=={'E':2,'L':1,'2':2}[glyph]
                    metrics[glyph]+=1
                if glyph=='!':
                    assert not new[-2].any() and new[-1].any()
            # Cursor phase may differ between boots. Do not mask any text.
            diff = now!=base
            outside = diff & ~edit
            assert not outside[:, :196].any() and not outside[:,235:].any()
            assert not outside[:184].any() and not outside[204:].any()
            if not scene.startswith('empty'):
                row = bright(now[176:184])
                assert np.where(row[:,146:429])[1].max()+146==426
                assert np.where(row[:,429:443])[1].min()+429==430
            ledger.append((disc,mb,scene,len(expected),touched,int((diff&edit).sum()),
                           int(outside.sum()),metrics['E'],metrics['L'],metrics['2']))
    write(out/'ps1-r20-prompts.csv',
          'disc MiB view quads resampled changed_in_cells cursor_delta E L digit2',ledger)
    print('16 prompt captures, 15 frames each,',15*sum(r[3] for r in ledger),'glyph placements')
    print('15 to 7 rows, matched odd stock rows at green >=40. E 2 to 7, L 1 to 6, digit 2 2 to 6.')


def clocks(folder,previous,out):
    with Path(__file__).with_name('ps1-r19-preload.csv').open() as f:
        controls = [row for row in csv.DictReader(f) if row['build']=='R19']
    assert len(controls)==11
    result = []
    for control in controls:
        _,d,m,delay,tap,reject,*_ = control.values()
        key = f"{d}{'fail' if reject=='True' else ''}-{m}-{delay}-{tap}"
        run = folder/('Z'+key+'.times')
        ram,clock,end = run.read_text().splitlines()
        assert ram=='RAM '+str(int(m)*1048576)
        start,down,x,move,title,slots,full,p1,p2 = map(int,clock.split()[1:18:2])
        assert slots==p1==full>0 and down==start+int(delay) and p2==move+2
        movie,prefix,damaged,exact = map(int,end.split()[1::2])
        assert bool(damaged)==(reject=='True') and bool(prefix)==(m=='8')
        reads = run.with_suffix('.reads')
        assert reads.read_bytes()==(previous/('L'+key+'.reads')).read_bytes(), key
        assert run.read_bytes()==(previous/('L'+key+'.times')).read_bytes(), key
        assert [movie,title,x,slots,p2,exact]==[int(control[k]) for k in (
            'movie_threshold','title_after_start','confirm','selector_after_x',
            'cursor2_after_x','cache_exact_frame')]
        result.append((d,m,delay,tap,reject,movie,title,x,slots,p2,exact))
    write(out/'ps1-r20-timing.csv',
          'disc MiB delay tap fault movie start_to_choices confirm slots second_cursor cache',result)
    print('11 cold boots, including two prefix faults. R19 read traces and timing logs reproduced.')


def parity(base):
    # Same inputs as the R19 ink audits, now from independent R20 boots.
    for mb in (2,8):
        screens = 0
        for group,count in (('controls',16),('compare',29),('items',57),('tight',1)):
            frames = sorted((base/group/'trace').glob(f'R{mb}-*.raw'))
            assert len(frames)==count
            for raw in frames:
                assert raw.read_bytes()==(base.parent/raw.relative_to(base)).read_bytes(),raw
            screens += count
        for file in ('names.txt','names.rgb','names.gpu'):
            path = Path('pairs')/f'R{mb}'/file
            assert (base/path).read_bytes()==(base.parent/path).read_bytes()
        print(mb,'MiB,',screens,'R19/R20 menu stills identical and all name strips and draws identical')


def game(base,old):
    for mb in (2,8):
        for scene in SCENES:
            now,_ = sample(base/'trace',f'G{mb}-'+scene)
            if mb==2:
                assert np.array_equal(now,sample(old,'H1-'+scene)[0])
        rows = [line.split() for line in (base/f'H{mb}.counts').read_text().splitlines()]
        assert [r[0] for r in rows]==['boot','name','intro']+['party','status','return']*6+['reopen']
        assert all(int(n)>0 and int(w)==0 for _,n,w in rows)
        for i in range(6):
            field = (base/'still'/f'H{mb}field{i}.ppm').read_bytes()
            assert field.startswith(b'P6\n320 240') and any(field[-320*240*3:])
        print(mb,'MiB, 11 game screens, six returns and reopen,',sum(int(n) for _,n,w in rows),
              'draws without white runs')
    print('All 11 Disc 1 2 MiB in-game frames identical to R19.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    base,stock,old,logs,patches,out = map(Path,sys.argv[1:])
    check_card(stock,old,base/'trace',lookup(patches),out)
    clocks(base/'bench',logs,out)
    game(base,old)
    parity(base)
