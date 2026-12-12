"""Determine the first admitted single-line budget in the role-0 width caller."""
from argparse import ArgumentParser
from pathlib import Path

from compact_type import original
from menu_caller import Caller, read_header
from menu_text_metrics import cstring, modules
from row_fit import candidate, row_main
from test_alphabet import run


def boundaries(main,font,head,mode,t):
    packets=sum(len(original(font,0,c)) for c in t)

    def draw(text,w):
        p=Caller(main,head,mode,100,96,w)
        ok,rects=run(font,text,0,0,True,call=p)
        if not ok:
            assert not rects and not p.draws
            return 0
        assert text==t and len(p.draws)==1 and len(rects)==packets
        y,budget,role,scale,_=p.draws[0]
        assert role==0 and all(y<=j<y+14 for i,j,a,b in rects)
        assert min(i for i,j,a,b in rects)>=100-(budget-w)
        assert max(i+a for i,j,a,b in rects)<=100+w
        return scale

    cuts=[]
    for s in (6,7,8):
        lo,hi=0,320
        while hi-lo>1:
            mid=(lo+hi)//2
            if draw(t,mid)>=s:
                hi=mid
            else:
                lo=mid
        assert draw(t,lo)<s<=draw(t,hi)
        cuts.append(hi)
    # LF is a probe, not an assertion about the game's text encoding.
    assert draw(t.replace(' ','\n',1),320)==0
    print(t, 'first widths at 6/8, 7/8 or larger, 8/8', *cuts, 'runs',packets)


def check(path):
    m,f=modules(path,1)
    head=read_header(path,1)
    font=candidate(m,f)
    main=row_main(m)
    for mode,text in ((4,cstring(m,0x3aaf)), (1,cstring(m,0x3a0c)),
                      (2,cstring(m,0x3a24)), (3,cstring(m,0x3a48)),
                      (5,cstring(font,0x5c20)), (5,cstring(font,0x5d44)),
                      (5,cstring(m,0x3b46)), (3,'Made out of mythril silver.')):
        boundaries(main,font,head,mode,text)
    print('All 8 LF probes declined without partial draws. Upstream wrapping is untested.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('disc1',type=Path)
    if not __debug__:
        parser.error('Assertions required')
    check(parser.parse_args().disc1)
