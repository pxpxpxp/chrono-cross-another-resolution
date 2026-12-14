"""R23 Disc 1 returns and both-disc loader regressions. Requires private captures."""
import sys
from pathlib import Path

import numpy as np
from test_ps1_digit_frames23 import check
from test_ps1_live_indent22 import returns
from test_ps1_card21 import sample, r21
from test_ps1_preflight18 import SCENES, letters, quads, check_hp, gpu


def other(stock,base,active):
    for mb in (2,8):
        origins=[]
        for scene in SCENES:
            key=f'G{mb}-'+scene
            orig,ref=sample(stock,'A1-'+scene)
            before,_=sample(base/'trace',key)
            now,new=sample(active/'trace',key)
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
        print(mb,'MiB, 11 screens checked against stock, 912 registered origins, six Status returns and reopen.')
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
    check(base/'trace',work/'vfinal/trace',out/'ps1-r23-frames.csv')
    returns(work)
    other(stock,base,work/'vfinal')
