"""R13 checks against privately captured native emulator frames. No image output."""
import csv
from pathlib import Path
import sys
import numpy as np
from ps1_live_grid import boxes, count as grid_count


def read(folder, prefix, clip):
    path=folder / f'{prefix}{clip}end.ppm'
    with path.open('rb') as f:
        assert f.readline()==b'P6\n'
        w,h=map(int,f.readline().split())
        assert h==(480 if prefix=='A' else 240) and f.readline()==b'255\n'
        return np.frombuffer(f.read(),np.uint8).reshape(h,w,3)


def bars(im,x,y,s):
    area=im[s*y:s*(y+9),x:x+33].astype(np.int32)
    r,g,b=area.transpose(2,0,1)
    hits=(g-r>38)&(g>96)&(b>60)&(b-r>23)
    return hits.reshape(9,s,33).any(1)


def verify(folder):
    frames=lambda s,n:read(folder,s,f'{n:02}')
    with Path(__file__).with_name('ps1-r12-views.csv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==75
    count=active=unchanged=0
    for row in rows:
        i,n=int(row['view']),int(row['capture'])
        a,b,c=[frames(k,n) for k in 'ABC']
        assert a.shape[1]==b.shape[1]==c.shape[1]==int(row['width'])
        unchanged+=int(np.array_equal(b,c))
        probes=boxes(i)
        if n==24:
            probes=boxes(1)
        for x,y in probes:
            stock,prior,after=bars(a,x,y,2),bars(b,x,y,1),bars(c,x,y,1)
            assert stock.sum() in (9,39) and np.array_equal(stock,after),(i,x,y)
            if n==25:
                assert np.array_equal(prior,after)
            else:
                assert not prior.any()
                active+=1
            count+=1
    print('75 matched final frames,',unchanged,'pixel-identical to R12')
    print(count,'card masks match stock after combining row pairs,',active,'restored')
    tests=0
    for n,ref in [(7,16),(9,19),(11,20),(13,21),(15,22)]:
        for y,other in [(106,114),(130,138)]:
            status=frames('C',n)[y:y+10,82:199]
            gear=frames('C',ref)[other:other+10,82:199]
            old=frames('B',ref)[other:other+10,82:199]
            assert np.array_equal(gear,old)
            for th in [82,115,150,175]:
                ink=status.min(2)>th
                assert ink.any() and np.array_equal(ink,gear.min(2)>th),(n,y,th)
                tests+=1
    print(tests,'Status and Equipment ink comparisons match across five characters')
    for line in (108,132):
        y=slice(93,101)
        for th in (115,145):
            a=frames('A',9)[2*line:2*line+20,y].min(2)>th
            b=frames('B',9)[line:line+10,y].min(2)>th
            c=frames('C',9)[line-2:line+8,y].min(2)>th
            # The R12 rule at +8 has minimum channel 145. At cutoff
            # 115 the only four extra R12 pixels must belong to it.
            assert c[8].any()
            diff=np.argwhere(b!=c).tolist()
            assert diff==([[8,x] for x in (0,5,6,7)] if th==115 else [])
            assert np.all(c<=b)
            assert a[16].any() and (frames('C',9)[line+8,82:199,1]>82).sum()>90
    print('Mythril y retained its bright strokes and moved two rows up with the line')


def mythril(folder):
    """Bounding boxes of bright ink only. The rule is measured separately."""
    for clip,top in [(9,105),(9,129),(19,113),(19,137)]:
        for version in 'ABC':
            scale = 2 if version=='A' else 1
            y = top*scale
            roi = read(folder,version,f'{clip:02}')[y:y+13*scale].min(2)
            def extent(left,right):
                rows,cols=np.where(roi[:,left:right+1]>145)
                return (cols.min()+left,cols.max()+left,rows.min()+y,rows.max()+y)
            cap,tail,t = extent(81,92),extent(93,100),extent(101,106)
            assert cap[:2]==(82,90) and tail[:2]==(94,99)
            assert tail[2:]==(cap[2]+2*scale,cap[3]+2*scale)
            assert t[3]==cap[3] and t[0]-tail[1]-1==(2 if version=='A' else 3)
            if top in (105,113):
                assert extent(148,156)[2:]==extent(157,164)[2:]==tail[2:]
            # Require a long horizontal run away from the measured glyph.
            rules=np.flatnonzero(((roi[:,82:180]>90).sum(axis=1)>85))+y
            assert len(rules)==scale
            clearance=rules[0]-tail[3]
            expected=-2 if version=='A' else 0 if version=='B' and clip==9 else 2
            assert clearance==expected,(version,clip,top,rules,tail)
            print(clip,top,version,'M',*map(int,cap[2:]),'y',*map(int,tail[2:]),
                  'underline',int(rules[0]),'rule minus y end',int(clearance))


def motion(video):
    with Path(__file__).with_name('ps1-r12-views.csv').open(encoding='utf8') as f:
        rows = {int(r['capture']):r for r in csv.DictReader(f)}
    seen=probes=0
    for n in (1,6,7,8,9,13,17,19,21,25):
        row=rows[n]
        path=video / f'C{n:02}.rgb'
        frames=int(row['frames60'])
        seen+=frames
        for x,y in boxes(int(row['view'])):
            assert grid_count(path,512,240,frames,x,y)==(39,39)
            probes+=frames
        if n in (9,19):
            # Skip the actual profile-to-gear transition. Include the full
            # Equipment clip, where the weapon is visible from the start.
            start,y=(16,106) if n==9 else (0,114)
            data=np.memmap(path,mode='r',dtype='<u2',shape=(frames,240,512))
            for top in (y,y+24):
                line=data[start:,top:top+10,82:199]
                assert np.all(line==line[-1])
            print('Both Mythril lines stable from frame',start,'through',frames-1,'in',n)
    print(seen,'R13 video frames,',probes,'card region checks with 39 lit pixels each')


if __name__=='__main__':
    verify(Path(sys.argv[1]))
    mythril(Path(sys.argv[1]))
    if len(sys.argv)>2:
        motion(Path(sys.argv[2]))
