"""R22 private PCSX-ReARMed checks. RGB565, GPU packets and matching US references."""
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from string import ascii_letters, digits
from tempfile import TemporaryDirectory

import numpy as np
from verify_r22 import DISCS
from cached_text import CHARS
from native_items import descriptor, graphics
from ps1_tracking_pixels import pair_gap
from test_ps1_card21 import r21, sample
from test_ps1_controls19 import panels
from test_ps1_pairs19 import check as pairs
from test_ps1_preflight18 import cells, names, write, SCENES, check_hp, letters, quads, gpu


def selections(work,out,ids):
    ledger=[]
    stats=Counter()
    for slot in [*range(1,54),*range(61,65),251]:
        gear=slot==251
        folder='tight' if gear else 'items'
        name='gear251' if gear else f'item{slot:02d}'
        origin={}
        for key in ('A1','R2','R8'):
            stock=key=='A1'
            scale=2 if stock else 1
            root=work/('B' if stock else 'C')/folder/'trace'
            run=list(cells(root,key+'-'+name))
            if stock:
                ref=run
            assert len(run)==len(ref)
            rails=[]
            lines=defaultdict(list)
            for j,(x,y,glyph,frame,uv) in enumerate(run):
                X,Y,_,_,U=ref[j]
                assert U==uv
                left=x<220
                if not stock:
                    if gear:
                        assert y-Y//2 in ((0,4,8) if not left else (0,-4))
                    else:
                        assert y==Y//2
                        lo=-3 if slot==6 and not left else 0
                        assert lo<=x-X<=5
                diff=(glyph>0)&(glyph!=frame)
                if diff.any():
                    assert left and ids[uv] in 'gyp' and (frame[diff]==40082).all()
                    rails.append(j)
                if gear and left:
                    continue
                start=33 if left else 180 if gear else 177
                pitch=8 if gear and stock else 12
                n=(y//scale-start)//pitch
                lines[left,n].append((x,y,glyph,uv))
            if stock:
                expected=rails
            assert rails==expected
            stats[key,'rule']+=len(rails)
            for (left,n),line in sorted(lines.items()):
                line.sort(key=lambda r:r[0])
                gaps=[pair_gap(a[:3],b[:3],1) for a,b in zip(line,line[1:])]
                gaps=[g for g in gaps if g is not None]
                stats[key,'pairs']+=len(gaps)
                stats[key,'touches']+=gaps.count(0)
                assert stock or min(gaps,default=1)>=1
                if left or gear:
                    continue
                first=min(x+np.where(a)[1].min() for x,y,a,u in line)
                stop=max(x+np.where(a)[1].max()+1 for x,y,a,u in line)
                if stock:
                    origin[n]=(first,stop)
                    continue
                assert 241<first and stop<491
                t=int(ids.get(line[0][3])=='t')
                assert first==origin[n][0]+t,(key,slot,n,first,origin[n])
                if slot==6 and n==2:
                    gap=[b[0]-a[0]-a[2].shape[1] for a,b in zip(line,line[1:])]
                    assert set(gap)=={1,4} and gap.count(4)==5 and stop==488
                ledger.append((key,slot,n+1,*origin[n],first,stop,t,first-241,491-stop))
    a,b=([r[1:] for r in ledger if r[0]==key] for key in ('R2','R8'))
    assert a==b and len(a)==160
    print('57 Key Items selections including dummy 64, and Equipment 251 per boot.')
    print('160 description lines per RAM size. Stock starts',sum(r[2]==r[4] for r in a),
          'leading t adjustments',sum(r[6] for r in a))
    for key in ('A1','R2','R8'):
        print(key,'adjacent pairs, touches, list-rule crossings',
              *[stats[key,n] for n in ('pairs','touches','rule')])
    write(out/'ps1-r22-ink.csv','boot slot line xPS1 endPS1 x22 end22 leading_t left_gap right_gap',ledger)


def compare(work,out):
    unchanged=Counter()
    for group in ('items','tight','compare'):
        for src in (work/'C'/group/'trace').glob('R?-*.raw'):
            prev=work/'B'/group/'trace'/src.name
            diff=(np.fromfile(prev,'<u2')!=np.fromfile(src,'<u2')).reshape(240,512)
            key,tag=src.stem.split('-')
            if tag in ('item06','item51'):
                x,y,r,b=(242,177,489,211) if tag=='item06' else (266,177,440,187)
                assert diff.any()
                diff[y:b,x:r]=False
            else:
                unchanged[key]+=1
            assert not diff.any(),src.name
    assert unchanged=={'R2':85,'R8':85}
    print('R21/R22 per mode, 85 unchanged frames, 2 changed only within the selected text.')
    ids={}
    for disc in (1,2):
        p=next((work/'build').glob(f'*Disc{disc}.bps')).read_bytes()
        assert sha256(p).hexdigest()==DISCS[disc][1]
        table=graphics(p)[0x8d3c:]
        lookup={descriptor(table,CHARS[ch])[2]:ch for ch in ascii_letters+digits}
        assert not ids or lookup==ids
        ids=lookup
    selections(work,out,ids)
    with TemporaryDirectory() as temp:
        path=Path(temp)
        view=path/'view'
        (view/'compare/trace').mkdir(parents=True)
        (view/'controls').symlink_to((work/'C/controls').resolve())
        for group,prefix in [('B','A1'),('C','R2'),('C','R8')]:
            for source in (work/group/'compare/trace').glob(prefix+'-*'):
                (view/'compare/trace'/source.name).symlink_to(source.resolve())
        names(view/'compare/trace',ids,path)
        panels(view,path,ids)
        pairs(work/'C/pairs',ids,path)
        for file in path.glob('*.csv'):
            assert file.read_bytes()==Path(__file__).with_name(file.name).read_bytes(),file.name
        for tag in 'main profile equipped armor accessories use useitem allocate remove items customize fieldpad battlepad'.split():
            gpu.root=view/'compare/trace'
            draws=[]
            for key in ('A1','R2','R8'):
                commands=gpu.frames(key+'-'+tag,False)[0]
                assert not gpu.white(commands)
                draws.append(list(quads(commands)))
            for i in (1,2):
                if tag=='profile' and i==2:
                    # The expanded renderer retains the previous Profile here.
                    a,b=[gpu.pixels(k+'-profile') for k in ('R2','R8')]
                    assert np.array_equal(a[118:206,56:201],b[118:206,56:201])
                else:
                    list(letters(draws[0],draws[i],'party' if tag=='main' else tag))
    print('Name, panel and pair measurements match the archived R18/R19 tables.')


def returns(work):
    # Compare the visible paragraph after a cold boot and each trip back from
    # the field with the independent scrolling-inventory capture.
    from PIL import Image
    folder=work/'back/still'
    for key in ('R2','R8'):
        for j,n in enumerate((6,51,6,51)):
            rgb=np.asarray(Image.open(folder/f'{key}item{j}.ppm')).astype(np.uint16)
            frame=((rgb[:,:,0]>>3)<<11)|((rgb[:,:,1]>>2)<<5)|(rgb[:,:,2]>>3)
            ref=np.fromfile(work/f'C/items/trace/{key}-item{n:02d}.raw','<u2').reshape(240,512)
            assert np.array_equal(frame[173:211,238:494],ref[173:211,238:494])
            field=Image.open(folder/f'{key}field{j}.ppm')
            assert field.size==(320,240) and field.getbbox()
        for name in ('menu0','menu1','menu2','menu3','reopen'):
            menu=Image.open(folder/f'{key}{name}.ppm')
            assert menu.size==(512,240) and menu.getbbox()
    print('Per mode, four continuous Items returns and reopen, paragraph pixels matched on every visit.')


def other(stock,base,active):
    for mb in (2,8):
        origins=[]
        for scene in SCENES:
            key=f'G{mb}-'+scene
            orig,ref=sample(stock,'A1-'+scene)
            before,_=sample(base/'trace',key)
            now,new=sample(active/'trace',key)
            assert np.array_equal(before,now),key
            origins.extend(letters(list(quads(ref[0])),list(quads(new[0])),scene))
            if scene in ('party','status','gear','elements'):
                check_hp(orig,before,now,scene)
        assert len(origins)==912
        rows=[r.split() for r in (active/f'H{mb}.counts').read_text().splitlines()]
        assert [r[0] for r in rows]==['boot','name','intro']+['party','status','return']*6+['reopen']
        assert all(int(n)>0 and int(w)==0 for _,n,w in rows)
        for j in range(6):
            img=(active/'still'/f'H{mb}field{j}.ppm').read_bytes()
            assert img.startswith(b'P6\n320 240') and any(img[-320*240*3:])
        print(mb,'MiB, 11 screens matched R21, 912 registered origins, six Status returns and reopen.')
    count=0
    for d,key in ((1,'H1'),(1,'H8'),(2,'H2'),(2,'H9')):
        for scene in ('choice','selector','second','empty1','empty2'):
            tag=key+'-'+scene
            a,_=sample(base/'trace',tag,scene!='choice')
            b,frames=sample(active/'trace',tag,scene!='choice')
            assert np.array_equal(a,b)
            if scene=='choice':
                continue
            _,old=sample(stock,f'A{d}-'+scene)
            assert len(frames)==len(old)==15
            for frame,ref in zip(frames,old):
                draw=gpu.quads(frame,0x2c3c)
                assert draw==sorted(map(r21,gpu.quads(ref,0x2c3c)))
                count+=len(draw)
    assert count==11280
    timing=list((base/'bench').glob('V*'))
    assert len(timing)==22 and len(list((active/'bench').glob('V*')))==22
    for log in timing:
        assert log.stat().st_size and log.read_bytes()==(active/'bench'/log.name).read_bytes(),log.name
    print(count,'card glyph placements and all 11 timing and read traces passed.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    work,stock,base,out=map(Path,sys.argv[1:])
    compare(work,out)
    returns(work)
    other(stock,base,work/'vfinal')
