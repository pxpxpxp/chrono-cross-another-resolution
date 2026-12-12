"""Plot traced rectangles from Type 112 and 121 for inspection at integer zoom."""
from argparse import ArgumentParser
from pathlib import Path

from alphabet_report import Proof
from menu_caller import Caller, read_header
from menu_text_metrics import modules
from optical import candidate
from row_fit import row_font, row_main
from test_rows import bounds


def plot(path, output):
    main,old=modules(path,1)
    header=read_header(path,1)
    previous=candidate(main,old,112)
    proof=Proof('Controller and Equipment',1030)
    proof.parts[-2]=proof.parts[-2].replace('December 2','Type 112')
    proof.parts[-1]=proof.parts[-1].replace('Pass 56','Type 121')
    for side,(code,font) in enumerate(((main,previous),(row_main(main),row_font(previous)))):
        x=40+750*side
        color=('#f5ca87','#8ae0bb')[side]
        proof.text(x,219,'Controller    /    START and SELECT',23)
        for n,y in enumerate((159,183)):
            row=242+155*n
            pts=Caller(code,header,5,417,y,45).draw(font,'button')
            left=bounds({p for p in pts if p[0]<430})
            right=bounds({p for p in pts if p[0]>=430})
            proof.box(x,row,710,147,'#34261e')
            proof.box(x+20,row+97,670,2,color)
            proof.plot(x+25,row+20,{(a-377,b-y+4) for a,b in pts},7,11)
            proof.box(x+25+(left[1]-376)*7,row+3,(right[0]-left[1]-1)*7,5,color)
        proof.text(x,590,('4 rows low     /     Gaps of 6 and 4 px','Shared baseline     /     Both gaps 5 px')[side],23,color)
        proof.text(x,675,'Equipment    /    M.DEF. with three-digit values',23)
        proof.box(x,697,710,226,'#34261e')
        for j,t in enumerate(('100','888')):
            pts=Caller(code,header,3,128,84,40).draw(font,'M.DEF.')
            for i,c in enumerate(t):
                pts |= Caller(code,header,3,176+8*i,84,8).draw(font,c)
            proof.plot(x+26,718+111*j,{(a-128,b-84+4) for a,b in pts},8,14)
        proof.text(x,961,('Final two digit cells touch','One clear column between digit cells')[side],23,color)
    proof.text(40,1006,'CPU draw traces with synthetic inputs    /    Integer zoom    /    The lines mark the bottom of the word “button”.',20)
    proof.write(output)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('disc1',type=Path)
    cli.add_argument('svg',type=Path)
    args=cli.parse_args()
    plot(args.disc1,args.svg)
