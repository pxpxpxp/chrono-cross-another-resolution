"""Private Equipment comparison. Use only ink measured in host tests."""
from argparse import ArgumentParser
from pathlib import Path

from alphabet_report import Proof
from test_alphabet import run
from test_equipped import grid
from test_origins import read, submit, draw
from test_sections import ARCHIVES, INK, read_images


def panel(sheet,image,left,top,points):
    mask = grid(points)
    for y in range(165,215):
        for x in range(252,488):
            rgb = image.getpixel((568+(2*x+1)*526//1024,151+(2*y+1)*394//448))
            if rgb==INK and 264<=x<470 and 170<=y<182:
                rgb = (57,32,8)
            if (x,y) in mask:
                rgb = INK
            sheet.box(left+3*(x-252),top+6*(y-165),3,6,'#%02x%02x%02x'%rgb)


def proof(root,out,path):
    banks,base,old,new = read(root,out,1)
    image, = read_images(root/list(ARCHIVES)[1],['Chrono_Cross_MRES_Menu_Comparison.png'])
    def render(data,slot):
        p,_,gt,_ = submit(data,3,banks[3],slot)
        return draw(p,data[1],gt)
    sheet = Proof('Equipment   /   Recovered descriptions',1172)
    sheet.parts[-2] = sheet.parts[-2].replace('December 2','Type 124')
    sheet.parts[-1] = sheet.parts[-1].replace('Pass 56','Type 126')
    for k,data in enumerate((base,new)):
        x = 40+750*k
        color = ('#f5ca87','#8ae0bb')[k]
        panel(sheet,image,x,188,render(data,8)[0])
        label = ('8-row interval    /    3 overlapping pixels','12-row interval    /    3 clear rows')[k]
        sheet.text(x,526,label,25,color)
        sheet.text(x,610,('Type 125','Type 126')[k]+'    /    Forced 6/8 spacing',25,color)
        line = render(new,249)[1][2][-1]
        assert line.startswith('(L')
        _,rs = run((old,new)[k][1],line,1,6,True)
        sheet.box(x,633,708,135,'#1a2a30')
        for i,j,w,h in rs:
            sheet.box(x+24+5*i,655+10*(j-4),5*w,10*h,'#fffaff')
    sheet.box(40,562,1460,1,'#425454')
    panel(sheet,image,790,804,render(new,218)[0])
    sheet.text(40,865,'Type 126    /    Percentage descriptions',28,'#8ae0bb')
    sheet.text(40,922,'Type 125 rejected 10 groups containing a percent sign.',23)
    sheet.text(40,960,'All 10 now reach the compact text renderer.',23)
    sheet.text(40,998,'The panel shows one recovered three-line example.',23)
    sheet.box(40,1114,1460,1,'#425454')
    sheet.text(40,1150,'Host projections using private .888 text and the archived Equipment panel. No new emulator capture.',22)
    sheet.write(path)


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    for arg in ('root','out','path'):
        cli.add_argument(arg,type=Path)
    args = cli.parse_args()
    proof(args.root,args.out,args.path)
