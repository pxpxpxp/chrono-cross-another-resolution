"""Check full timer, currency, star count, HP and Equipment M.DEF. masks in archived grids."""
from argparse import ArgumentParser
from pathlib import Path
import json

from compare_menu_images import ARCHIVES, INK, read_images
from menu_caller import Caller, read_header
from menu_text_metrics import modules
from row_fit import candidate, row_main


def fields():
    timer=[]
    for i,c in enumerate('000.00.59'):
        if c=='.':
            timer.extend((c,149+8*i,y,8) for y in (192,194))
        else:
            timer.append((c,148+8*i,191,8))
    yield 'Main','timer',(151,191,217,198),timer
    yield 'Main','currency',(186,202,221,207),[
        ('1',189,200,4),('0',196,200,7),('0',204,200,7),('G',213,200,8)]
    yield 'Main','stars',(43,198,100,203),[
        ('2',44,196,9),('0',56,196,9),('/',68,196,6),('2',78,196,9),('0',90,196,9)]
    for i,t in enumerate(('243','214','204')):
        for k in (0,45):
            x=286+16*i+k
            y=35+42*i
            yield 'Main',f'HP {i}/{k}',(x-1,y+2,x+32,y+7),[
                (c,x+12*n,y,{'2':9,'4':10,'3':8,'1':9,'0':9}[c]) for n,c in enumerate(t)]
    yield 'Equipment','M.DEF.',(192,86,209,91),[('2',184,84,8),('1',192,84,8)]


def audit(folder):
    a,b=list(ARCHIVES)[:2]
    d1=next((folder/Path(a).stem).glob('*Disc1.bps'))
    main,old=modules(d1,1)
    header=read_header(d1,1)
    revised,updated=row_main(main),candidate(main,old)
    frames={}
    for label,archive,member,ox,oy,w,h in (
        ('Main',a,'Chrono_Cross_0.888_Pixel_Font_Comparison.png',32,143,570,428),
        ('Equipment',b,'Chrono_Cross_MRES_Menu_Comparison.png',568,151,526,394)):
        image,=read_images(folder/archive,[member])
        frames[label]={(x,y) for x in range(512) for y in range(224)
                       if image.getpixel((ox+(2*x+1)*w//1024,oy+(2*y+1)*h//448))==INK}
    for screen,name,(l,t,r,b),calls in fields():
        reference={(i,j) for i,j in frames[screen] if l<=i<r and t<=j<b}
        def render(m,f,shift=0):
            result=set()
            for c,x,y,w in calls:
                p=Caller(m,header,3 if screen=='Equipment' else 0,x+shift,y,w)
                cell={(i-1,j+2) for i,j in p.draw(f,c)}
                assert not result&cell
                result.update(cell)
            return result
        before,after=render(main,old),render(revised,updated,-2 if name.startswith('HP') else 0)
        assert before==reference,(name,len(before),len(reference),sorted(before^reference)[:12])
        print(screen,name,len(before),'exact baseline pixels,',len(after),'projected')
        yield dict(screen=screen,text=name,color=0xfffaff,old=sorted(before),new=sorted(after))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--local-masks',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Assertions required')
    log=list(audit(args.folder))
    if args.local_masks:
        args.local_masks.write_text(json.dumps(log))
