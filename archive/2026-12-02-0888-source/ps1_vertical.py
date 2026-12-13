"""R5 vertical registration against the archived US 480i Main and Equipment frames."""
from collections import Counter, defaultdict
from pathlib import Path
from struct import unpack_from
import csv
import json
import sys
import numpy as np

from build_party_hp import BASE
from menu_caller import TEXT
from native_items import BUTTONS, Native, descriptor, graphics
from ps1_alignment import coverage, source
from ps1_reference_cells import trace
from ps1_tracking import STEM
from test_alphabet import run
from test_origins import modules
from test_party_hp import trace as fields
from test_ps1_layout import Frame
from test_recovery import packet

class Values(Native):
    stops=()
    def start(self,r,m):
        r[29]=0xc000
        self.regions=((BASE,self.main),)
        m.update(dict.fromkeys(range(0xbf00,0xc100,4),0))
        m.update({0x801f4000:BUTTONS,0x801f40d4:128,0x8007ee0c:0,0xc010:0x808080})
        x,y,_,pc,_,_=self.field
        r[4:8]=[x,y,TEXT,16]
        self.calls=[]
        return pc
    def observe(self,pc,r,m):
        if pc==0x8004257c:
            self.calls.append((r[4],r[5],r[7]))
    def collect(self,field):
        self.field=field
        run(b'',str(field[2][1]),0,0,True,call=self)
        return self.calls


# The grid is registered to the lossless frames. Origins are in PS1 draw units.
CARDS=[
    ('party','Serge',250,42,7,[243,243,26,87,16,21,11,13]),
    ('party','Kid',266,126,7,[214,214,20,91,14,15,14,14]),
    ('party','Miki',282,210,7,[208,208,20,91,13,19,16,12]),
    ('equipment','Serge',42,42,47,[243,243,26,87,16,21,11,13]),
]
LABELS={0x66ca:'INNATE',0x7376:'MAG',0x7397:'M.RES',0x735b:'AGL',0x733c:'ACC',
        0x731f:'RES',0x7301:'STR',0x1d3:'slash',0x1d9:'HP',0x8101:'Recovery'}
NUMBERS=['current','max','STR','ACC','MAG','RES','AGL','M.RES']
LEVELS=range(136,177,4)


def span(ink,cut):
    indices=np.flatnonzero(ink.max(axis=1)>=cut)
    assert len(indices)
    return int(indices[0]),int(indices[-1])


def inspect(folder,out):
    inputs=[(folder/STEM.format(5,i)).read_bytes() for i in (1,2)]
    data=modules(inputs[0])
    gfx=graphics(inputs[0])
    assert data==modules(inputs[1]) and gfx==graphics(inputs[1])
    main,_,_,code=data
    table=gfx[0x3090:]
    bands=json.loads((out/'tracking.json').read_text())
    images={k:source(k).mean(axis=2) for k in ('party','equipment')}
    rows=[]
    for b in bands:
        bright=[]
        for c,cx,cy,w,h,x,y,draws in b['new']:
            ref=images[b['grid']][cy:cy+h,cx:cx+w]
            model=coverage(np.where(ref>=88,ref,0),draws)
            for level in LEVELS:
                top,base=span(ref,level)
                new_top,new_base=span(model,level)
                if c.isalpha() and c!='y':
                    assert base==14 and new_base==6
                    bright.append((y-b['y']+2*new_top-top,y-b['y']+2*new_base+1-base))
                if c=='y':
                    assert base==18 and new_base==8
                if level==156:
                    origin=b['y']+(12 if c=='.' else 0)
                    rows.append([b['grid'],b['label'],c,x,origin+top,origin+base,y+2*new_top,
                                 y+2*new_base+1,y+2*new_base+1-origin-base])
        print(b['label'],'body letters',len(bright)//len(LEVELS),'top and bottom offsets, all cutoffs',
              dict(Counter(bright)))
    stats=defaultdict(Counter)
    masks={}
    differences=Counter()
    n=0
    for key,hero,ax,ay,list_id,values in CARDS:
        frame=Frame(main,b'',0 if key=='party' else 3,0,0,0)
        image=images[key]
        fmt=Values(code,b'',0,0,0,0)
        # Keep the measured field origins. Supply the values shown in this card.
        calls=fields(code,0 if list_id==7 else 2,values[2],values[0],values[1])
        parts=[]
        k=unpack_from('<H',table,10+2*list_id)[0]
        for i in range(unpack_from('<I',table,k)[0]):
            d=unpack_from('<hhHHBBH',table,k+4+12*i)
            if d[2] in LABELS:
                parts.append((LABELS[d[2]],ax,ay,d))
        for label,field,value in zip(NUMBERS,calls,values):
            fx,fy,(format_id,_),pc,flags,color=field
            digit_calls=fmt.collect((fx,fy,(format_id,value),pc,flags,color))
            assert len(digit_calls)==len(str(value))
            for xx,yy,index in digit_calls:
                d=descriptor(table,index)
                parts.append((label+' value',xx+ax-250,yy+ay-42,d))
        assert len(parts)==27+(list_id==47)
        card=[]
        ends=defaultdict(set)
        for label,x,y,d in parts:
            dx,dy,uv,pal,w,h,page=d
            sx,sy=x+dx+1,y+dy+4
            # Legacy .888 moves Equipment M.RES. two units left. Match
            # its original 480i crop with the same art on the Main card.
            rx=sx+(2 if key=='equipment' and label=='M.RES' else 0)
            ref=image[sy:sy+h,rx:rx+w]
            if rx!=sx:
                assert np.array_equal(ref>=156,masks[uv])
                assert not np.array_equal(image[sy:sy+h,sx:sx+w]>=156,masks[uv])
            cmd=packet(d,x,y,True)[0]
            draws=trace(frame,cmd)
            output=frame.draw([cmd])
            assert output==frame.draw(packet(d,x,y,False))[-len(output):]
            dest=(output[0][1]>>16)*2+4
            assert dest==sy-1 and len(draws)==2
            projected=coverage(np.where(ref>=88,ref,0),draws)
            card.append([label,rx,sy,w,h,sx,dest,draws])
            # Check the high-contrast mask where a texture is repeated on another card.
            mask=ref>=156
            if uv in masks:
                diff=int(np.sum(masks[uv]!=mask))
                differences[diff]+=1
                assert diff==0 or (key,hero,label,uv,diff)==('party','Miki','MAG value',0x141f,2)
            else:
                masks[uv]=mask
            for t in LEVELS:
                start,end=span(ref,t)
                up,last=span(projected,t)
                delta=(dest+2*up-sy-start,dest+2*last+1-sy-end)
                group=('HP' if h==12 else 'INNATE' if h==9 else 'stats')
                stats[group][delta]+=1
                if t==156:
                    rows.append([key,hero,label,sx,start+sy,end+sy,dest+2*up,dest+2*last+1,delta[1]])
                ends[sy-ay,t].add(dest+2*last+1-ay)
            n+=1
        assert all(len(s)==1 for s in ends.values())
        for t in LEVELS:
            assert ends[33,t]==ends[35,t]=={43}
            assert ends[51,t]=={59} and ends[67,t]=={75}
        bands.append(dict(grid=key,label=hero+' card',x=ax+1,y=ay+4,new=card))
    for group,counts in stats.items():
        print(group,'registered top and bottom line shifts at 11 cutoffs',dict(counts))
    print('Repeated reference cells at 156, mismatched pixel count to frequency',dict(differences))
    print('Equipment M.RES. source registration is two columns right of its inherited .888 X. Y agrees.')
    print(n,'label, slash and digit rectangles on four cards.',len(masks),'distinct UVs.')
    print('Full-height coordinates. Each output row covers two lines. A one-line offset equals half a 240p row.')
    print('Y in Mythril Mail uses the same source glyph in the description where the rule does not obscure its tail.')
    print('Registered host projections only. Actual presentation phase, GPU sampling and field timing unverified.')
    (out/'vertical.json').write_text(json.dumps(bands))
    with (out/'vertical.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['grid','sample','component','x','top_480i','end_480i','top_R5_doubled','end_R5_doubled','end_delta'])
        w.writerows(rows)


if __name__=='__main__':
    inspect(*map(Path,sys.argv[1:]))
