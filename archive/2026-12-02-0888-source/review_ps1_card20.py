"""Generate a private, offline view of matched emulator frames. Do not commit the output."""
from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def encode(a):
    a = a.astype(int)
    rgb = np.stack([(a>>11)*255//31,((a>>5)&63)*255//63,(a&31)*255//31], axis=-1).astype('u1')
    stream = BytesIO()
    Image.fromarray(rgb).save(stream,'WEBP',lossless=True,method=1)
    assert np.array_equal(rgb,np.array(Image.open(stream)))
    return 'data:image/webp;base64,'+b64encode(stream.getvalue()).decode()


def build(base,stock,prior,out):
    active = base/'v20'
    index, pictures, scenes = {}, [], []
    def add(a):
        digest = (a.shape,sha256(a.tobytes()).digest())
        if digest not in index:
            index[digest] = len(pictures)
            pictures.append(encode(a))
        return index[digest]

    def frame(folder,key,name):
        height = 480 if key.startswith('A') else 240
        a = np.fromfile(folder/(key+'-'+name+'.raw'),'<u2').reshape(height,-1)
        assert a.shape[1] in (512,640)
        return add(a)

    def scene(title,name,folder='',disc=1):
        left,right = stock,active/'trace'
        keys = ['G2','G8']
        before = None
        if folder=='title':
            keys = [f'H{disc}',f'H{disc+7}']
            if disc==1:
                before = frame(prior,'H1',name)
        elif folder:
            left,right = base/folder/'trace',active/folder/'trace'
            keys = ['R2','R8']
        scenes.append([title,frame(left,f'A{disc}',name),*[frame(right,key,name) for key in keys],before])

    for d in (1,2):
        for key,label in [('selector','Continue · Slot 1'),('second','Continue · Slot 2'),
                          ('empty1','No card · Slot 1'),('empty2','No card · Slot 2'),
                          ('choice','New Game / Continue')]:
            scene(f'Disc {d}  /  {label}',key,'title',d)
    for label,key in [('Main','party'),('Status · Serge','status'),('Status · Kid','kid'),
                      ('Equipment · Weapons','gear'),('Elements','elements'),('Elements · Allocate','allocate'),
                      ('Key Items · Empty','items'),('Customize','customize'),('Controller','controller'),
                      ('Save / Load','load'),('In-game card selector','gamecard')]:
        scene(label,key)
    for label,key in [('Profile · Serge','prof01'),('Profile · Kid','prof10'),('Status · Mythril Mail','gear0'),
                      ('Elements · Slot','slot'),('Elements · Confirm','action'),('Customize · Sound','sound'),
                      ('Customize · Monaural','mono'),('Customize · Window','window'),
                      ('Controller · Field','pad'),('Controller · Battle','fight'),('Controller · Selection','change')]:
        scene(label,key,'controls')
    for label,key in [('Equipment · Armor','armor'),('Equipment · Accessories','accessories'),
                      ('Elements · Use','use'),('Elements · Use item','useitem'),('Elements · Remove','remove')]:
        scene(label,key,'compare')
    scene('Equipment · Pendragon Sigil A  /  Test inventory','gear251','tight')
    for n in [*range(1,54),61,62,63,64]:
        extra = {6:' · Einlanzer',51:' · Medical Book',64:' · Dummy'}.get(n,'')
        scene(f'Key Item {n:02}{extra}  /  Test inventory',f'item{n:02}','items')
    names = (base/'pairs/A1/names.txt').read_text().splitlines()
    sheets = []
    for key,h in [('A1',40),('R2',20),('R8',20)]:
        folder = (base if key=='A1' else active)/'pairs'/key
        assert names==(folder/'names.txt').read_text().splitlines()
        a = np.fromfile(folder/'names.rgb','<u2').reshape(len(names),h,144)
        grid = np.pad(a,((0,-len(names)%8),(0,0),(0,0))).reshape(-1,8,h,144)
        sheets.append(add(grid.transpose(0,2,1,3).reshape(-1,8*144)))
    assert len(scenes)==95 and len(names)==778
    page = Path(__file__).with_suffix('.html').read_text()
    out.write_text(page.replace('/*BUNDLE*/',json.dumps([scenes,names,sheets,pictures],separators=(',',':'))))
    print(len(scenes),'paired menu views,',len(names),'name samples,',len(pictures),'lossless images')


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
