"""Find the combined list and description limit using generated names."""
from argparse import ArgumentParser
from pathlib import Path
from cached_text import CHARS
from description_records import Transform
from native_items import FullPage, Inventory
from test_native_items import read


def capacity(data,gfx,bank):
    inv = Inventory(data[3],b'',4,0,0,0)
    for bits in [0,2**64-1,0x5555555555555555,0xaaaaaaaaaaaaaaaa]+[1<<i for i in range(64)]:
        want = [n+1 for n in range(64) if bits>>n&1]
        assert inv.entries(bits)==want+[0]*max(0,15-len(want))
    print('68 injected inventory masks. Slots 54-60 can reach the list when their flags are set.')
    p = FullPage(data[3],b'',4,0,0,0)
    p.slots = inv.entries(((1<<15)-1)<<36)
    p.row = 14
    p.label = bytes(32+CHARS[c] for c in 'M'+'i'*17)
    cmds,_ = p.trace(gfx,bank,51)
    assert len(p.name_packets)==270 and len(cmds)==60
    result = []
    for count in (225,255,260,261,270):
        names = [w for i,w in enumerate(p.name_packets) if i%18<count//15+int(i//18<count%15)]
        assert len(names)==count
        q = Transform(data[0],data[2],4,0,0,0)
        _,n,error,rows = q.prepare(data[1],names+cmds)
        assert n==min(count+60,320)
        print('Synthetic names',count,'plus description 60, recorded',n,'error',error)
        if count>260:
            assert error and not q.output and not rows
            result.append(None)
            continue
        assert not error and q.admitted and len(rows)==18 and len(q.draws)==18
        ink = q.linked()
        assert all(75<=x<238 or 246<=x<491 for x,y in ink)
        assert sum(row[-1].startswith('M') for row in rows)==15
        result.append(ink)
    return result


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    if not __debug__:
        cli.error('Assertions required')
    args = cli.parse_args()
    data = read(args.root,args.out,1)
    assert data==read(args.root,args.out,2)
    a,b,gfx,bank = data
    old,new = [capacity(d,gfx,bank) for d in (a,b)]
    for i,j in zip(old,new):
        if i is not None:
            assert {(x+38 if x>=238 and 167<=y<179 else x,y) for x,y in i}==j
        else:
            assert j is None
    print('Both versions admit 320 and reject 321 in this fixture. Only the heading moved.')
    print('No claim about naturally attainable names, inventory flags or live runtime.')
