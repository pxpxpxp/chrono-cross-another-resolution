"""Run 40 distinct optical studies and export local proofs and ledgers."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import string

from alphabet_report import Proof, pixels
from audit_alphabet import inputs, measure, check_text
from compact_type import original, single, with_serifs
from letterforms import design, OPTIONS, pack
from menu_type import search, index, fit, strings
from optical import ALNUM, CHOICES, candidate, small_steps, forms_for, inspect, shape, topology
from test_optical import corpus


def proofs(folder, old, new):
    chart = Proof('Letters and numerals', 1250)
    chart.parts[-1]=chart.parts[-1].replace('Pass 56','Type 112')
    for r in (1,0):
        y=209+510*(1-r)
        chart.text(40,y,'Seven-pixel capitals' if r else 'Five-pixel capitals',22)
        for row, text in enumerate((string.ascii_uppercase[:13],string.ascii_uppercase[13:],
                                    string.ascii_lowercase[:13],string.ascii_lowercase[13:],
                                    '0123456789./%')):
            for k,font in enumerate((old,new)):
                x=40+750*k
                chart.box(x,y+13+row*91,710,86,'#232f32')
                for col,c in enumerate(text):
                    pts=pixels(font,r,c,8,k)
                    w=max(a for a,b in pts)+1
                    chart.plot(x+33+col*54-5*w//2,y+25+row*91,pts,5,7,
                               ('#8ae0bb' if k else '#f5ca87') if c in 'Mm' else '#fffaff')
    chart.text(40,1222,'Both native sizes at 8/8   ·   Fixed cells for comparing shapes   ·   Host rendering',20)
    chart.write(folder/'alphabet112.svg')
    lines = [('Main',"Members' Condition",1),('Status','MAG.   M.RES.   INNATE',0),
             ('Equipment','Mythril Mail',1),('Items','Key Items   99',1),
             ('Elements','Allocate / Use Elements',1),('Profile','Profile',1),
             ('Controller','Analog Controller (DUALSHOCK)',0),
             ('Customize','"Our Favorite Martian"',1),
             ('Memory card','PLEASE SELECT A BLOCK...',1)]
    chart = Proof('Menu text at native scale', 1300)
    chart.parts[-1]=chart.parts[-1].replace('Pass 56','Type 112')
    for j,(screen,t,r) in enumerate(lines):
        y=221+j*116
        for k,font in enumerate((old,new)):
            x=40+750*k
            chart.text(x,y,screen,21)
            chart.box(x,y+12,710,72,'#34261e')
            pts=pixels(font,r,t,8,k)
            assert max(a for a,b in pts)*3<675
            chart.plot(x+16,y+25,pts,3,5)
    chart.text(40,1273,'Compact helper projections at 8/8   ·   Controller fragments joined for review   ·   Live positions unverified',20)
    chart.write(folder/'menus112.svg')


def report(main,old,code,gfx,folder):
    rows=corpus(main,old,code,gfx)
    small,normal=with_serifs(old),with_serifs(search(main,old)[0])
    prior=design(old,OPTIONS[15])
    dec={(r,c):original(old,r,c) for r in (0,1) for c in map(chr,range(32,127))}
    def summary(forms):
        issues=inspect(forms,small,normal)
        checks,metrics=measure(rows,forms,small,normal,True)
        return dict(shape_sha256=sha256(repr(sorted(forms.items())).encode()).hexdigest(),
                    issues={f'{r}/{ch}/{reason}':n for (r,ch,reason),n in issues.items()},
                    packed_slots=len(pack(forms)[0]), per_scale=checks,
                    native_ink=[sum(len(shape(forms[r,c],8,0,0)) for c in string.ascii_letters)
                                for r in (0,1)])
    log=dict(samples=len(rows), groups=Counter(s for s,src,t in rows),
             stress=sum(src=='stress' for s,src,t in rows), selected=112,
             december=measure(rows,dec,old,old,False)[0], type56=summary(prior), trials=[])
    small=small_steps(small)
    for i,choice in enumerate(CHOICES,81):
        item=summary(forms_for(old,i))
        log['trials'].append(dict(number=i,choice=choice,**item))
    assert len({t['shape_sha256'] for t in log['trials']})==40
    chosen=log['trials'][112-81]
    assert not chosen['issues'] and chosen['packed_slots']<=578
    assert all(g==touch==0 for g,touch,n in chosen['per_scale'].values())
    chosen_forms=forms_for(old,112)
    built=candidate(main,old,112)
    decoded = [(single(built,6),small), (single(built,8),normal)]
    for (r,c),runs in chosen_forms.items():
        assert set(original(built,r,c))==set(runs)
        for decoded_font,ref in decoded:
            assert decoded_font[index(r,c)+3]==ref[index(r,c)+3]
    with (folder/'glyphs.csv').open('w',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['role','character','dec_ink','type56_ink','type112_ink','advance','native_counters','min_ink_6','max_ink_6','min_ink_7','max_ink_7'])
        for r in (0,1):
            for c in ALNUM:
                glyphs=[shape(f[r,c],8,0,0) for f in (dec,prior,chosen_forms)]
                lows=[]
                for scale in (6,7):
                    counts=[len(shape(chosen_forms[r,c],scale,p,small[index(r,c)+3])) for p in range(8)]
                    lows.extend((min(counts),max(counts)))
                out.writerow([r,c,*map(len,glyphs),normal[index(r,c)+3],topology(glyphs[2]),*lows])
    with (folder/'coverage.csv').open('w',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['screen','source','text','role','scale','ink_end','runs','closed','touching'])
        for screen,src,t in rows:
            for r in (0,1):
                for s in range(6,11):
                    gap,touch,n,end=check_text(chosen_forms,small if s<8 else normal,r,t,s,True)
                    out.writerow([screen,src,t,r,s,end,n,gap,touch])
    log['frame_scales']=Counter(fit(normal,name) for name in strings(main,old)[1])
    log['changed_from_56']=[sum(shape(prior[r,c],8,0,0)!=shape(chosen_forms[r,c],8,0,0)
                                for c in string.ascii_letters) for r in (0,1)]
    (folder/'type112-passes.json').write_text(json.dumps(log,indent=2)+'\n')
    print(log['groups'],log['stress'],log['type56'],chosen,log['changed_from_56'])
    proofs(folder,old,single(built,8))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('disc1',type=Path)
    cli.add_argument('disc2',type=Path)
    cli.add_argument('folder',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Assertions required')
    args.folder.mkdir(exist_ok=True)
    report(*inputs(args.disc1,args.disc2),args.folder)
