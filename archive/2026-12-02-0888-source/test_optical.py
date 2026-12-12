"""Verify Type 112, including the isolated digit width limit."""
import string

from audit_alphabet import samples
from compact_type import original, single
from menu_text_metrics import cstring
from menu_type import index
from optical import ALNUM, candidate, inspect, topology
from test_alphabet import run, compare


def corpus(main, font, code, gfx):
    rows = samples(main,font,code,gfx)
    for screen, name, source, positions in (
        ('Main','main',main,(0x2e88,0x3c33,0x3c35)),
        ('Equipment','main',main,(0x3c14,)),
        ('Memory card','main',main,(0x3b37,0x3b39)),
        ('Main','overlay',code,(0x1fa04,0x1fa08)),
        ('Memory card','overlay',code,(0x20550,0x20554)),
        ('Elements','overlay',code,(0x20e78,0x20e8c,0x20ea0,0x20eb4))):
        for p in positions:
            text = cstring(source,p)
            assert text and text.isascii() and text.isprintable()
            rows.append((screen, f'{name}+{p:x}', text))
    for screen, texts in {
        'Main':['HP 999/999 INNATE', 'WWWWWW', 'Mimimi'],
        'Status':['MAG. 999', 'M.RES. 111', 'STR. 999   ACC. 999   MAG. 999'],
        'Equipment':['MGC. 111 M.DEF. 999', 'Made out of mythril silver.'],
        'Items':['MMMMMMMMMMMM  99', 'IIIIIIIIIIII  1'],
        'Elements':['Auto Allocate 99', 'Fill Blanks 99'],
        'Profile':['MMMMMM', 'Illia', 'WWW WWW'],
        'Controller':['Left stick / Right stick', 'START button   SELECT button'],
        'Customize':['Custom Window Frame', 'Configuration 99'],
        'Memory card':['99:59:59', 'Slot 2  Block# 15', '000:00:00']}.items():
        rows.extend((screen,'stress',t) for t in texts)
    return rows


def mask(font, ch, role, scale, batched=False):
    w, rects = run(font,ch,role,scale,True,batched)
    return w, {(i,j) for x,y,a,b in rects for i in range(x,x+a) for j in range(y,y+b)}


def verify(main, old, font, code, gfx, *, expected=None):
    from test_alphabet import check_alphabet
    assert font == (candidate(main,old,112) if expected is None else expected)
    check_alphabet(main, old, font, code, gfx, version=112)
    forms = {(r,c):original(font,r,c) for r in (0,1) for c in map(chr,range(32,127))}
    small, normal = single(font,6), single(font,8)
    assert not inspect(forms,small,normal)
    print('11,904 letter/digit shapes checked for connected strokes, counters and cross-phase identity')
    reference = {r:{c:mask(font,c,r,8)[1] for c in ALNUM} for r in (0,1)}
    for role in (0,1):
        for s in range(6,18):
            for batched in (False, True):
                steps = small if s<8 else normal
                for c in ALNUM:
                    width, pts = mask(font,c,role,s,batched)
                    assert width == steps[index(role,c)+3]*s//8
                    assert topology(frozenset(pts)) == topology(frozenset(reference[role][c]))
                    if role==0 and s==11 and c.isdigit():
                        # Independent endpoint computation for the 8-pixel cell.
                        expected = {(i,j) for x,b,y,h in forms[role,c]
                                    for i in range(min(x*11//8,6),min(b*11//8,7))
                                    for j in range(y,y+h)}
                        assert pts == expected and max(i for i,j in pts)<7
                    else:
                        compare(font,forms,steps,role,c,s,batched)
                for t in ('87','26','20','1A','A1',' 9','90','09','999','HP 243/243'):
                    compare(font,forms,steps,role,t,s,batched)
    print('2,976 isolated alphanumerics and 480 multi-character controls passed')
    for mode in (False, True):
        for ch in string.digits:
            for s in (10,11):
                _, pts = mask(font,ch,0,s,mode)
                assert max(i for i,j in pts)<7
    count=0
    for i,(_,_,t) in enumerate(corpus(main,old,code,gfx)[len(samples(main,old,code,gfx)):]):
        for r in (0,1):
            for s in range(6,11):
                compare(font, forms, small if s<8 else normal, r, t, s, bool((i+r+s)%2))
                count+=1
    print(count,'additional string traces passed')
