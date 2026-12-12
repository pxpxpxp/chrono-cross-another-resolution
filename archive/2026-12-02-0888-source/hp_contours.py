"""Measure slash whitespace on shared scanlines using the three archived card positions."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median

from audit_hp_spacing import PARTY_SLASH_DX
from build_equipment_spacing import Sectors, Target
from build_party_hp import resources
from menu_caller import Caller, read_header
from section_fit import recover
from test_party_hp import GeneratedSource
from test_sections import FONT_SIZE, MAIN_SIZE
from trace_fields import ARCHIVES, INK, fields, read_images


def bounds(points):
    return min(x for x,y in points),max(x for x,y in points)


def gaps(left,slash,right):
    def at(p,j):
        return [x for x,y in p if y==j]
    return [(min(at(slash,j))-max(at(left,j))-1,min(at(right,j))-max(at(slash,j))-1)
            for j in range(2,7) if at(left,j) and at(right,j)]


def main(root,out):
    archive=next(iter(ARCHIVES))
    image,=read_images(root/archive,['Chrono_Cross_0.888_Pixel_Font_Comparison.png'])
    path=next((root/Path(archive).stem).glob('*Disc1.bps'))
    head=read_header(path,1)
    b,_,g=resources(path.read_bytes())
    recover(b,g)
    patch=(out/'Chrono_Cross_0888_Type123_Disc1.bps').read_bytes()
    print('Disc 1',sha256(patch).hexdigest())
    s=Sectors(Target(GeneratedSource(b.source),patch))
    m,f=s.payload(263,0,MAIN_SIZE),s.payload(279,0,FONT_SIZE)
    rows=[calls for screen,name,box,calls in fields() if name.startswith('HP')]
    assert len(rows)==6

    def digit(c,x,y,w):
        return {(i-1-x,j+2-y) for i,j in Caller(m,head,0,x-2,y,w).draw(f,c)}

    def group(calls,x,y):
        return {(i+a-x,j) for c,a,b,w in calls for i,j in digit(c,a,b,w)}

    results=[]
    for i in range(3):
        left,right=rows[2*i:2*i+2]
        _,x,y,_=left[0]
        def white(a,b):
            return image.getpixel((32+(2*(x+a)+1)*570//1024,143+(2*(y+b)+1)*428//448))==INK
        slash={(a+PARTY_SLASH_DX,b) for a in range(32,44) for b in range(2,7) if white(a,b)}
        innate=min(a for a in range(77,90) for b in range(2,7) if white(a,b))
        assert len(slash)==10 and bounds(slash)==(33,37) and innate==82
        l,r=group(left,x,y),group(right,x,y)
        box=(min(slash)[0]-max(l)[0]-1,min(r)[0]-max(slash)[0]-1,innate-max(r)[0]-1)
        assert box==[(5,4,9),(3,4,7),(3,4,7)][i]
        pairs=gaps(l,slash,r)
        assert len(pairs)==5
        # Score by absolute difference of median left and right blank counts.
        a,b=map(median,zip(*pairs))
        scores=[abs((a+d)-(b-d)) for d in (-1,0,1)]
        results.append(scores)
        print(''.join(t[0] for t in left),'boxes',box,'scanlines',pairs,'medians',a,b,'imbalance (-1,0,+1)',scores)
    print('Global shifts improving any card without worsening another',
          [j-1 for j in (0,2) if all(t[j]<=t[1] for t in results) and any(t[j]<t[1] for t in results)])
    # Hold the end cells at the calibrated positions. Vary both neighboring
    # digit codes and width inputs independently. These are synthetic pairs.
    sample=[(c,w,digit(c,286,35,w)) for c in '0123456789' for w in (8,9,10)]
    counts=Counter()
    for (_,_,left),(_,_,right) in product(sample,repeat=2):
        pairs=gaps({(i+24,j) for i,j in left},slash,{(i+45,j) for i,j in right})
        assert pairs and min(min(p) for p in pairs)>0
        a,b=map(median,zip(*pairs))
        counts[a-b]+=1
    print('900 synthetic neighboring cells. Median left minus right',sorted(counts.items()))
    print('Fixed three-digit origins, mock widths 8 to 10. No change to HP or INNATE.')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Tests require assertions')
    main(args.inputs,args.output)
