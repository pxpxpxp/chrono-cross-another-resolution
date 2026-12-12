"""Exercise private cached descriptions with the decoded overlays of both US discs."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from struct import unpack_from
from concurrent.futures import ProcessPoolExecutor

from cached_text import BANKS, BY_ID, Indexed, extract
from description_fit import space_lines
from description_records import Transform, OUT
from party_spacing import parse, projection, raw_offset, decoded_overlay
from status_spacing import MAIN_SIZE, FONT_SIZE
from compact_type import original
from test_alphabet import run

OLD = ('150486dd7221d9514d6889134a319d91e0ee66a18368285d5971b2cc06d4c927',
       '9f3e4fc5497806adc8b72a8ec9fafc3eb5d4d8ddb74b59e50292adc3225933de')
HELPER = ('d6d46e207f854d18bcc5bd73546e6ac3efc3633eee58457b4b747348414e9cac',
          'd2fc236c725bfd8bb1c87baa5efe997f31cc9bc44116fa48bd4cee641b1d58b6')


def modules(data):
    read = projection(data,parse(data)[3])
    def block(lba,n,offset=0):
        return bytes(read(raw_offset(lba,i+offset)) for i in range(n))
    overlays = []
    for i in (6184,6188):
        a,b = unpack_from('<II',block(24,8,i*4))
        a,b = a&0x7fffff,b&0x7fffff
        overlays.append(decoded_overlay(block(a,(b-a)*2048-4096,4096),145320,True)[0])
    assert overlays[0]==overlays[1]
    assert block(980,2048)==block(5161,2048)==overlays[0][41*2048:42*2048]
    return block(263,MAIN_SIZE),block(279,FONT_SIZE),block(937,4096),overlays[0]


def read(root,out,disc):
    def prior(v,digests):
        with ZipFile(root/f'Chrono_Cross_0888_Type{v}_Both_Discs.zip') as z:
            data = z.read(f'Chrono_Cross_0888_Type{v}_Disc{disc}.bps')
        assert sha256(data).hexdigest()==digests[disc-1]
        return data
    base = prior(124,HELPER)
    old = prior(125,OLD)
    new = (out/f'Chrono_Cross_0888_Type126_Disc{disc}.bps').read_bytes()
    print('Disc',disc,sha256(new).hexdigest(),flush=True)
    banks = extract(new)
    assert banks==extract(old)
    a,b,c = modules(base),modules(old),modules(new)
    assert all(0xd738<=i<0xd7ac or 0xd9b0<=i<0xd9b8 for i,(x,y) in enumerate(zip(a[0],c[0]),0xa200) if x!=y)
    assert a[2]==b[2]==c[2] and space_lines(a[1])==b[1]
    assert [(i,x,y) for i,(x,y) in enumerate(zip(a[1],c[1])) if x!=y]==[
        (0x49d7,170,186),(0x49e3,85,101)]
    assert all(i in (0x14828,0x1484c) or 0x22664<=i<0x2266c
               for i,(x,y) in enumerate(zip(a[3],c[3])) if x!=y)
    assert [(i,x,y) for i,(x,y) in enumerate(zip(a[3],c[3])) if x!=y and i<0x22664]==[
        (0x14828,100,108),(0x1484c,116,132)]
    return banks,a,b,c


def submit(data,mode,bank,slot):
    m,f,h,code = data
    p = Transform(m,h,mode,0,0,0)
    q = Indexed(code,b'',mode,0,0,0)
    lines,gt = q.slot_calls(p,bank,slot)
    return p,lines,gt,q.calls


def draw(p,f,gt):
    commands = [next(p.sprites(x,y,BY_ID[n])) for x,y,n in gt]
    _,count,error,rows = p.prepare(f,commands)
    assert not error and p.admitted and p.output==OUT-65536
    ink = p.linked()
    assert ink=={(x+i,y+j-4) for x,y,w,h in p.rects for i in range(w) for j in range(h)}
    return ink,rows,p.draws


def init(context):
    global dataset
    dataset = context


def inspect(key):
    mode,slot = key
    banks,a,b,c = dataset
    p,lines,gt,calls = submit(c,mode,banks[mode],slot)
    if not slot:
        return 'zero',0,0,0
    assert calls==([(288,340),(288,364),(288,388)] if mode==3 else [(246,334),(246,358),(246,382)])
    metrics = (sum(bool(t.strip()) for t in lines),len(gt),max(map(len,lines)))
    if not gt:
        return 'blank',*metrics
    if any(n not in BY_ID for x,y,n in gt):
        return 'special',*metrics
    try:
        ink,rows,draws = draw(p,c[1],gt)
        old,_,gt0,_ = submit(b,mode,banks[mode],slot)
        rejected = any(n==74 for x,y,n in gt)
        if rejected:
            cmds = [next(old.sprites(x,y,BY_ID[n])) for x,y,n in gt0]
            assert old.prepare(b[1],cmds)[2]==1 and not old.admitted and not old.output
        else:
            previous,_,_ = draw(old,b[1],gt0)
            assert ink==previous
        xys = [(x,y) for x,y in calls if any(v==y for u,v,n in gt)]
        text = [''.join(BY_ID[num] for u,v,num in gt if v==y) for x,y in xys]
        assert [row[-1].replace(' ','') for row in rows]==text
        assert [d[0] for d in draws]==[y//2 for x,y in xys]
        parts = [{(u,v) for u,v in ink if y//2<=v<y//2+12} for x,y in xys]
        assert all(parts) and set.union(*parts)==ink
        gaps = [min(y for x,y in r)-max(y for x,y in l)-1 for l,r in zip(parts,parts[1:])]
        assert min(gaps,default=99)>=3
        assert all(d[3]==8 for d in draws)
        assert max(ink)[0] < (486 if mode==3 else 501)
        shared = 0
        if mode==3 and not rejected and len(parts)>1:
            baseline,_,gt1,_ = submit(a,mode,banks[mode],slot)
            orig,_,_ = draw(baseline,a[1],gt1)
            shifted = [{(x,y-4*((sy-340)//24)) for x,y in part}
                       for part,(_,sy) in zip(parts,xys)]
            assert set.union(*shifted)==orig
            shared = sum(map(len,parts))-len(orig)
        distances = []
        former = []
        for row in rows:
            for scale in (6,7):
                for font,ledger in ((c[1],distances),(a[1],former)):
                    measure(font,row[-1],scale,ledger)
        assert min(distances,default=99)>=1
        return ('linked',*metrics,min(gaps,default=99),max(ink)[0],rejected,shared,
                len(distances),min(distances,default=99),sum(x<=0 for x in former))
    except AssertionError as e:
        raise AssertionError((key,p.draws,old.draws if 'old' in locals() else None,p.output,str(e))) from e


def measure(font,text,scale,ledger):
    width,rects = run(font,text,1,scale,True)
    assert width==run(font,text,1,scale,False)[0]
    pos = 0
    edge = None
    for ch in text:
        n = len(original(font,1,ch))
        cells = rects[pos:pos+n]
        pos += n
        if not cells:
            assert ch==' '
            continue
        if edge is not None:
            ledger.append(min(v[0] for v in cells)-edge)
        edge = max(x+w for x,y,w,h in cells)
    assert pos==len(rects)


def sweep(data):
    keys = [(m,i) for m,(_,_,_,count,_) in BANKS.items() for i in range(count)]
    with ProcessPoolExecutor(5,initializer=init,initargs=(data,)) as pool:
        report = dict(zip(keys,pool.map(inspect,keys,chunksize=3)))
    for mode in BANKS:
        results = {s:t for (m,s),t in report.items() if m==mode}
        print(mode,Counter(t[0] for t in results.values()))
        linked = {s:t for s,t in results.items() if t[0]=='linked'}
        print('Nonblank strings',sum(t[1] for t in results.values()),'glyphs',sum(t[2] for t in results.values()),
              'max raw length',max(t[3] for t in results.values()))
        print('Linked strings',sum(t[1] for t in linked.values()),'minimum gap',min(t[4] for t in linked.values()),
              'max X',max(t[5] for t in linked.values()),'all 8/8')
        print('Previously rejected', [s for s,t in linked.items() if t[6]])
        print('Type 124 shared pixel counts',[(s,t[7]) for s,t in linked.items() if t[7]])
        print('6/8 + 7/8 forced adjacency checks',sum(t[8] for t in linked.values()),
              'minimum gap',min(t[9] for t in linked.values()))
        print('Former zero-gap pairs',sum(t[10] for t in linked.values()),
              'Type 124 slots with shared ink',sum(t[7]>0 for t in linked.values()))
        print('Special slots', [s for s,t in results.items() if t[0]=='special'])
    return report


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    if not __debug__:
        cli.error('Assertions required')
    args = cli.parse_args()
    data = read(args.root,args.out,1)
    assert data==read(args.root,args.out,2)
    print('Both discs agree on cached text, dispatch and decoded modules.')
    sweep(data)
