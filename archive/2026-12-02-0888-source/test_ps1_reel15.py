"""Check the encoded highlights, including every timer transition, against the private edit."""
from hashlib import sha256
import json
import subprocess as sp
import numpy as np
from PIL import Image
import reel_ps1_v15 as edit


def samples():
    offset=0
    for key,n in edit.SEGMENTS:
        if key.startswith('race'):
            i=int(key[-1])
            event,_,first=edit.RACES[i]
            press,_,counts=edit.TIMES[event]
            # Check the frame before and on each stop, including consecutive stops.
            changes=[press-first+delay for delay in (0,*counts)]
            selected={x+y for x in changes for y in (-1,0)}|{0,n-1}
            for t in sorted(selected):
                yield offset+t,edit.race(i,t)
        elif key.startswith('menu'):
            # Compare a full view, both crops and the locator during each detail.
            seq=edit.menu_run(int(key[4:]))
            for t in range(4):
                frame=next(seq)
            yield offset+6,frame
        else:
            yield offset+110,{'title':edit.hero,'why':edit.why,'speed':edit.bumper,
                              'results':edit.result,'end':lambda x:edit.hero(x,True)}[key](110)
        offset+=n
    assert offset==7140


def check():
    p=edit.OUT/edit.FILM
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',
                                    '-show_chapters',str(p)]))
    v,a=meta['streams'][:2]
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==('h264',1920,1080,'60/1','7140')
    assert (a['codec_name'],a['channels'],a['sample_rate'])==('aac',2,'44100')
    assert float(v['duration'])==float(a['duration'])==119
    chapters=meta['chapters']
    assert len(chapters)==18 and float(chapters[9]['start_time'])==81
    assert [float(ch['start_time']) for ch in chapters[10:16]]==list(range(84,108,4))
    want={i:np.asarray(f.resize((480,270),Image.Resampling.BICUBIC)).astype('f') for i,f in samples()}
    sel='+'.join(f'eq(n\\,{i})' for i in want)
    cmd=['ffmpeg','-v','error','-xerror','-i',str(p),'-vf',f'select={sel},scale=480:270:flags=bicubic',
         '-fps_mode','passthrough','-an','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    actual=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(len(want),270,480,3)
    errors=[np.abs(x-ref).mean() for x,ref in zip(actual,want.values())]
    print('Largest sampled frame mean absolute RGB difference on 8-bit channels',round(float(max(errors)),3))
    assert max(errors)<5
    # Compare the same encoded clock areas to the source. A one-frame error
    # near the press or any of the three arrivals must not go unnoticed.
    tests=0
    for i,(event,_,first) in enumerate(edit.RACES):
        press,_,counts=edit.TIMES[event]
        for dt in sorted({0,*counts}):
            k=(84+4*i)*60+press-first+dt
            idx=list(want).index(k)
            assert list(want)[idx-1]==k-1
            area=np.s_[25:56,:] if dt==0 else np.s_[200:245,:]
            for n,m,other in [(idx,k,k-1),(idx-1,k-1,k)]:
                pixels=actual[n][area]
                assert np.abs(pixels-want[m][area]).mean()<np.abs(pixels-want[other][area]).mean(),(i,k,n)
            tests+=1
    print('Decoded',v['nb_frames'],'frames and compared',len(want),'samples across',len(edit.SEGMENTS),'segments.')
    print('Verified both sides of',tests,'timer transitions in six comparisons.')
    print('1920 x 1080, 60 fps, 119 seconds, AAC stereo, 18 chapter markers.')
    print(sha256(p.read_bytes()).hexdigest(),p.name)


if __name__=='__main__':
    assert __debug__
    check()
