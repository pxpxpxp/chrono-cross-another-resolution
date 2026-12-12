"""Compare Type 122 and 123 at the overlay, dynamic selector and packet boundaries."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

from build_equipment_spacing import Sectors, Target
from build_menu_type import FNV_LOAD
from build_party_hp import resources
from compact_type import original, single
from equipped import lift
from menu_caller import read_header
from menu_type import advance
from name_caller import Dynamic, Slots
from party_spacing import parse, projection, raw_offset
from section_fit import recover
from sprite_trace import Sprite
from test_alphabet import run
from test_menu_type import replay
from test_party_hp import GeneratedSource
from test_sections import ARCHIVES, BOXES, FONT_SIZE, INK, MAIN_SIZE, read_images

ROWS=(212,260,308,332,356)
PRIOR=('c0bb40a3cb24b0788c291a31ac92ea92fe275973294d9f4119d9ae3673f28a55',
       '2f9a48756a6a68cdb21a59f9a8e4b0d6ebef1cc60d5a863e68efdfbee5eaaeca')


def read(root,out,disc):
    path=next((root/Path(next(iter(ARCHIVES))).stem).glob(f'*Disc{disc}.bps'))
    head=read_header(path,disc)
    base,code,gfx=resources(path.read_bytes())
    recover(base,gfx)
    source=GeneratedSource(base.source)
    with ZipFile(root/'Chrono_Cross_0888_Type122_Both_Discs.zip') as z:
        prior=z.read(f'Chrono_Cross_0888_Type122_Disc{disc}.bps')
    assert sha256(prior).hexdigest()==PRIOR[disc-1]
    new=(out/f'Chrono_Cross_0888_Type123_Disc{disc}.bps').read_bytes()
    print('Disc',disc,'Type 122 to 123',sha256(new).hexdigest())
    a,b=Target(source,prior),Target(source,new)
    replay(a,b)
    def versions(t):
        s=Sectors(t)
        return s.payload(263,0,MAIN_SIZE),s.payload(279,0,FONT_SIZE),s.payload(5113,0x43c10,len(gfx))
    m,f,g=versions(a)
    n,h,q=versions(b)
    assert m[:FNV_LOAD]==n[:FNV_LOAD] and m[FNV_LOAD+8:]==n[FNV_LOAD+8:]
    assert lift(f)==h and [(i,x,y) for i,(x,y) in enumerate(zip(g,q)) if x!=y]==[(0x3de6,254,252)]
    slots=Slots(m,head,3,0,0,0).origins(code)
    assert slots==[(i,82,y,0x808080) for i,y in enumerate(ROWS)]
    assert unpack_from('<6I',code,0x801f2414-0x801d2800)==(42,196,244,292,316,340)
    print('Overlay item calls',slots)
    return head, (m,f,g), (n,h,q)


def grid(pts):
    return {(i-1,j+2) for i,j in pts}


def packet(head,data,t,slot,w=124,batch=False):
    m,f,g=data
    p=Dynamic(m,head,3,82,ROWS[slot],w,batched=batch)
    result=grid(p.draw(f,t))
    assert p.request[-1]==(w<<8|8) and p.draws[0][2]==1
    return result,p.draws[0][3]


def context(head,data):
    m,f,g=data
    fields={}
    for i,(t,pos) in enumerate((('Weapon',0x3de4),('Armor',0x3f08),('Accessories',0x4014))):
        x,y=unpack_from('<hh',g,pos)
        p=Sprite(m,head,3,42,(ROWS[i]-16+y)//2,0)
        fields[t]=grid(p.trace(f,g,pos))
        assert x==35 and min(fields[t])[0]==76
    for i,t in enumerate(('Silver Swallow','Mythril Mail')):
        fields[t],s=packet(head,data,t,i)
        assert s==8
    return fields


def reference(root,head):
    path=root/list(ARCHIVES)[1]
    image,=read_images(path,['Chrono_Cross_MRES_Menu_Comparison.png'])
    with ZipFile(path) as z:
        b=z.read(next(p for p in z.namelist() if p.endswith('Disc1.bps')))
    get=projection(b,parse(b)[3])
    def block(lba,n):
        return bytes(get(raw_offset(lba,i)) for i in range(n))
    assert block(937,4096)==head
    data=(block(263,MAIN_SIZE),block(279,FONT_SIZE),None)
    def pixel(i,j):
        return image.getpixel((568+(2*i+1)*526//1024,151+(2*j+1)*394//448))
    masks={}
    for key in ('Weapon','Armor','Accessories','Silver Swallow','Mythril Mail'):
        l,t,r,bottom=BOXES[key]
        masks[key]={(i,j) for i in range(l,r) for j in range(t,bottom) if pixel(i,j)==INK}
    for i,t in enumerate(('Silver Swallow','Mythril Mail')):
        pts,s=packet(head,data,t,i)
        assert s==8 and pts==masks[t]
        print(t,len(pts),'parent pixels matched through dynamic selector')
    return pixel,masks


class Boundary(Dynamic):
    stops=(0x8018f694,)


def controls(head,before,after):
    count=hit=0
    for mode in range(9):
        for x in (41,81,82,83,239,240,249,250,288):
            for y in sorted({0,1,179,180,339,340,479}|{v+d for v in ROWS for d in (-2,-1,0,1,2)}):
                pair=[]
                for m,f,_ in (before,after):
                    p=Boundary(m,head,mode,x,y,124)
                    run(f,'Test',0,0,True,call=p)
                    pair.append(p.args)
                delta=2 if mode==3 and x==82 and y in ROWS else 0
                assert pair[0][:-1]==pair[1][:-1] and pair[0][-1]==y//2 and pair[1][-1]==y//2-delta
                count+=1
                hit+=bool(delta)
    print(count,'selector comparisons,',hit,'intended shifts,',count-hit,'unchanged')


def clearance(head,before,after):
    a,b=context(head,before),context(head,after)
    assert {(x,y-1) for x,y in a['Weapon']}==b['Weapon']
    for name in ('Armor','Accessories'):
        assert a[name]==b[name]
    for name,rule in [('Silver Swallow',116),('Mythril Mail',140)]:
        print(name,'pixels on rule',*(sum(j==rule for i,j in s[name]) for s in (a,b)),
              'blank rows',*(rule-max(j for i,j in s[name])-1 for s in (a,b)))
    assert sum(j==140 for i,j in a['Mythril Mail'])==4
    assert sum(j==140 for i,j in b["Mythril Mail"])==0
    # Compare both packet encodings at three budgets per string.
    cases=0
    counts={6:0,7:0,8:0}
    for slot,y in enumerate(ROWS):
        rule=y//2+10
        hdr=b[('Weapon','Armor','Accessories')[min(slot,2)]]
        for t in ('Silver Swallow','Mythril Mail','Power Glove','Mythril M','gypjqMM','MMMMMMMMMM'):
            size=advance(single(before[1],6),1,t)
            for scale in (6,7,8):
                w=size*scale//8-1
                for batch in (False,True):
                    old,s=packet(head,before,t,slot,w,batch)
                    new,u=packet(head,after,t,slot,w,batch)
                    expected=8 if scale==7 and t in ('Power Glove','gypjqMM') else scale
                    assert s==u==expected,(t,scale,s)
                    counts[s]+=1
                    assert {(i,j-2) for i,j in old}==new
                    assert max(j for i,j in new)<=rule-2
                    assert min(j for i,j in new)>=max(j for i,j in hdr)+2
                    cases+=1
    assert counts=={6:60,7:40,8:80}
    print(cases,'paired draws by final scale',counts,'no ink lost')
    for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789':
        assert all(y>=4 and y+h<=13 for x,z,y,h in original(after[1],1,c))
    for slot,y in enumerate(ROWS):
        top,bottom=y//2,y//2+8
        prior=max(j for i,j in b[('Weapon','Armor','Accessories')[slot]]) if slot<3 else top-2
        print('Slot',slot+1,'alphanumeric Y envelope',top,bottom,'clear above',top-prior-1,'below',y//2+10-bottom-1)
        assert top>=prior+2
    return a,b


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Assertions required')
    data=read(args.inputs,args.output,1)
    assert data==read(args.inputs,args.output,2)
    reference(args.inputs,data[0])
    controls(*data)
    clearance(*data)
    print('Both discs agree. Synthetic record inputs. No runtime test.')
