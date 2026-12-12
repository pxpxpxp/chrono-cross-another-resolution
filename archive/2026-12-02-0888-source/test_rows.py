"""Trace Type 121 through the actual .888 fit loop with synthetic inputs."""
from functools import cache
from itertools import product
from string import digits

from menu_caller import Caller, read_header
from optical import candidate
from row_fit import row_font
from test_optical import verify


def bounds(points):
    xs,ys=zip(*points)
    return min(xs),max(xs),min(ys),max(ys)


def exercise(before,after,header):
    @cache
    def draw(version,mode,x,y,width,text,batch,controller=2):
        main,font=(before,after)[version]
        p=Caller(main,header,mode,x,y,width,batched=batch,controller=controller,
                 begin=0x80193894 if mode==6 and y==122 else 0x801909c8)
        return p.draw(font,text),tuple(p.draws)

    def unchanged(*args):
        a=draw(0,*args)
        b=draw(1,*args)
        assert a==b,args
        return b

    tested=0
    for x,y,batch,controller in product(range(414,421),(159,183),(False,True),(2,3)):
        for version in (0,1):
            ink,fields=draw(version,5,x,y,45,'button',batch,controller)
            assert len(fields)==2
            left=bounds({p for p in ink if p[0]<430})
            right=bounds({p for p in ink if p[0]>=430})
            assert right==(430,464,y,y+6)
            if version:
                assert left==((386 if y==159 else 382),424,y+2,y+6)
                assert right[0]-left[1]-1==5
            else:
                assert left==((385 if y==159 else 383),(423 if y==159 else 425),y+6,y+10)
        tested+=1
    print(tested,'Controller cases. End X=424, gap=5, baseline offset=0')
    rejects=0
    for batch in (False,True):
        for x,y,mode,state,t in ((413,159,5,2,'button'),(421,183,5,2,'button'),
                                 (417,158,5,2,'button'),(417,184,5,2,'button'),
                                 (417,159,4,2,'button'),(417,183,5,0,'button'),
                                 (417,159,5,4,'button'),(417,159,5,2,'Button'),
                                 (417,183,5,2,'buttons')):
            _,fields=unchanged(mode,x,y,45,t,batch,state)
            assert len(fields)==1
            rejects+=1
    print(rejects,'Controller near misses unchanged')
    count=0
    for x,t,batch in product(range(176,200),digits,(False,True)):
        slot=(x-176)//8
        for w in (7,8,9):
            prior,_=draw(0,3,x,84,w,t,batch)
            revised,fields=draw(1,3,x,84,w,t,batch)
            assert fields==((84,w,0,10,w),)
            assert bounds(prior)[1]==(192,200,207)[slot]
            assert bounds(revised)[1]==191+8*slot
            assert revised=={(i-int(slot<2),j) for i,j in prior}
            unchanged(3,x,60,w,t,batch)
            count+=1
    print(count,'M.DEF. cell traces, same number of recovery row controls unchanged')
    for mode,x,y,t in ((3,175,84,'2'),(3,200,84,'2'),(3,184,83,'2'),
                      (3,184,85,'2'),(2,184,84,'2'),(3,184,84,'G'),(3,184,84,'21')):
        unchanged(mode,x,y,20,t,False)
    failures=[0,0]
    for version in (0,1):
        for n in range(1000):
            items=[bounds(draw(version,3,200-8*len(str(n))+i*8,84,8,c,False)[0])
                   for i,c in enumerate(str(n))]
            assert items[-1][1]==207
            failures[version]+=any(a[1]+1>=b[0] for a,b in zip(items,items[1:]))
    assert failures==[891,0],failures
    print('0..999 reconstructed from traced cells. Without a blank column:',failures)
    for batch in (False,True):
        for x,y in ((135,159),(150,177),(143,165)):
            pts,fields=unchanged(6,x,y,196,'PLEASE SELECT A BLOCK...',batch)
            assert fields==((y+1,196,1,8,196),) and bounds(pts)==(149,300,y+1,y+7)
        for mode,x0,y in ((0,148,191),(1,148,191),(6,469,122)):
            for i,offset in enumerate((6,14,22,30,34,42,50,54,62)):
                for t in ((':' if mode==6 else '.') if i in (3,6) else digits):
                    x=x0+i*8
                    yy=y
                    if mode!=6 and i in (3,6):
                        x+=1
                        yy+=1
                    pts,fields=unchanged(mode,x,yy,8,t,batch)
                    assert fields[0][2:4]==(1,8), (t,x,yy,fields)
                    assert bounds(pts)[0]==x0+offset+2*(t=='1'),(t,x,yy,fields,bounds(pts))
        for c in digits:
            for w in (7,8,9,10):
                pts,fields=unchanged(0,289,46,w,c,batch)
                if c!='1':
                    assert fields[0][3]==w+3
                    assert bounds(pts)[1]-289+1==(7,7,9,9)[w-7]
    print('Memory-card prompt, both timer routes and isolated digit scales unchanged')


def verify_rows(path,disc,oldmain,old,main,font,code,gfx):
    parent=candidate(oldmain,old,112)
    verify(oldmain,old,font,code,gfx,expected=row_font(parent))
    exercise((oldmain,parent),(main,font),read_header(path,disc))
