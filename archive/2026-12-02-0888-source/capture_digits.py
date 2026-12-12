"""Fit individually drawn digits against both archived .888 comparison grids."""
import argparse
from functools import cache
import json
from pathlib import Path

from compare_menu_images import ARCHIVES, INK, read_images
from menu_text_metrics import modules
from optical import candidate
from test_optical import mask


def regions():
    for i,values in enumerate(('243 26 87 16 21 11 13','214 20 91 14 15 14 14',
                               '204 17 87 11 18 11 11')):
        x,y = 247+16*i,22+42*i
        hp,*stats=values.split()
        for start in (38,83):
            yield 'Main',hp,x+start,x+start+33,y+15,-2
        for j,t in enumerate(stats):
            l,r,shift=((41,59,0),(94,112,-2),(154,174,0))[j%3]
            yield 'Main',t,x+l,x+r,y+24+8*(j//3),shift
    for name,l,r,y in [('243',77,109,37),('243',122,154,37),('26',81,96,46),
                       ('87',134,150,46),('16',195,208,46),('21',81,96,54),
                       ('11',136,149,54),('13',195,209,54),('42',107,123,70),
                       ('89',185,201,70),('32',107,123,78),('11',187,200,78),
                       ('16',109,122,86),('21',193,207,86)]:
        yield 'Equipment',name,l,r,y,0


def audit(folder):
    a,b=list(ARCHIVES)[:2]
    main,old=modules(next((folder/Path(a).stem).glob('*Disc1.bps')),1)
    new=candidate(main,old,112)
    frames={}
    for label,archive,member,ox,oy,w,h in (
        ('Main',a,'Chrono_Cross_0.888_Pixel_Font_Comparison.png',32,143,570,428),
        ('Equipment',b,'Chrono_Cross_MRES_Menu_Comparison.png',568,151,526,394)):
        image,=read_images(folder/archive,[member])
        frames[label]={(x,y) for x in range(512) for y in range(224)
                       if image.getpixel((ox+(2*x+1)*w//1024,oy+(2*y+1)*h//448))==INK}

    @cache
    def glyph(after,c,s):
        return {(x,y-4) for x,y in mask(new if after else old,c,0,s)[1]}

    def fit(t, target):
        if not t:
            if not target:
                yield []
            return
        if not target:
            return
        start=min(i for i,j in target)
        for s in range(8,18):
            pts=glyph(False,t[0],s)
            x=start-min(i for i,j in pts)
            here={(i+x,j) for i,j in pts}
            if here<=target:
                for tail in fit(t[1:],target-here):
                    yield [(t[0],x,s)]+tail

    def render(seq, after):
        parts=[{(x+i,j) for i,j in glyph(after,c,s)} for c,x,s in seq]
        gaps=[min(i for i,j in b)-max(i for i,j in a)-1 for a,b in zip(parts,parts[1:])]
        return set.union(*parts),gaps

    log=[]
    for screen,t,l,r,y,dx in regions():
        source={(x,j-y) for x,j in frames[screen] if l<=x<r and y<=j<y+5}
        matches=list(fit(t,source))
        assert matches, (screen,t,l,y)
        before,gaps=render(matches[0],False)
        after,new_gaps=render(matches[0],True)
        assert before==source and min(new_gaps)>0
        assert all(render(m,True)==(after,new_gaps) for m in matches)
        log.append(dict(screen=screen,text=t,y=y,left=l,shift=dx,solutions=len(matches),
                        example=matches[0],before=gaps,after=new_gaps))
    return log


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',type=Path,help='Directory with source ZIPs and extracted Lighter Pixel Font folder')
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Assertions required')
    log=audit(args.inputs)
    for key in ('Main','Equipment'):
        values=[v for v in log if v['screen']==key]
        print(key,len(values),'fields. Zero-gap instances before and projected after',
              [sum(v[k].count(0) for v in values) for k in ('before','after')])
    args.output.write_text(json.dumps(log,indent=2)+'\n')
