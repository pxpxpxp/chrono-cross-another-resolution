"""Local comparison diagram. Plot exact trace coordinates on an estimated Equipment background."""
import argparse
from pathlib import Path

from alphabet_report import Proof
from test_sections import archived, inspect_pair, names, verify


def figure(data,root,dest):
    image,reference=archived(root,data[2],data[3])
    sides=verify(*data)
    proof=Proof('Equipment   /   Section alignment',1120)
    proof.parts[-2]=proof.parts[-2].replace('December 2','Type 121')
    proof.parts[-1]=proof.parts[-1].replace('Pass 56','Type 122')
    # Use the same underlying grid for both projections. Infer background only
    # where parent text used to be. Keep the untested context identical.
    old=set().union(*reference.values())
    def color(x,y):
        if (x,y) in old and y==140:
            return '#9c9194'
        if (x,y) in old:
            for dist in range(1,12):
                if (x,y+dist) not in old and y+dist not in (116,140,142):
                    y+=dist
                    break
        return '#%02x%02x%02x'%image.getpixel((568+(2*x+1)*526//1024,151+(2*y+1)*394//448))
    def panel(x,y,rect,sx,sy,pts):
        l,t,r,b=rect
        for j in range(t,b):
            for i in range(l,r):
                proof.box(x+(i-l)*sx,y+(j-t)*sy,sx,sy,'#fffaff' if (i,j) in pts else color(i,j))
    for side,labels in enumerate(sides):
        x=40+750*side
        accent=('#f5ca87','#8ae0bb')[side]
        mask=set().union(*labels.values(),*names(data[1]).values())
        panel(x,193,(32,93,210,165),4,7,mask)
        for key in ('Weapon','Armor','Accessories'):
            col,row=min(labels[key])[0],min(y for _,y in labels[key])
            proof.box(x+4*(col-32),193+7*(row-93)-24,4,20,accent)
        proof.text(x,741,('Starts at X 73, 76 and 74','All three start at X 76')[side],25,accent)
        panel(x,778,(257,9,346,25),8,12,mask)
        a,b=max(labels['Weapons'])[0]+1,min(labels['s'])[0]
        proof.box(x+8*(a-257),820,8*(b-a),5,accent)
        proof.text(x,1015,('4 blank columns before the s','1 blank column before the s')[side],25,accent)
    proof.box(40,1044,1460,1,'#425454')
    proof.text(40,1087,'Host projections on the archived Menu Text Test grid. Background under moved text is estimated. No live Type 122 capture.',20)
    proof.write(dest)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('svg',type=Path)
    args=cli.parse_args()
    figure(inspect_pair(args.inputs,args.output,1),args.inputs,args.svg)
