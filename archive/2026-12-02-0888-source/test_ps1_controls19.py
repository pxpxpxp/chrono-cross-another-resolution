"""Compare actual RGB565 ink, including the single-pass Elements colors."""
from pathlib import Path
import sys

import numpy as np
import test_ps1_font_trace as gpu
from test_ps1_live_caption import SCENES, captures, check_hp, letters, quads
from test_ps1_preflight18 import atlas, items, names, write
from test_ps1_pairs19 import lookup
from ps1_tracking_pixels import pair_gap


def load(root, tag):
    gpu.root = root
    commands = gpu.frames(tag,False)[0]
    assert not gpu.white(commands)
    return gpu.pixels(tag), commands


def native(commands):
    return [c for c in commands if c[0]>>24 in (0x64,0x2c) and c[2]>>16 == 0x2c20]


def rgb(clut, cmd):
    gain = np.array([(cmd[0]>>i)&255 for i in (0,8,16)])
    levels = np.minimum(31, clut*gain//128)
    return levels[:,0]*2048 + levels[:,1]*64 + levels[:,2]


def suffix(root, tag, screen, commands, step):
    vram = np.fromfile(root/(tag+'.vrm'),'<u2').reshape(512,1024)
    words = vram[:256,768:832]
    tex = np.stack([(words>>(4*i))&15 for i in range(4)],axis=-1).reshape(256,256)
    pal = vram[0x36b6//64,864:880].astype(int)
    colors = np.stack([pal>>i&31 for i in (0,5,10)],axis=-1)
    spans = {}
    for cmd in commands:
        if cmd[0]>>24 != 0x2c or cmd[2]>>16 != 0x36b6 or cmd[1]&65535 not in (227,238):
            continue
        (x,y,w,h,_,u,v,g), = quads([cmd])
        assert g==64 and (u,v) == ((215,57) if x==227 else (252,44))
        y += 20//step
        ix = tex[v:v+h*step:step,u:u+w]
        ink = rgb(colors,cmd)[ix]
        assert np.array_equal(ink[ix>0], screen[y:y+h,x:x+w][ix>0])
        xx = x + np.where(ink)[1]
        spans[x] = (xx.min(),xx.max())
    assert spans == {227:(228,236),238:(238,240)}
    return spans[238][0]-spans[227][1]-1


def verify(root, key, scene, original, ids):
    tag = key+'-'+scene
    screen, commands = load(root,tag)
    tex, clut = atlas(root,tag)
    stock = key=='A1'
    stride = 1 if stock else 2
    it = iter(native(commands))
    singles = pixels = 0
    ink = []
    for cmd in original:
        (x,y,w,h,c,u,v,g), = quads([cmd])
        draw = next(it)
        (X,Y,W,H,C,U,V,G), = quads([draw])
        assert (y//stride,w,c,u) == (Y,W,C,U)
        assert 0 <= X and X+W <= screen.shape[1] and 0 <= Y < 224*(3-stride)
        if X < x:
            # Centered Custom Window Frame. One extra t column is shared
            # about the center. Only the first three glyphs move left.
            assert not stock and scene=='window' and y==330 and x in (194,204,212) and X==x-1
        assert X-x <= 4
        stages = [draw]
        if not stock:
            if V==v:
                stages.append(next(it))
            else:
                assert V==v+1 and g>128 and cmd[0]==draw[0]
                singles += 1
        else:
            assert V==v and X==x
        image = np.zeros((H,W),int)
        for j, phase in enumerate(stages):
            (a,b,width,height,pal,tx,ty,gain), = quads([phase])
            assert (a,b,width,pal,tx,ty)==(X,Y,W,C,U,V+j)
            ix = tex[ty:ty+height*stride:stride,tx:tx+width]
            image[:height] = np.where(ix>0,rgb(clut,phase)[ix],image[:height])
        Y += 20//stride
        sample = screen[Y:Y+H,X:X+W]
        mask = image>0
        assert mask.any() and sample.shape==mask.shape
        assert np.array_equal(image[mask],sample[mask]), (tag,X,Y)
        pixels += int(mask.sum())
        ink.append((X,Y,image,ids.get(u+256*v,'?')))
    assert next(it,None) is None
    # Keep separate columns apart. Compare letters in the same row only.
    gaps = []
    for left, right in zip(ink,ink[1:]):
        a,b = sorted([left,right],key=lambda q:q[0])
        if abs(a[1]-b[1])>2 or b[0]-a[0]>a[2].shape[1]+5:
            continue
        gap = pair_gap(a[:3],b[:3],1)
        if gap is not None:
            gaps.append(gap)
            assert stock or gap >= 1, (tag,a[0],a[1],a[3],b[3],gap)
    analog = suffix(root,tag,screen,commands,stride) if scene in ('pad','fight','change') else ''
    return (key,scene,len(ink),singles,pixels,len(gaps),min(gaps),gaps.count(0),analog)


def panels(base,out,ids):
    rows = []
    for group, scenes in [('controls','prof01 prof10 gear0 slot action sound mono window pad fight change'),
                          ('compare','armor accessories allocate remove')]:
        root = base/group/'trace'
        for scene in scenes.split():
            orig = native(load(root,'A1-'+scene)[1])
            for key in ('A1','R2','R8'):
                rows.append(verify(root,key,scene,orig,ids))
            assert rows[-2][1:]==rows[-1][1:]
    write(out/'ps1-r19-panels.csv',
          'boot scene glyphs single_pass_240p ink_pixels adjacent_pairs min_gap touches suffix_gap', rows)
    for key in ('A1','R2','R8'):
        print(key,'cells, single-pass 240p, exact ink, adjacent pairs, touching',
              *(sum(r[i] for r in rows if r[0]==key) for i in (2,3,4,5,7)))


def legacy(stock,active,base,ids,out):
    origins = []
    for scene in SCENES:
        a,ref = captures(stock,scene,True)
        r,new = captures(active,scene)
        origins.extend(letters(ref[0],new[0],scene))
        if scene in ('party','elements','status','gear'):
            check_hp(a,r,r,scene)
    assert len(origins)==912
    print('Disc 1, 2 MiB, 11 scenes, 912 matched origins')
    # Isolate legacy filenames so running alongside R18 cannot overwrite it.
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        names(base/'compare'/'trace',ids,Path(temp))
        items(base,ids,Path(temp))
        for suffix in ('names','inventory'):
            data = (Path(temp)/f'ps1-r18-{suffix}.csv').read_bytes()
            assert data == Path(__file__).with_name(f'ps1-r18-{suffix}.csv').read_bytes()
            (out/f'ps1-r19-{suffix}.csv').write_bytes(data)


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    base,stock,active,out = map(Path,sys.argv[1:])
    ids = lookup(base/'build')
    panels(base,out,ids)
    legacy(stock,active,base,ids,out)
