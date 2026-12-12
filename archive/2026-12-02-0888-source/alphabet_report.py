"""Generate a measured local alphabet proof, string ledger, and pass report."""
from collections import Counter
import csv
from html import escape
import json
from pathlib import Path
import string
import argparse

from audit_alphabet import check_text, ink, inputs, sides, sweep
from compact_type import guarded, candidate, original, single
from menu_type import fit, index
from party_spacing import require


def pixels(font, r, text, s, adjust):
    dots = set()
    pen = 0
    for c in text:
        step = font[index(r,c)+3]
        dots.update(ink(original(font,r,c), s, pen, step if adjust and guarded(c) else 0))
        pen += step
    return dots


class Proof:
    def __init__(self, title, height):
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="{height}">']
        self.box(0,0,1540,height,'#10191c')
        self.text(40,44,'CHRONO CROSS    /    ANOTHER RESOLUTION    .888',19)
        self.text(40,99,title,43,'#faf6eb')
        self.box(40,120,1460,1,'#425454')
        self.text(40,165,'Before    /    December 2',27,'#f5ca87')
        self.text(790,165,'After    /    Pass 56',27,'#8ae0bb')

    def box(self,x,y,w,h,color):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def text(self,x,y,t,size,color='#b9c9cb'):
        self.parts.append(f'<text x="{x}" y="{y}" font-family="DM Sans, sans-serif" '
                          f'font-size="{size}" font-weight="600" fill="{color}">{escape(t)}</text>')

    def plot(self, x, y, points, dx, dy, color='#fffaff'):
        for i,j in sorted(points):
            self.box(x+dx*i,y+dy*(j-4),dx,dy,color)

    def write(self, path):
        path.write_text(''.join(self.parts)+'</svg>')


def figures(folder, old, compact, normal):
    abc = Proof('The complete compact alphabet', 1214)
    for j,r in enumerate((1,0)):
        y=204+490*j
        abc.text(40,y,('Seven-pixel capitals' if r else 'Five-pixel capitals'),22)
        for row in range(4):
            for k,font in enumerate((old,normal)):
                x=40+750*k
                abc.box(x,y+16+row*113,710,107,'#232f32')
                for col,c in enumerate((string.ascii_uppercase+string.ascii_lowercase)[13*row:13*row+13]):
                    pts=pixels(font,r,c,8,k)
                    start=x+33+col*54-5*(max(a for a,b in pts)+1)//2
                    abc.plot(start,y+30+row*113,pts,5,9,
                             ('#8ae0bb' if k else '#f5ca87') if c in 'Mm' else '#fffaff')
    abc.text(40,1191,'Native glyph data at 8/8   ·   Fixed cells for shape comparison   ·   Both sizes use the same baseline as December 2.',20)
    abc.write(folder/'alphabet.svg')

    proof=Proof('Menu lettering and small-text spacing',1110)
    for k,font in enumerate((old,normal)):
        x=40+750*k
        proof.box(x,190,710,178,'#253033')
        for j,c in enumerate('MmNWIl'):
            pts=pixels(font,1,c,8,k)
            center=[85,230,360,490,605,671][j]
            proof.plot(x+center-6*(max(a for a,b in pts)+1),210,pts,12,19,
                       ('#8ae0bb' if k else '#f5ca87') if j<2 else '#fffaff')
        cases=[('Main   /   8/8',"Member's Condition",8),
               ('Status   /   8/8','MAG.   M.RES.   INNATE',8),
               ('Customize   /   Automatic fit','"Our Favorite Martian"',0),
               ('Controller   /   7/8 stress sample','Analog Controller (DUALSHOCK)',7),
               ('Equipment   /   6/8 stress sample','Mythril Mail',6),
               ('Memory card   /   8/8','PLEASE SELECT A BLOCK...',8)]
        for j,(note,t,s) in enumerate(cases):
            f=compact if k and 0<s<8 else font
            scale=s or fit(f,t)
            y=408+j*112
            pts=pixels(f,1,t,scale,k)
            proof.text(x,y,note if s else f'{note} at {scale}/8',21)
            proof.box(x,y+10,710,73,'#253033')
            proof.plot(x+16,y+22,pts,4,6)
            require(max(a for a,b in pts)*4 < 690,'Figure overflow')
    proof.text(40,1088,'Host projections from the compact font. The forced scales test legibility. Live screen placement still requires capture.',20)
    proof.write(folder/'lettering.svg')


def export(folder, main, old, code, graphics):
    report, corpus, regular = sweep(main, old, code, graphics)
    font = candidate(main,old,56)
    small,large = single(font,6),single(font,8)
    require(all(large[index(r,c)+3] == regular[index(r,c)+3] for r in (0,1) for c in string.ascii_letters), 'Wrong advances')
    report['selected'] = 56
    report['changed'] = {str(r):''.join(c for c in string.ascii_letters
                         if pixels(old,r,c,8,False)!=pixels(large,r,c,8,True)) for r in (0,1)}
    forms = {(r,c):original(font,r,c) for r in (0,1) for c in map(chr,range(32,127))}
    contacts=Counter()
    with (folder/'coverage.csv').open('w', newline='') as f:
        out=csv.writer(f)
        out.writerow(('screen','source','text','role','eighths','ink_end','draw_runs',
                      'zero_gaps','same_row_contacts','pairs'))
        for key,source,t in corpus:
            for role in (0,1):
                for s in range(6,11):
                    steps=small if s<8 else large
                    gaps,touch,runs,width=check_text(forms,steps,role,t,s,True)
                    pen=0
                    end=-1
                    mask=0
                    prev=''
                    pairs=[]
                    for c in t:
                        step=steps[index(role,c)+3]
                        edge=sides(forms[role,c],s,pen%8,step if guarded(c) else 0)
                        if edge:
                            lo,hi,left,right=edge
                            if pen//8*s+lo==end and mask&left:
                                pairs.append(prev+c)
                                contacts[prev+c]+=1
                            end,mask,prev=pen//8*s+hi+1,right,c
                        pen+=step
                    require(len(pairs)==touch,'Contact ledger diverged')
                    out.writerow([key,source,t,role,s,width,runs,gaps,touch,' '.join(pairs)])
    report['remaining_pairs']=dict(contacts)
    (folder/'passes-41-80.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['changed'], report['remaining_pairs'], report['sources'])
    figures(folder,old,small,large)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('disc1',type=Path)
    cli.add_argument('disc2',type=Path)
    cli.add_argument('folder',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Use regular Python')
    args.folder.mkdir(exist_ok=True)
    export(args.folder,*inputs(args.disc1,args.disc2))
