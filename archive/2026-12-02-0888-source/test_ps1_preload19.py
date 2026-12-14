"""Check the R18/R19 timing matrix and optional private GPU replays."""
import csv
from pathlib import Path
import sys
from ps1_preload19 import assemble
from hashlib import sha256

def clocks(folder,out):
    rows=[]
    for path in sorted(folder.glob('*.times')):
        name,size,delay,tap=path.stem.split('-')
        d,mb,delay,tap=map(int,(name[1],size,delay,tap))
        base=name.startswith('P')
        reject=name.endswith('fail')
        assert name[0] in 'PL' and d in (1,2) and mb in (2,8)
        ram,clock,extra=path.read_text().splitlines()
        assert ram=='RAM '+str(mb*1048576)
        start,down,x,move,title,slots,full,p1,p2=map(int,clock.split()[1:18:2])
        movie,prefix,damaged,exact=map(int,extra.split()[1::2])
        assert start==1334 and down==start+delay and x==down+61 and move==tap
        assert title==(290 if d==1 else 293) and slots==p1==full>0 and p2==tap+2
        assert damaged==reject and prefix==(not base and mb==8)
        assert 810<movie<1100
        reads=[tuple(map(int,l.split()[1:])) for l in path.with_suffix('.reads').read_text().splitlines()
               if l.startswith('READ ')]
        assert reads and all(err==0 for _,_,err in reads)
        early=[(t,l) for t,l,_ in reads if t<1000 and 5113<=l<6036]
        late=[(t,l) for t,l,_ in reads if t>=1000 and 5113<=l<6036]
        assert [l for t,l in early]==(list(range(5113,5849)) if prefix else [])
        lo=5849 if prefix and not damaged else 5113
        assert [l for t,l in late]==(list(range(lo,6036)) if mb==8 else [])
        if mb==8:
            assert exact==late[-1][0] and (not prefix or early[-1][0]<movie)
        else:
            assert exact==-1
        card=next(t for t,l,_ in reads if l==10681 and t>=x)
        assert exact<card<x+slots
        rows.append(['R18' if base else 'R19',d,mb,delay,tap,reject,movie,title,x,
                     slots,p2,len(early),len(late),exact,card])
    assert len(rows)==16 and sum(r[5] for r in rows)==2
    tests={(v,d,m,k,b):s for v,d,m,k,_,b,_,_,_,s,*rest in rows}
    assert len(tests)==len(rows)
    for d in (1,2):
        wait=226 if d==1 else 229
        assert tests['R18',d,8,450,False]==tests['R19',d,8,450,True]==wait
        assert tests['R19',d,8,450,False]==69
        assert tests['R19',d,8,290 if d==1 else 293,False]==92
        assert tests['R18',d,2,450,False]==tests['R19',d,2,450,False]==69-d
        assert (folder/f'L{d}-2-450-68.reads').read_bytes()==(folder/f'P{d}-2-450-68.reads').read_bytes()
    assert tests['R18',1,8,290,False]==386
    for m,times in ((2,[95,93]),(8,[11,12])):
        old=(folder/f'R18-{m}.open').read_text()
        assert old==(folder/f'R19-{m}.open').read_text()
        ram,one,two=old.splitlines()
        assert ram=='RAM '+str(m*1048576)
        assert [int(line.split()[-1]) for line in (one,two)]==times
        print(m,'MiB R18 and R19 field opens',*times)
    with out.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('build','disc','MiB','down_after_start','down_after_x','invalidated','movie_threshold',
                    'title_after_start','confirm','selector_after_x','cursor2_after_x','early_sectors',
                    'late_sectors','cache_exact_frame','card_read_frame'))
        w.writerows(sorted(rows))
    print(len(rows),'cold boots, including two invalidated prefix tests. Both 2 MiB read logs unchanged.')


def graphics(stock,transitions,previous,current):
    from test_ps1_live_native import prompts,replay
    import test_ps1_font_trace as font
    import numpy as np
    trace=current/'trace'
    prompts(stock,trace)
    for mb in (2,8):
        replay(transitions,trace,mb)
    font.root=trace
    for view in 'party status kid gear elements allocate items customize controller load gamecard'.split():
        key='H1-'+view
        assert all(not font.white(frame) for frame in font.frames(key))
        # R18 is the visual control. Earlier F1 lacks the R17 Elements edit.
        assert (trace/(key+'.raw')).read_bytes()==(previous/'trace'/(key+'.raw')).read_bytes()
    print('11 Disc 1 views at 2 MiB. R18 and R19 raw stills identical.')
    for key in ('H8','H9'):
        for screen in ('choice','selector','second','empty1','empty2'):
            filename=key+'-'+screen+'.raw'
            a,b=[np.fromfile(p/'trace'/filename,'<u2') for p in (previous,current)]
            if screen in ('selector','second'):
                diff=(a!=b).reshape(240,640)
                top=186 if screen=='selector' else 195
                diff[top:top+5,202:225]=False
                assert not diff.any()
            else:
                assert np.array_equal(a,b)
    print('Expanded card stills match R18 outside the animated cursor.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Keep assertions enabled')
    assert [sha256(code).hexdigest() for code in assemble().values()]==[
        '9c9fb4157cc600a80d23c055e3211eae6ecb9efb04104c6e58010aee1c20a3d7',
        'd605b5296b32ffa8ea8d11d7631a2a100d119aa2111160aeefc9950dd467e7a6',
        'abf576753484d4c6864fef28d539352cc2405cf5a91782d0091dce1051217844']
    bench,out,*paths=map(Path,sys.argv[1:])
    clocks(bench,out)
    if paths:
        graphics(*paths)
