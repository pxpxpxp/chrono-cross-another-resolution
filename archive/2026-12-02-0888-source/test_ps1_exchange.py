"""Register Tele-Porter on the two historical Beetle PSX panes. Never infer a current run."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import subprocess,sys

import numpy as np
from ps1_r7_compare import table
from ps1_trials import VIDEO
from ps1_tracking_pixels import pair_gap
from ps1_party import Headers, Target, source_sector, SECTOR_SIZE, PAYLOAD
from verify_r6 import DISCS, check_sectors
from test_ps1_party_disc import DIGEST,STEM,graphics

# Manually identified windows. Coordinates are in the 640-column archival
# presentation and the 216 vertically distinct bands. The titles are bounded
# by their breaks in the rules. Exclude neighboring portraits and border ink.
BOXES = {
    'Status':(60,10,125,21),'Member':(330,10,412,21),'Party':(60,148,195,159),
    'name':(55,26,240,42),'HP':(55,44,109,57),'current':(110,44,163,57),
    'slash':(163,44,185,57),'maximum':(185,44,240,57),
    'INNATE':(55,93,139,105),'prompt1':(32,118,307,131),'prompt2':(32,131,307,145)
}
for index,(a,b) in enumerate((('STR','ACC'),('RES','AGL'),('MAG','M.RES'))):
    y = 57+12*index
    for name,l,r in ((a,55,126),(a+'_value',126,160),(b,160,230),(b+'_value',230,266)):
        BOXES[name] = (l,y,r,y+12)
SHOTS = [(166,'Serge',0),(168,'Kid',0),(169.45,'Serge',1),(169.875,'Kid',1),(171,'Norris',1)]


def grids(video,time):
    raw = subprocess.check_output(['ffmpeg','-v','error','-ss',str(time),'-i',str(video),
                                   '-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
    rgb = np.frombuffer(raw,np.uint8).reshape(600,1320,3)
    for x in (12,668):
        plane = rgb[83:563,x:x+640].mean(2)
        # Locate repeated lines independently before measuring a single row.
        changes = np.abs(np.diff(plane,axis=0)).mean(1)
        edges = np.r_[0,np.flatnonzero(changes>5)+1,480]
        assert np.array_equal(edges,np.rint(np.arange(217)*480/216))
        yield plane[((np.arange(216)+.5)*480/216).astype(int)]


def roster_sector(p,gfx,disc,clean):
    # The long and short lower walls sit in block 13 of the graphics table.
    # SourceCopy supplies the entire raw body, so a cache match is an inference.
    base = 1081*SECTOR_SIZE
    src = 1069*SECTOR_SIZE
    pieces = [(pos-base,n,k,ref) for pos,n,k,ref,*_ in Target(Headers(p),p).commands
              if pos<base+SECTOR_SIZE and pos+n>base]
    assert pieces==[(0,16,0,base),(16,2336,2,src+16)]
    guess = source_sector(gfx[13*PAYLOAD:14*PAYLOAD],[])[16:]
    print('US',disc,'1069 -> 1081 inferred body SHA-256',sha256(guess).hexdigest())
    if clean:
        with clean.open('rb') as f:
            digest = sha256()
            for block in iter(lambda:f.read(1<<20),b''):
                digest.update(block)
            if digest.hexdigest()!=DISCS[disc][0]:
                raise ValueError(f'Wrong US clean input for Disc {disc}')
            check_sectors(f)
            f.seek(src+16)
            if f.read(2336)!=guess:
                raise ValueError('Direct roster source does not match the staged copy')
        print('Verified clean US',disc,'sectors 934, 935 and 1069')


def check_lists(folder,clean):
    for d in (1,2):
        p = (folder/STEM.format(9,d)).read_bytes()
        assert sha256(p).hexdigest()==DIGEST[d]
        gfx = graphics(p)
        roster_sector(p,gfx,d,clean[d-1] if clean else None)
        g = gfx[0x3090:0x8d34]
        n, = unpack_from('<H',g,2)
        assert n==186
        skips,labels = [],{}
        for j in range(1,n+1):
            pos, = unpack_from('<H',g,10+j*2)
            if not pos:
                skips.append(j)
                continue
            count, = unpack_from('<I',g,pos)
            assert 0<count and pos+4+12*count<=len(g)
            for i in range(count):
                x,y,uv,pal,w,h,page = unpack_from('<hhHHBBH',g,pos+4+12*i)
                if (uv,pal,w,h,page&511)==(0x7397,0x1832,39,10,12):
                    labels[j]=(x,y)
        assert skips==[108,109,113,114] and labels=={k:(113,63) for k in (7,47,52)}
        print('US',d,'active directory entries',n-len(skips),'R9 M.RES. records',labels)


def measure(video,out):
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    items,spacing = [],[]
    for t,actor,prompt in SHOTS:
        original,prior = grids(video,t)
        for field,(x,y,r,b) in BOXES.items():
            def mask(plane):
                return plane[y:b,x:r]>=112
            m,k = mask(original),mask(prior)
            def fit(dx,dy):
                q = prior[y+dy:b+dy,x+dx:r+dx]>=112
                return 2*int((m&q).sum())/(int(m.sum())+int(q.sum()))
            best,_,dx,dy = max((fit(i,j),-abs(i)-abs(j),i,j)
                               for i in range(-2,3) for j in range(-1,2))
            def bounds(a):
                v,u = np.where(a)
                return int(u.min()+x),int(v.min()+y),int(u.max()+1+x),int(v.max()+1+y)
            a,c = bounds(m),bounds(k)
            items.append((t,actor,prompt,field,*a,*c,a[1]+12,a[3]+12,
                          round(fit(0,0),4),round(best,4),dx,dy))
        # Compare the empty columns on shared scanlines separately from
        # the space between the outer boxes. For the prompts transpose both.
        for version,plane in [('stock',original),('old999e',prior)]:
            def cell(key,vertical):
                x,y,r,b = BOXES[key]
                m = plane[y:b,x:r]
                return (y,x,m.T) if vertical else (x,y,m)
            for line in [('HP','current','slash','maximum'),('STR','STR_value','ACC','ACC_value'),
                         ('RES','RES_value','AGL','AGL_value'),('MAG','MAG_value','M.RES','M.RES_value'),
                         ('prompt1','prompt2')]:
                vertical = line[0]=='prompt1'
                for left,right in zip(line,line[1:]):
                    a,c = cell(left,vertical),cell(right,vertical)
                    gap = pair_gap(a,c,112)
                    box = c[0]+int(np.where(c[2]>=112)[1].min())-a[0]-int(np.where(a[2]>=112)[1].max())-1
                    assert gap>=box>=1
                    spacing.append((t,actor,version,left,right,'y' if vertical else 'x',box,gap))
    assert len(spacing)==130
    print('Archived HP slash gaps',[(r[1],r[3],r[-2:]) for r in spacing
          if r[2]=='stock' and 'slash' in r[3:5]])
    table(out/'ps1-r9-exchange-gaps.csv','time actor pane first second axis bounds ink',spacing)
    print('Tele-Porter',len(items),'comparisons, minimum Dice',min(i[14] for i in items),
          'shifted optima',[(i[:4],i[-2:]) for i in items if i[-2:]!=(0,0)])
    print('Historical ink boxes differing by threshold',sum(i[4:8]!=i[8:12] for i in items))
    assert len(items)==115 and min(i[14] for i in items)>.96
    assert all(i[-2:]==(0,0) for i in items)
    table(out/'ps1-r9-exchange.csv','time actor prompt field stock_x stock_y stock_end stock_bottom '
          'old999e_x old999e_y old999e_end old999e_bottom centered_y centered_bottom dice best dx dy',items)


if __name__=='__main__':
    folder,video,out,*clean = map(Path,sys.argv[1:])
    if len(clean) not in (0,2):
        sys.exit('Supply both clean US discs in order or neither')
    out.mkdir(exist_ok=True)
    check_lists(folder,clean)
    measure(video,out)
