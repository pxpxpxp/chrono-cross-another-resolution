"""US 1.5 menu timing, in 60 Hz core steps from the first button sample.

Requires Python 3, numpy and zstandard. The exact bright-text mask is measured
at native resolution in each recording. These are visual arrival times only.
"""
from csv import writer
from pathlib import Path
import sys

import numpy as np
import zstandard

KEYS = ('A2','A8','C2','C8')
PARTY = (254,34,414,69)
PROFILE = (52,104,203,118)
EQUIPMENT = (283,178,486,195)
# Event, joypad index, first pressed step, reference step, region.
TESTS = (
    ('main',9,100,300,PARTY),
    ('status',0,387,551,PROFILE),
    ('kid',11,579,767,PROFILE),
    ('leave_status',8,786,908,PARTY),
    ('field',8,923,1020,None),
    ('reopen',9,1225,1412,PARTY),
    ('equipment',0,1571,1712,EQUIPMENT),
    ('leave_equipment',8,1960,2080,PARTY),
    ('field2',8,2191,2358,None),
    ('reopen2',9,2375,2552,PARTY),
)


class Clip:
    def __init__(self,folder,key):
        base=folder/(key+'race')
        self.rows=np.loadtxt(base.with_suffix('.tsv'),dtype=int)
        assert self.rows.shape==(2564,7)
        assert np.array_equal(self.rows[:,0],np.arange(2564))
        assert self.rows[0,5]>0
        assert np.array_equal(self.rows[1:,4],self.rows[:-1,4]+self.rows[:-1,5])
        assert self.rows[-1,6]*4==base.with_suffix('.pcm').stat().st_size
        self.scale=2 if key.startswith('A') else 1
        self.src=np.maximum.accumulate(self.rows[:,0]*(self.rows[:,5]!=0))
        self.data=base.with_suffix('.z').read_bytes()
        assert len(self.data)==self.rows[-1,4]+self.rows[-1,5]
        self.z=zstandard.ZstdDecompressor()
        self.prev=-1
        ram=int(key[1])*1024**2
        assert f'{key} RAM {ram} rate 60 Hz audio 44100' in (folder/(key+'.log')).read_text()

    def frame(self,n):
        if self.src[n]!=self.prev:
            self.prev=self.src[n]
            _,_,w,h,off,size,_=self.rows[self.prev]
            raw=self.z.decompress(self.data[off:off+size])
            self.pixels=np.frombuffer(raw,'<u2').reshape(h,w)
        return self.pixels

    def arrival(self,press,ref,box):
        if box is None:
            # The field has moving characters. Require 95% of its settled
            # average green channel and the correct resolution.
            def level(i):
                a=self.frame(i)
                if a.shape!=(240,320):
                    return 0.0
                return np.mean((a>>5)&63)
            threshold=0.95*level(ref)
            assert threshold>2
            matches=[level(i)>=threshold for i in range(press,ref+1)]
        else:
            x,y,right,bottom=box
            s=self.scale
            def text(i):
                a=self.frame(i)
                if a.shape!=(240*s,512):
                    return None
                return ((a[y*s:bottom*s,x:right]>>5)&63)>32
            target=text(ref)
            assert target is not None and target.sum()>100
            matches=[np.array_equal(text(i),target) for i in range(press,ref+1)]
        k=matches.index(True)
        assert k and all(matches[k:]) and len(matches)-k>=24
        if self.rows[press,1]==9:
            # A new signal size alone can still be black.
            first=next(i for i in range(press,ref+1)
                       if self.rows[i,2]==512 and np.any(self.frame(i)))
            assert first==press+k
        return k


def measure(folder,out):
    clips={key:Clip(folder,key) for key in KEYS}
    stock=clips['A2']
    assert all(np.array_equal(p.rows[:,1],stock.rows[:,1]) for p in clips.values())
    assert np.array_equal(stock.rows,clips['A8'].rows) and stock.data==clips['A8'].data
    print('Stock A2 and A8 captures match, all four runs use the same controller steps.')
    with out.open('w',newline='') as f:
        csv=writer(f,lineterminator='\n')
        csv.writerow(('event','button','step','reference','US_2MB','US_8MB','v15_2MB','v15_8MB'))
        for tag,btn,start,ref,box in TESTS:
            assert np.array_equal(stock.rows[start-1:start+5,1],[50,btn,btn,btn,btn,50])
            counts=[p.arrival(start,ref,box) for p in clips.values()]
            assert counts[0]==counts[1]
            csv.writerow((tag,{0:'X',9:'Triangle',11:'R1',8:'Circle'}[btn],start,ref,*counts))
            print(tag,'from',start,'to',*(start+k for k in counts),'elapsed',*counts)


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    measure(*map(Path,sys.argv[1:]))
