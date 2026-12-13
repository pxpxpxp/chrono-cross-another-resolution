"""Verify cold title, Continue, cursor and sector traces. No game data exported."""
import csv
from pathlib import Path
from struct import unpack_from
import sys

BUILDS={'A1':'US stock','F1':'R15','H1':'R16','J1':'R17','L1':'R18'}


def test(folder,disc,out):
    with disc.open('rb') as f:
        f.seek((24+6108//512)*2352+24+(6108%512)*4)
        assert [v&0x7fffff for v in unpack_from('<II',f.read(8))]==[5113,6036]
        f.seek(5113*2352+24)
        assert f.read(4)==b'1KCC'
    rows=[]
    for path in sorted(folder.glob('*.times')):
        key,size,delay,move=path.stem.split('-')
        mb,delay,move=map(int,(size,delay,move))
        ram,report=path.read_text().splitlines()
        assert ram=='RAM '+str(mb*1048576)
        t=report.split()
        start,down,x,tap,title,slots,full,p1,p2=map(int,t[1:18:2])
        assert start==1334 and down-start==delay and tap==move and x==down+61
        assert title==(278 if key=='A1' else 290)
        assert slots==full==p1>0
        assert (p2==-1 if tap<slots else p2 in (tap+1,tap+2))
        reads=[tuple(map(int,line.split()[1:])) for line in
               path.with_suffix('.reads').read_text().splitlines() if line.startswith('READ ')]
        assert reads and all(err==0 for _,_,err in reads)
        cached=mb==8 and key!='A1'
        preload=[(frame,lba) for frame,lba,_ in reads if frame>start and 5113<=lba<6036]
        if cached:
            assert [l for t,l in preload]==list(range(5113,6036))
            assert (preload[0][0],preload[-1][0])==(1632,2000)
            if delay<=550:
                assert slots+x==2071
        elif key!='A1':
            assert not preload
        if delay==450:
            assert slots==(66 if key=='A1' else 226 if cached else 68)
        first=next(frame for frame,lba,_ in reads if frame>=x and lba==(5749 if key=='A1' else 10681))
        last=next(frame for frame,lba,_ in reads if frame>=x and lba==(5668 if key=='A1' else 10600))
        assert x<=first<last<x+slots and (not cached or first>2000)
        rows.append((BUILDS[key],mb,delay,tap,title,x,slots,p2,first,last,len(preload) if cached else 0))
    assert len(rows)==22
    assert len({(r[0],r[1]) for r in rows if r[2]==450})==10
    with out.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('build MiB down_after_start down_after_x title_delay x_frame slots_delay second_cursor_delay first_card_read last_card_read cache_sectors'.split())
        w.writerows(rows)
    print('22 US Disc 1 cold boots. R15 through R18 matched at the common input schedule.')
    print('Stock 278/66. Patched 290/68 at 2 MiB, 290/226 at 8 MiB. Times in emulator steps.')
    print('R18 8 MiB reads 5113..6035 in steps 1632..2000. Early inputs converge on 2071.')
    print('Selecting after cache completion took 68 steps. A tap starting at display moved the cursor.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    test(*map(Path,sys.argv[1:]))
