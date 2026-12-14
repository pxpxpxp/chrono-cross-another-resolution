"""Both US title routes with the same CUE and core naming convention as R24."""
from pathlib import Path
import sys
import numpy as np
from test_ps1_card20 import sample
from test_ps1_card21 import r21
import test_ps1_font_trace as gpu


def verify(stock,base,revision):
    count=0
    for d,key in ((1,'H1'),(1,'H8'),(2,'H2'),(2,'H9')):
        for scene in ('choice','selector','second','empty1','empty2'):
            name=key+'-'+scene
            a,_=sample(base,name,scene!='choice')
            b,frames=sample(revision,name,scene!='choice')
            assert np.array_equal(a,b),name
            if scene=='choice':
                continue
            _,old=sample(stock,f'A{d}-'+scene)
            assert len(frames)==len(old)==15
            for frame,ref in zip(frames,old):
                draw=gpu.quads(frame,0x2c3c)
                assert draw==sorted(map(r21,gpu.quads(ref,0x2c3c)))
                count+=len(draw)
    assert count==11280
    print('20 title and empty-card snapshots identical to 1.5,',count,'mapped US glyph placements.')
    print('Both US discs at 2 and 8 MiB in PCSX-ReARMed. No populated cards or swaps.')


if __name__=='__main__':
    assert __debug__
    verify(*map(Path,sys.argv[1:]))
