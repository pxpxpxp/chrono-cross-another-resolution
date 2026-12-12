"""Differential checks for the Type 126 packet selector, fallback and punctuation."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path

from description_records import Records, Transform
from menu_caller import Caller
from test_origins import read, submit, draw, BY_ID
from test_descriptions import LINES
from trace_fields import fields


def packet_controls(old,new):
    cases = changes = 0
    for mode,y,ch,quad,variant in product(range(10),(60,339,340,352,364,365,388),
                                          ('M','%'),(False,True),range(5)):
        p = Records(old[0],old[2],mode,0,0,0)
        cmd,xy,uv,wh = next(p.sprites(372,y,ch))
        if variant==1:
            wh += 1
        if variant==2:
            uv ^= 1<<16
        page = 10 if mode==6 else 8
        if variant==3:
            page ^= 1
        w,h = wh&65535,wh>>16
        if quad:
            u = uv&65535
            pkt = (0x2c808080,xy,uv,xy+w,u+w|(page<<16),
                   xy+(h<<16),u+(h<<8),xy+w+(h<<16),u+w+(h<<8))
        else:
            pkt = (cmd,xy,uv,wh)
        if variant==4:
            pkt = pkt[:-1]
        commands = [(0xe1000000|page,),pkt]
        results = [Records(m,head,mode,0,0,0).prepare(f,commands) for m,f,head,_ in (old,new)]
        if mode==3 and ch=='%' and 340<=y<=364 and variant==0:
            assert results[0][:3]==(0,0,1) and results[1][:3]==(1,1,0)
            assert results[1][3][0][-1]=='%'
            changes += 1
        else:
            assert results[0]==results[1],(mode,y,ch,quad,variant,results)
        cases += 1
    print(cases,'sprite and quad comparisons,',changes,'new percent admissions,',
          cases-changes,'unchanged including malformed inputs')


def mixed(old,new):
    for last in (' Magic defense up.','M'*21):
        for data,expect in ((old,186),(new,194)):
            m,f,h,code = data
            from description_overlay import Overlay
            p = Transform(m,h,3,0,0,0)
            q = Overlay(code,b'',3,0,0,0)
            _,gt = q.trace(p,(*LINES[:2],last))
            _,_,draws = draw(p,f,gt)
            assert [d[0] for d in draws]==[170,182]+[expect]*(1+(last[0]=='M'))
        print('Synthetic',repr(last),'final Y 186 -> 194, step 4 -> 12')
    for mode in (3,4):
        p = Transform(new[0],new[2],mode,0,0,0)
        p.prepare(new[1],p.sprites(288,340,'i'*40))
        assert not p.admitted and not p.output
    print('40 consecutive i still exceed record capacity in modes 3 and 4')


def neighbors(old,new,graphics):
    from test_controller import PREFIX, sample
    calls = 0
    for screen,name,_,cells in fields():
        if not name.startswith('HP') and name!='M.DEF.':
            continue
        for c,x,y,w in cells:
            mode = 3 if screen=='Equipment' else 0
            x -= 2 if mode==0 else 0
            masks = [Caller(m,h,mode,x,y,w).draw(f,c) for m,f,h,_ in (old,new)]
            assert masks[0]==masks[1]
            calls += 1
    print(calls,'unchanged HP and M.DEF. digit calls')
    for width,quad in product(range(4,9),(False,True)):
        masks = [sample(h,(m,f,graphics),PREFIX,width,quad=quad)[1] for m,f,h,_ in (old,new)]
        assert masks[0] and masks[0]==masks[1]
    print('10 Controller analog prefix masks unchanged at natural fit')


def context(data,banks,graphics):
    """Ensure the new percent admissions coexist with left panel text and recovery."""
    from test_descriptions import recovery
    for slot,quad in product((206,215,218,220),(False,True)):
        p,_,gt,_ = submit(data,3,banks[3],slot)
        expected,_,_ = draw(p,data[1],gt)
        partner = recovery(graphics,0x40d8 if quad else 0x3af4,quad)
        partner += list(p.sprites(82,356,'Magic Ring'))
        p.prepare(data[1],partner)
        left = p.linked()
        assert max(left)[0]<240 and min(expected)[0]>=288
        commands = [next(p.sprites(x,y,BY_ID[n])) for x,y,n in gt]
        for packets in (partner+commands,commands+partner):
            p.prepare(data[1],packets)
            assert p.admitted and p.linked()==left|expected
    print('16 paired recovery, accessory and percentage draws preserved both panels')


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    if not __debug__:
        cli.error('Assertions required')
    args = cli.parse_args()
    from build_party_hp import resources
    _,_,graphics = resources(next(args.root.glob('*Lighter*/*Disc1.bps')).read_bytes())
    banks,base,old,new = read(args.root,args.out,1)
    packet_controls(old,new)
    mixed(old,new)
    neighbors(old,new,graphics)
    context(new,banks,graphics)
