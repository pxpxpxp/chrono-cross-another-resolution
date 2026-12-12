"""Private Items comparison from checked text packets and panel geometry."""
from argparse import ArgumentParser
from pathlib import Path
from alphabet_report import Proof
from test_native_items import read, select, project


def proof(root,out,path):
    a,b,gfx,bank = read(root,out,1)
    sheet = Proof('Items   /   Description alignment',980)
    sheet.parts = [part.replace('width="1540"','width="1660"').replace('width="1460"','width="1580"')
                   .replace('x="790"','x="850"') for part in sheet.parts]
    sheet.parts[-2] = sheet.parts[-2].replace('December 2','Type 126')
    sheet.parts[-1] = sheet.parts[-1].replace('Pass 56','Type 127')
    for column,data in enumerate((a,b)):
        left = 40+810*column
        color = ('#f5ca87','#8ae0bb')[column]
        for n,slot in enumerate((51,62)):
            top = 192+n*398
            packets = select(data,gfx,bank,slot,mapping=(7,6) if not column else (0,1))
            ink,boxes,rows = project(data,gfx,packets)
            sheet.box(left,top,768,264,'#312219')
            def rect(l,t,r,z,fill):
                sheet.box(left+(l-238)*3,top+(t-159)*6,(r-l)*3,(z-t)*6,fill)
            for i,box in enumerate(boxes):
                rect(*box,'#9e8053' if i<14 else ('#58a7a1','#3e8885')[i-14])
            for x,y in sorted(ink):
                rect(x,y,x+1,y+1,'#fffaff')
            if not n:
                row = [x for x,y in ink if y<179]
                sheet.text(left,top+302,f'Left margin  {min(row)-238} px     /     Right margin  {493-max(row)} px',23,color)
            else:
                sheet.text(left,top+302,('27 × 13 source button' if not column else '24 × 24 source button')+'     /     4 px clear',23,color)
    sheet.text(40,554,'Time Shifter   /   Two button mappings at the same text position',27,'#faf6eb')
    sheet.text(40,953,'Host projection at 640 × 240. Gold and teal show packet bounds. Textures and live output remain unverified.',21)
    sheet.write(path)


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('path',type=Path)
    args = cli.parse_args()
    proof(args.root,args.out,args.path)
