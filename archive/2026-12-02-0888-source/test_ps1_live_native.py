"""Check private GPU captures from the title, name, field and transition replays."""
from pathlib import Path
import sys
import numpy as np
import test_ps1_font_trace as font
import test_ps1_transitions as trans


def prompts(stock, out):
    font.root=stock
    ref={key:[font.half(c) for c in font.quads(font.frames("A1-"+key)[0],0x2c3c)]
         for key in ("selector","second","empty1","empty2")}
    digest=font.page("A1-selector",15)
    font.root=out
    for prefix in ("H1","H2","H8","H9"):
        choice=prefix+"-choice"
        assert all(not font.white(cmds) for cmds in font.frames(choice,False))
        assert (out/(choice+".raw")).read_bytes()==(stock/"F1-choice.raw").read_bytes()
        for screen,expected in ref.items():
            tag=prefix+"-"+screen
            assert font.page(tag,15)==digest and len(expected)==(35 if "empty" in tag else 59)
            for cmds in font.frames(tag):
                assert not font.white(cmds) and font.quads(cmds,0x2c3c)==expected
        a=font.pixels(prefix+"-selector")
        bright=((a[176:186]>>5)&63)>=40
        assert np.nonzero(bright[:,146:429])[1].max()+146==426
        assert np.nonzero(bright[:,429:443])[1].min()+429==430
    print("US 1 and 2 / 2 and experimental 8 MiB. Title strips, both slots, both empty prompts.")
    print("59/35 glyphs with original X and UV, halved Y edges, 3 blank columns before dots.")


def card(stock, out):
    prompts(stock,out)
    for tag in 'party status kid gear elements allocate items customize controller load gamecard'.split():
        cmds=font.frames("H1-"+tag)
        assert all(not font.white(c) for c in cmds)
        if tag in ("items","allocate","customize","controller","load","gamecard"):
            assert (out/("H1-"+tag+".raw")).read_bytes()==(stock/("F1-"+tag+".raw")).read_bytes(),tag
    print("11 Disc 1 in-game views x 15 samples each at 2 MiB without the white-run signature.")


def name(stock,out,mb):
    tag=f'F{mb}-name'
    font.root=stock
    grid=[]
    vram=np.fromfile(stock/'A2-name.vrm','<u2').reshape(512,1024)
    for c in font.frames('A2-name')[0]:
        if c[0]>>24!=0x7c or c[2]>>16!=0x3231:
            continue
        x,y=c[1]&65535,c[1]>>16
        uv=c[2]&65535
        h=14 if uv>>8==240 else 16
        if h==14:
            # Seam cells are on page 9. Verify the two skipped rows are blank.
            u=uv&255
            assert not vram[254:256,576+u//4:576+u//4+4].any()
        for delta in (0,256):
            a=uv+delta
            grid.append((x,y//2,x+16,(y+h)//2,a,a+16,a+256*h,a+256*h+16))
    assert len(grid)==212
    font.root=out
    for cmds in font.frames(tag):
        assert font.quads(cmds,0x3231)==sorted(grid)
        assert not font.white(cmds)
    # Confirm ink in all 62 nonempty alphanumeric keys on actual video.
    frames=trans.clip(tag)
    seen=[]
    for row,n in enumerate([10,10,6,10,10,6,10]):
        for col in range(n):
            y,x=35+12*row,150+32*col
            cell=frames[:,y:y+8,x:x+16]
            seen.append(int(((((cell>>5)&63)>=32).sum(axis=(1,2))).min()))
    assert len(seen)==62 and min(seen)>0
    print(mb,"MiB name grid. 106 source cells, 212 draws, 62 lit keys in all 15 frames.",
          "Minimum bright pixels",min(seen),"M/m",seen[12],seen[38])


def replay(stock,out,mb):
    trans.root=out
    name(stock,out,mb)
    for scene,count in [('status',0),('equip',1),('use',2),('allocate',4)]:
        tag=f'F{mb}-'+scene
        trans.root=stock
        a=trans.clip(tag)
        old=trans.runs(tag)
        trans.root=out
        b=trans.clip(tag)
        assert len(a)==len(b)==128 and not trans.runs(tag)
        assert not any(l.split()[2].startswith('60') for l in (out/tag).read_text().splitlines())
        if scene!='allocate':
            m=trans.mask(old)
            assert np.any(np.all(a[:,m]==0xffdf,axis=1))
            assert not np.any(np.all(b[:,m]==0xffdf,axis=1))
        assert np.sum(~a.any((1,2)))==np.sum(~b.any((1,2)))==count
        assert np.all(b[-20:].any((1,2)))
        print(mb,"MiB",scene,len(old),"white runs to zero. Fully black frames",count,"in both.")
    prefix="H"+str(mb)
    rows=[r.split() for r in (out.parent/(prefix+'.counts')).read_text().splitlines()]
    assert [r[0] for r in rows]==["boot","name","intro"]+["party","status","return"]*6+["reopen"]
    assert all(int(n)>0 and int(w)==0 for _,n,w in rows)
    print(mb,"MiB six visits, field returns and reopen.",sum(int(n) for _,n,_ in rows),"draws, zero white runs.")


if __name__=="__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    title,prior,out,control=map(Path,sys.argv[1:])
    card(title,out)
    for mb in (2,8):
        replay(prior,out,mb)
    rows=[r.split() for r in (out.parent/'B2.counts').read_text().splitlines()]
    assert [r[0] for r in rows]==("boot name intro party status gear load elements "
                                  "items customize controller").split()
    assert all(int(n)>0 and int(w)==0 for _,n,w in rows)
    print("2 MiB additional menu replay.",sum(int(n) for _,n,_ in rows),"draws, zero white runs.")
    old=[r.split() for r in control.read_text().splitlines()]
    assert len(old)==22 and sum(int(w) for _,_,w in old)==42684
    assert sum(int(w) for tag,_,w in old if tag=="name")==36041
    print("2 MiB R15 return replay control. 42684 white runs, including 36041 during name entry.")
