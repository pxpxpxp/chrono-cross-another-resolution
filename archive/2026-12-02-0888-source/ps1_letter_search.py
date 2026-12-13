"""Search only the left stock pane. Template scores nominate crops for human review."""
from collections import defaultdict
from pathlib import Path
import subprocess,sys

import numpy as np
from scipy.signal import fftconvolve
from test_ps1_native_ink import VIDEO,sha256,pen,table
from test_ps1_party_disc import DIGEST,STEM,graphics,modules
from ps1_native_ink import texture,Ink


def load(folder):
    p = (folder/STEM.format(9,1)).read_bytes()
    assert sha256(p).hexdigest()==DIGEST[1]
    return modules(p)[3],graphics(p),Ink(*texture(p))


def peaks(gray,texture,count=2):
    # Normalized cross-correlation, with a contrast floor to suppress flat regions.
    h,w = texture.shape
    def windows(a):
        b = np.pad(a,((1,0),(1,0))).cumsum(0,dtype=np.float64).cumsum(1)
        return b[h:,w:]+b[:-h,:-w]-b[h:,:-w]-b[:-h,w:]
    n = h*w
    a = gray.astype(np.float32)
    energy = windows(a*a)-windows(a)**2/n
    t = texture.astype(np.float32)
    t -= t.mean()
    score = fftconvolve(a,t[::-1,::-1],mode='valid')/np.sqrt(
        np.maximum(n*22**2,energy)*np.sum(t*t))
    for _ in range(count):
        y,x = np.unravel_index(score.argmax(),score.shape)
        yield round(float(score[y,x]),4),int(x),int(y)
        score[max(y-h,0):y+h,max(x-w,0):x+w] = -2


def search(code,gfx,ink,video,out):
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    templ = {s:ink.quad(pen(code,gfx,4,s,32,64)[0])[-1] for s in 'JXjZxq'}
    hits = defaultdict(list)
    command = ['ffmpeg','-v','error','-threads','3','-i',str(video),'-vf',
               'crop=640:480:12:83:1:1,fps=4','-pix_fmt','gray','-f','rawvideo','-']
    yy = ((np.arange(432)+.5)*480/432).astype(int)
    with subprocess.Popen(command,stdout=subprocess.PIPE) as proc:
        frame = 0
        while raw:=proc.stdout.read(640*480):
            time = (frame+.5)/4
            img = np.frombuffer(raw,np.uint8).reshape(480,640)[yy,:]
            # Include the full-width memory card and overlapping transition periods.
            for width in ([512,640] if 78<=time<=106 else [512]):
                grid = img[:,((np.arange(width)+.5)*640/width).astype(int)]
                letters = 'JXj'+('Z' if time>=174 else 'x' if 158<=time<=162 else
                                  'q' if 121<=time<=125 else '')
                for ch in letters:
                    for score,x,y in peaks(grid,templ[ch]):
                        hits[ch].append((score,time,width,x,y))
            frame += 1
        assert proc.wait()==0 and frame==708
    found = []
    for ch,items in hits.items():
        used = []
        for score,t,width,x,y in sorted(items,reverse=True):
            if any(abs(t-u)<4 and width==v and abs(x-i)<4 and abs(y-j)<5 for u,v,i,j in used):
                continue
            used.append((t,width,x,y))
            found.append((ch,score,t,width,x,y))
            if len(used)==(10 if ch in 'JXj' else 2):
                break
        print(ch,max(items),flush=True)
    table(out/'ps1-r9-search.csv','letter ncc seconds grid x y',found)


if __name__=='__main__':
    folder,video,out = map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    search(*load(folder),video,out)
