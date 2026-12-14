"""Check the full-rate intro comparison against the established title and card masks."""
from pathlib import Path
import sys
import csv
import numpy as np
import zstandard


class Record:
    def __init__(self,folder,key):
        self.rows = np.loadtxt(folder/(key+'.tsv'),dtype=int)
        self.src = np.maximum.accumulate(self.rows[:,0]*(self.rows[:,5]!=0))
        self.z = zstandard.ZstdDecompressor()
        self.stream = (folder/(key+'.z')).open('rb')
        self.prev = -1
        assert self.rows[0,5]>0 and self.rows[-1,6]*4==(folder/(key+'.pcm')).stat().st_size
        assert np.array_equal(self.rows[:,0],np.arange(len(self.rows)))

    def frame(self,i):
        if self.src[i] != self.prev:
            self.prev = self.src[i]
            _,_,w,h,off,size,_ = self.rows[self.prev]
            self.stream.seek(off)
            self.pix = np.frombuffer(self.z.decompress(self.stream.read(size)),'<u2').reshape(h,w)
        return self.pix


def check(root,out):
    buttons = np.full(819,50)
    for step,key in ((24,3),(474,5),(535,0),(747,5)):
        buttons[step:step+4]=key
    with out.open('w',newline='') as f:
        table=csv.writer(f,lineterminator='\n')
        table.writerow(('build','MB','Start_to_choices','Continue_to_slots'))
        for k in ('A2','A8','C2','C8'):
            clip=Record(root,k+'title')
            assert np.array_equal(clip.rows[:,1],buttons)
            def ink(frame,rect):
                x,y,r,b=rect
                scale=len(frame)//240
                if frame.shape[1]!=640:
                    return None
                return ((frame[y*scale:b*scale,x:r]>>5)&63)>38
            timings=[]
            for start,end,rect in ((24,479,(55,140,244,204)),(535,818,(175,178,467,217))):
                target=ink(clip.frame(end),rect)
                assert target.sum()>100
                series=[]
                for i in range(start,end+1):
                    m=ink(clip.frame(i),rect)
                    series.append(0 if m is None else (m&target).sum()/(m|target).sum())
                timings.append(next(i for i,x in enumerate(series) if x>=.65))
                if start==535:
                    assert timings[-1]==next(i for i,x in enumerate(series) if x>=.95)
            print(k,*timings)
            assert timings==([278,66] if k[0]=='A' else [290,68 if k[1]=='2' else 69])
            table.writerow(('Original US' if k[0]=='A' else 'v1.5',k[1],*timings))
    names=[Record(root,k+'2name') for k in 'AC']
    assert np.array_equal(names[0].rows[:,1],names[1].rows[:,1])
    for clip,height in zip(names,[480,240]):
        assert (clip.rows[163:403,2:4]==[512,height]).all()
    print('Title and card arrival in 60 Hz steps. Name grid dimensions verified.')


if __name__=='__main__':
    assert __debug__
    check(*map(Path,sys.argv[1:]))
