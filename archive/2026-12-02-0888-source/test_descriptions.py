"""Read Type 125 back from both discs. Trace linked lists with synthetic text banks."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

from build_equipment_spacing import Sectors, Target
from build_menu_type import FNV_LOAD
from build_party_hp import resources
from description_fit import space_lines
from description_overlay import Overlay, ID
from description_records import Records, Transform, OUT
from menu_caller import read_header
from party_spacing import parse, projection, raw_offset
from section_fit import recover
from test_alphabet import run
from test_equipped import Boundary, grid
from test_menu_type import replay
from test_party_hp import GeneratedSource
from test_sections import ARCHIVES, BOXES, FONT_SIZE, INK, MAIN_SIZE, read_images

PRIOR = ('d6d46e207f854d18bcc5bd73546e6ac3efc3633eee58457b4b747348414e9cac',
         'd2fc236c725bfd8bb1c87baa5efe997f31cc9bc44116fa48bd4cee641b1d58b6')
LINES = ('Made out of mythril silver.', 'Magnify magic damage.', 'Magic defense up.')


def read(root,out,disc):
    src = next((root/Path(next(iter(ARCHIVES))).stem).glob(f'*Disc{disc}.bps'))
    head = read_header(src,disc)
    base,code,gfx = resources(src.read_bytes())
    recover(base,gfx)
    source = GeneratedSource(base.source)
    with ZipFile(root/'Chrono_Cross_0888_Type124_Both_Discs.zip') as z:
        before = z.read(f'Chrono_Cross_0888_Type124_Disc{disc}.bps')
    assert sha256(before).hexdigest()==PRIOR[disc-1]
    after = (out/f'Chrono_Cross_0888_Type125_Disc{disc}.bps').read_bytes()
    print('Disc',disc,'Type 124 to 125',sha256(after).hexdigest())
    a,b = Target(source,before),Target(source,after)
    replay(a,b)

    def unpack(target):
        s = Sectors(target)
        return s.payload(263,0,MAIN_SIZE),s.payload(279,0,FONT_SIZE),s.payload(5113,0x43c10,len(gfx))

    m,f,g = unpack(a)
    n,h,q = unpack(b)
    assert g==q and m[:FNV_LOAD]==n[:FNV_LOAD] and m[FNV_LOAD+8:]==n[FNV_LOAD+8:]
    assert space_lines(f)==h
    assert all(0x8018f7a0<=i<0x8018f870 or i in (0x8018f3d4,0x8018f3e0)
               for i in range(0x8018e208,0x8018e208+len(f),4)
               if f[i-0x8018e208:i-0x8018e204]!=h[i-0x8018e208:i-0x8018e204])
    return head,code,g,(m,f),(n,h)


def selector(head,before,after):
    total = changed = 0
    coords = product(range(10),(41,81,82,83,239,240,249,250,287,288,289),
                     (0,179,180,212,260,308,332,339,340,355,356,357,371,372,373,479),
                     (1,124,212,213))
    for mode,x,y,w in coords:
        pair = []
        for m,f in (before,after):
            p = Boundary(m,head,mode,x,y,w)
            run(f,'M',0,0,True,call=p)
            pair.append(p.args)
        dy = {356:4,372:8}.get(y,0) if mode==3 and x==288 and x+w<=500 else 0
        assert pair[0][:-1]==pair[1][:-1] and pair[0][-1]+dy==pair[1][-1],(mode,x,y,w,pair)
        changed += bool(dy)
        total += 1
    print(total,'selector comparisons,',changed,'intended changes,',total-changed,'identical')


def render(head,data,mode,commands):
    m,f = data
    p = Transform(m,head,mode,0,0,0)
    _,count,error,rows = p.prepare(f,commands)
    assert p.admitted and not error and p.output==OUT-65536
    ink = p.linked()
    assert ink=={(x+i,y+j-4) for x,y,w,h in p.rects for i in range(w) for j in range(h)}
    return ink,rows,p.draws


def description(head,code,data,mode,lines=LINES):
    m,f = data
    p = Records(m,head,mode,0,0,0)
    overlay = Overlay(code,b'',mode,0,0,0)
    origins,glyphs = overlay.trace(p,lines)
    expected = [(288,340+16*i) if mode==3 else (246,334+24*i) for i in range(3)]
    assert origins==expected
    lookup = {v:k for k,v in ID.items()}
    commands = [next(p.sprites(x,y,lookup[num])) for x,y,num in glyphs]
    assert commands==[cmd for (x,y),t in zip(origins,lines) for cmd in p.sprites(x,y,t)]
    ink,rows,draws = render(head,data,mode,commands)
    assert [r[-1] for r in rows]==list(filter(bool,lines))
    assert all(d[2:4]==(1,8) for d in draws)
    parts = []
    for (x,y),text in zip(origins,lines):
        if text:
            one,_,_ = render(head,data,mode,list(p.sprites(x,y,text)))
            parts.append(one)
    assert ink==set.union(*parts)
    return parts,[d[0] for d in draws]


def recovery(gfx,pos,quad):
    x,y,uv,pal,w,h,page = unpack_from('<hhHHBBH',gfx,pos)
    x,y = x+42,y+41
    xy = x|(y<<16)
    if quad:
        return [(0x2c808080,xy,uv|(pal<<16),xy+w,uv+w|page<<16,
                 xy+(h<<16),uv+(h<<8),xy+w+(h<<16),uv+w+(h<<8)),(0xe1000008,)]
    return [(0xe1000000|page,),(0x64808080,xy,uv|(pal<<16),w|(h<<16)),(0xe1000008,)]


def archive(root,head,g,before,after):
    path = root/list(ARCHIVES)[1]
    image, = read_images(path,['Chrono_Cross_MRES_Menu_Comparison.png'])
    with ZipFile(path) as z:
        patch = z.read(next(n for n in z.namelist() if n.endswith('Disc1.bps')))
    get = projection(patch,parse(patch)[3])
    def block(lba,n):
        return bytes(get(raw_offset(lba,i)) for i in range(n))
    parent = block(263,MAIN_SIZE),block(279,FONT_SIZE)
    assert block(937,4096)==head
    p = Records(parent[0],head,3,0,0,0)
    line = list(p.sprites(288,340,LINES[0]))
    for mode,pos,quad in product((2,3),(0x3af4,0x40d8),(False,True)):
        commands = recovery(g,pos,quad)+line
        old,new = [render(head,data,mode,commands) for data in (before,after)]
        assert old==new
        pts,_,draws = render(head,parent,mode,commands)
        assert draws[0][:4]==(60,118,0,8)
        mask = grid(pts)
        for name in (('STAMINA RECOVERY',LINES[0]) if mode==3 else ('STAMINA RECOVERY',)):
            l,t,r,b = BOXES[name]
            ref = {(x,y) for x in range(l,r) for y in range(t,b)
                   if image.getpixel((568+(2*x+1)*526//1024,151+(2*y+1)*394//448))==INK}
            assert ref=={(x,y) for x,y in mask if l<=x<r and t<=y<b}
            assert len(ref)==(306 if name=='STAMINA RECOVERY' else 444)
        assert len(draws)==(24 if mode==2 else 2)
    print('Parent archive match via linked packets, 306 recovery and 444 description pixels.')
    print('8 unchanged recovery cases. Mode 2 draws the companion line as 23 glyphs, mode 3 as one run.')


def limits(head,code,before,after):
    m,f = after
    for mode,ram in product(range(2,9),(2<<20,8<<20)):
        p = Records(m,head,mode,0,0,0)
        for n in (38,39,40):
            ok,count,error,rows = p.prepare(f,p.sprites(288,340,'i'*n),ram)
            assert (ok,count,error)==(int(n<=39),n,int(n==40))
            assert rows[0][-1]=='i'*min(n,39)
        cmd = [*p.sprites(288,364,'i'*20),*p.sprites(288,340,'i'*20)]
        assert [r[1] for r in p.prepare(f,cmd,ram)[3]]==[340,364]
    print('Modes 2..8, two supplied memory bounds. 39 characters accepted, 40 flagged, 20+20 sorted.')
    for mode in (3,4):
        p = Transform(m,head,mode,0,0,0)
        p.prepare(f,p.sprites(288,340,'i'*40))
        assert not p.admitted and not p.output and not p.draws
        q = Overlay(code,b'',mode,0,0,0)
        for control in (' ','\n','\r','\t','\xf1Z'):
            calls,glyphs = q.trace(p,('M'+control+'m','',''))
            x,y = calls[0]
            assert glyphs==[(x,y,30),(x+15,y,56)]
    print('40 i gives null transform in modes 3 and 4. Encoded CR, LF, tab and F1+byte act as a 4-unit gap.')
    for y in (356,372):
        for n in (21,22):
            commands = list(Records(m,head,3,0,0,0).sprites(288,y,'M'*n))
            a,b = [render(head,d,3,commands) for d in (before,after)]
            assert a==b and len(a[2])==1+n-20 and {d[0] for d in a[2]}=={y//2}
    print('Four overlong M cases preserve original fallback positions. Horizontal overflow still possible.')


def scaled(head,before,after):
    from compact_type import original
    from name_caller import Dynamic
    from trace_fields import fields
    words = ('ABCDEFGHIJKLM','NOPQRSTUVWXYZMM','abcdefghijklm','nopqrstuvwxyz','M'*15)
    gaps = []
    for t,s,y,batch in product(words,(6,7),(356,372),(False,True)):
        w = run(after[1],t,1,s,False)[0]
        pair = []
        for m,f in (before,after):
            p = Dynamic(m,head,3,288,y,w,batched=batch)
            ok,rects = run(f,t,0,0,True,batch,call=p)
            assert ok and len(p.draws)==1 and p.draws[0][2:4]==(1,s)
            pair.append(rects)
        dy = {356:4,372:8}[y]
        assert [(x,j+dy,a,b) for x,j,a,b in pair[0]]==pair[1]
        pos = 0
        edge = None
        for c in t:
            n = len(original(after[1],1,c))
            cells = pair[1][pos:pos+n]
            if edge is not None:
                gaps.append(min(x for x,j,a,b in cells)-edge)
            edge = max(x+a for x,j,a,b in cells)
            pos += n
        assert pos==len(pair[1])
    assert min(gaps)>=1
    print('Matched-record width probes at 6/8 and 7/8, A-Z, a-z and repeated M,',
          len(gaps),'neighbor checks, minimum clear columns',min(gaps))
    # Use the archived Equipment stat as a same-mode neighbor in a new
    # differential check. No recapture or rerun of the historical mask suite.
    from menu_caller import Caller
    cells, = [row for screen,name,_,row in fields() if (screen,name)==('Equipment','M.DEF.')]
    for c,x,y,w in cells:
        a,b = [Caller(m,head,3,x,y,w).draw(f,c) for m,f in (before,after)]
        assert a==b
    print('Neighboring M.DEF. digit output unchanged.')


def check(root,out):
    first = read(root,out,1)
    assert first==read(root,out,2)
    head,code,g,before,after = first
    print('Both discs agree on overlay, header, main, glyph helper and graphics.')
    selector(head,before,after)
    scaled(head,before,after)
    archive(root,head,g,before,after)
    limits(head,code,before,after)
    for mode in (4,3):
        a,b = [description(head,code,d,mode) for d in (before,after)]
        if mode==4:
            assert a==b and a[1]==[167,179,191]
        else:
            assert a[1]==[170,178,186] and b[1]==[170,182,194]
            for i in range(3):
                assert {(x,y+4*i) for x,y in a[0][i]}==b[0][i]
            assert sum(map(len,a[0]))-len(set.union(*a[0]))==2
            assert all(288<=x<486 and 170<=y<=202 for x,y in set.union(*b[0]))
        gaps = [min(y for x,y in t)-max(y for x,y in s)-1 for s,t in zip(b[0],b[0][1:])]
        assert gaps==[3,3]
        print('Mode',mode,a[1],'->',b[1],'clear scanlines',gaps)
    print('Three-line stress fixture, shared ink pixels 2 -> 0. Synthetic banks and ordering tables.')
    print('No clean BIN, emulator, hardware, menu return or actual 8 MB runtime test.')
    return a[0],b[0]


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    if not __debug__:
        parser.error('Assertions required')
    parser.add_argument('--proof',type=Path)
    args = parser.parse_args()
    parts = check(args.root,args.out)
    if args.proof:
        from description_proof import proof
        proof(args.root,parts,args.proof)
