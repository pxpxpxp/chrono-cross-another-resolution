"""Plot the two sets of traced Equipment text on the archived parent grid."""
import argparse
from pathlib import Path
from statistics import median_low

from alphabet_report import Proof
from test_equipped import clearance, read, reference


def figure(root,out,dest):
    data=read(root,out,1)
    pixel,reference_masks=reference(root,data[0])
    old=set().union(*reference_masks.values())
    sides=clearance(*data)
    proof=Proof('Equipment   /   Item name clearance',1040)
    proof.parts[-2]=proof.parts[-2].replace('December 2','Type 122')
    proof.parts[-1]=proof.parts[-1].replace('Pass 56','Type 123')

    def color(i,j):
        if (i,j) not in old:
            return '#%02x%02x%02x'%pixel(i,j)
        # Sample inside the panel so the decorative lines to the right
        # of the headings do not get extended into the lettering.
        samples=[pixel(x,y) for x in range(82,195) for y in range(j-2,j+3)
                 if (x,y) not in old and max(pixel(x,y))<120]
        if j==140:
            samples=[pixel(x,j) for x in range(82,195) if (x,j) not in old]
        return '#%02x%02x%02x'%tuple(map(median_low,zip(*samples)))

    def panel(x,y,rect,sx,sy,pts):
        l,t,r,b=rect
        for j in range(t,b):
            for i in range(l,r):
                proof.box(x+(i-l)*sx,y+(j-t)*sy,sx,sy,'#fffaff' if (i,j) in pts else color(i,j))

    for side,fields in enumerate(sides):
        x=40+750*side
        accent=('#f5ca87','#8ae0bb')[side]
        mask=set().union(*fields.values())
        panel(x,193,(32,93,210,155),4,7,mask)
        pts=fields['Mythril Mail']
        count=sum(j==140 for i,j in pts)
        gap=139-max(j for i,j in pts)
        label=f'{count} pixels touch the divider' if count else f'{gap} clear row above the divider'
        proof.text(x,687,label,27,accent)
        panel(x,716,(76,128,155,143),9,14,mask)
    proof.box(40,960,1460,1,'#425454')
    proof.text(40,1004,'Host projections on the Menu Text Test grid. Background under moved text is estimated. No live capture.',21)
    proof.write(dest)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('inputs','output','svg'):
        cli.add_argument(arg,type=Path)
    args=cli.parse_args()
    figure(args.inputs,args.output,args.svg)
