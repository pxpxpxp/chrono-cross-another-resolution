"""Verify the unedited 60 Hz sources for the paired Status switch, US Disc 1."""
from pathlib import Path
import sys
import numpy as np
import zstandard


class Clip:
    def __init__(self,path,factor):
        self.rows=np.loadtxt(path.with_suffix('.tsv'),dtype=int)
        assert self.rows.shape==(583,7)
        assert np.all(self.rows[:,0]==np.arange(583))
        assert np.all(self.rows[76:556,2:4]==[512,240*factor])
        self.phase=factor
        self.file=path.with_suffix('.z').read_bytes()
        self.src=np.maximum.accumulate((self.rows[:,5]>0)*self.rows[:,0])
        self.decoder=zstandard.ZstdDecompressor()

    def frame(self,i):
        _,_,w,h,off,n,_=self.rows[self.src[i]]
        data=self.decoder.decompress(self.file[off:off+n])
        return np.frombuffer(data,'<u2').reshape(h,w)

    def profile(self,i):
        f=self.phase
        return ((self.frame(i)[104*f:118*f,52:203]>>5)&63)>32

    def arrival(self):
        target=self.profile(460)
        assert target.any()
        ok=[np.array_equal(self.profile(i),target) for i in range(265,556)]
        k=ok.index(True)
        assert all(ok[k:])
        return k

    def armor(self,i):
        f=self.phase
        pixels=self.frame(i)
        panel=pixels[131*f:142*f,82:158]
        # Require all RGB channels above 145 on the RGB565 capture.
        bright=((panel>>11)>=18)&(((panel>>5)&63)>=37)&((panel&31)>=18)
        rule=(pixels[140*f:141*f,82:206]>>5)&63
        assert np.all((rule>=23).sum(axis=1)>98)
        return bright


def compare(root):
    clips=[Clip(root/(p+'inspect'),f) for p,f in [('A7',2),('H7',1),('J1',1)]]
    a,h,j=clips
    assert all(np.array_equal(a.rows[:,1],clip.rows[:,1]) for clip in clips)
    assert np.flatnonzero(a.rows[:,1]==11).tolist()==[265,266,267,268]
    times=[x.arrival() for x in clips]
    print('R1 at 265. Steps to stable first Profile line for PS1, R16 and R17',times)
    assert times==[126,71,71]
    for rev,clip in zip(('PS1','R16','R17'),clips):
        band=clip.armor(150)
        assert all(np.array_equal(clip.armor(i),band) for i in range(110,260))
        for char,left,right in [('M',82,92),('y',93,101)]:
            yy,xx=np.where(band[:,left-82:right-82])
            print(rev,char,'bright X',xx.min()+left,xx.max()+left,
                  'Y',yy.min()+131*clip.phase,yy.max()+131*clip.phase)
    assert np.array_equal(h.armor(150),j.armor(150))
    assert all(np.array_equal(h.frame(i)[95:193,42:218],j.frame(i)[95:193,42:218])
               for i in range(110,260))
    print('150 Status frames. R16 and R17 gear panels match pixel for pixel.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    compare(Path(sys.argv[1]))
