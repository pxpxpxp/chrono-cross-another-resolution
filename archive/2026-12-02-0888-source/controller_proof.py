"""Exact Controller ink comparison on a schematic grid. No simulated symbol pixels."""
from argparse import ArgumentParser
from pathlib import Path

from alphabet_report import Proof
from test_controller import CUSTOM, TITLE, PREFIX, END, read, sample


def figure(data,svg):
    head,*sides=data
    p=Proof('Controller and Customize   /   Left alignment',985)
    p.parts[-2]=p.parts[-2].replace('December 2','Type 123')
    p.parts[-1]=p.parts[-1].replace('Pass 56','Type 124')
    for col,d in enumerate(sides):
        x=40+750*col
        accent=('#f5ca87','#8ae0bb')[col]
        for row,w in enumerate((5,6,7)):
            top=194+218*row
            _,c=sample(head,d,CUSTOM,w,layout=5,y=26)
            _,t=sample(head,d,TITLE,w,y=26)
            prefix,a=sample(head,d,PREFIX,w)
            _,b=sample(head,d,END,w)
            mark,other=sample(head,d,0x50c4,w)
            assert not other and mark.stop==0x8018acfc
            p.text(x,top+16,f'Advance {w}    /    Controller X {min(t)[0]}    /    Customize X {min(c)[0]}    /    Analog X {min(a)[0]}',21,accent)
            p.box(x,top+36,710,157,'#1d2a2e')
            left=x+26
            anchor=left+3*(42-30)
            p.box(anchor-2,top+36,2,157,accent)
            p.box(anchor-2+340,top+36,2,68,accent)
            for i,j in sorted(c):
                p.box(left+340+3*(i-30),top+47+6*(j-12),3,6,'#fffaf4')
            p.box(left,top+104,658,1,'#445659')
            for pts,base,dy in ((t,12,47),(a|b,150,120)):
                for i,j in sorted(pts):
                    p.box(left+3*(i-30),top+dy+6*(j-base),3,6,'#fffaf4')
            # Mark the horizontal interval only. Fallback ink is unknown.
            dx=left+3*(32+mark.record[0]-30)
            p.parts.append(f'<path d="M{dx} {top+114}h{3*mark.record[4]}" stroke="#8cbde2" stroke-width="3" stroke-dasharray="4 3"/>')
    p.box(40,855,1460,1,'#425454')
    p.text(40,892,'Vertical guides mark X 42 in each sample. The dashed line marks the separate symbol’s width. Its ink is unknown.',22)
    p.text(40,930,'Host packet projections with mock character advances and synthetic panel origins. No live capture.',22)
    p.write(svg)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('inputs','output','svg'):
        cli.add_argument(name,type=Path)
    args=cli.parse_args()
    figure(read(args.inputs,args.output,1),args.svg)
