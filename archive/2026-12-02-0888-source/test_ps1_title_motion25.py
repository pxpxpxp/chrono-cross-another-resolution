"""Check private US Disc 1 title pixels and input timing over a continuous run.

Arguments are 1.5 race, candidate race, 1.5 trace, candidate trace,
output CSV, and the candidate physical top row (19 or 20).
"""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

from test_ps1_live_title25 import rgb, palette, texture, write
from test_ps1_speed15 import Clip, TESTS

BOX = np.s_[19:28,357:490]
# Native horizontal pen and WIND texture coordinates for titles reached
# in the continuous race. Elements uses two independently submitted parts.
DATA = {
    'status': [(381,8,85,109,10)],
    'elements': [(357,112,95,114,10),(471,186,76,19,9)],
    'equipment': [(387,8,95,103,10)]
}


def frames(trace,mb,top):
    vram = np.fromfile(trace/f'G{mb}-party.vrm','<u2').reshape(512,1024)
    tile = texture(vram,14)[128:192:2,:64]
    bg = np.tile(rgb(palette(vram,0x3038),128)[tile],(8,8))[(np.arange(240)-10)%32,:]
    wind = texture(vram,13)
    clut = palette(vram,0x34f6)
    for name,parts in DATA.items():
        full,dark = bg.copy(),bg.copy()
        for x,u,v,w,h in parts:
            if top==22:
                y = (35-h)//2+10
                passes = [(78,v,2),(128,v+1,2)]
                n = h//2
            else:
                y,n = top,28-top
                passes = [(128,v,1)]
            area = np.s_[y:y+n,x:x+w]
            for i,(gain,start,pitch) in enumerate(passes):
                ix = wind[start:start+pitch*n:pitch,u:u+w]
                full[area] = np.where(ix,rgb(clut,gain)[ix],full[area])
                # These specific transition steps show only the zero-gain
                # first pass over the undimmed background.
                if not i:
                    dark[area][ix!=0] = 0
        yield name,full[BOX]
        if name!='elements':
            yield 'dark_'+name,dark[BOX]
        if name=='status':
            a = full[BOX]
            channels = np.stack([a>>11,(a>>6)&31,a&31],axis=-1).astype(int)
            for n in range(2,25,2):
                yield f'fade_{n}',np.maximum(0,channels-n)@[2048,64,1]


def verify(old_race,new_race,old_trace,new_trace,out,top=19):
    ledger = []
    for mb in (2,8):
        key = f'C{mb}'
        old,new = (Clip(root,key) for root in (old_race,new_race))
        # Joypad input, image dimensions and audio sample count for every step.
        assert np.array_equal(old.rows[:,[0,1,2,3,6]],new.rows[:,[0,1,2,3,6]]),key
        # Quantify waveform differences separately from visible timing.
        x,y = [np.fromfile(folder/(key+'race.pcm'),'<i2').astype(float)
               for folder in (old_race,new_race)]
        assert x.shape==y.shape==(2*new.rows[-1,6],)
        assert np.max(np.abs(y))<32767
        corr = np.corrcoef(x,y)[0,1]
        ratio_db = 10*np.log10(np.mean(y*y)/np.mean(x*x))
        print(key,len(y)//2,'stereo samples,',np.count_nonzero(x!=y),
              'changed channel samples, no clipping, correlation %.6f, RMS delta %+.6f dB.'%(corr,ratio_db))
        for tag,button,start,ref,box in TESTS:
            assert new.rows[start,1]==button
            steps = [c.arrival(start,ref,box) for c in (old,new)]
            assert steps[0]==steps[1],(key,tag,steps)
            ledger.append((mb,tag,start,*steps))
        baseline = {a.astype('<u2').tobytes():name for name,a in frames(old_trace,mb,22)}
        target = dict(frames(new_trace,mb,top))
        assert len(target)==len(baseline)==17
        observed = Counter()
        for i in range(len(old.rows)):
            a,b = old.frame(i),new.frame(i)
            phase = baseline.get(a[BOX].tobytes()) if a.shape==(240,512) else None
            if phase:
                observed[phase]+=1
                expected = a.copy()
                expected[BOX] = target[phase]
            else:
                expected = a
            delta = expected!=b
            if delta.any():
                raise AssertionError((key,i,phase,int(delta.sum()),np.argwhere(delta)[0]))
        assert set(observed)==set(target)
        assert observed['dark_status']==2 and observed['dark_equipment']==1
        assert all(observed['fade_'+str(n)]==2 for n in range(2,25,2))
        print(key,len(old.rows),'steps,',len(TESTS),'matched arrivals, same per-step audio sample counts.')
        print(key,'steady steps for Status, Elements, Equipment',
              *(observed[k] for k in DATA),'plus 3 dark and 24 fade steps, zero unexplained pixels.')
    write(out,'MiB event input_step v15_steps candidate_steps',ledger)


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    verify(*map(Path,sys.argv[1:6]),int(sys.argv[6]))
