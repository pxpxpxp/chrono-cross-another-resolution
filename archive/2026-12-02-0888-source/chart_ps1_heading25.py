"""Matched PCSX-ReARMed views and unfiltered heading details from private wheel captures."""
from pathlib import Path
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
# Reuse the 1.5 edit's fonts, RGB565 decoder and design. No other recordings needed.
for key in ('AR_INTRO','AR_MENU','AR_SPEED','AR_OUTPUT'):
    os.environ.setdefault(key,'.')
from reel_ps1_v15 import ground, word, bracket, small, display, WHITE, GRAY, MINT, GOLD, BLUE, RULE
from test_ps1_wheel25 import compare

COLUMNS=[(48,'Original PS1','480i',GOLD),(664,'Version 1.5','240p',BLUE),
         (1280,'Heading Test','240p',MINT)]


def image(folder,key):
    return np.fromfile(folder/f'G2-{key}.raw',dtype='<u2').reshape(-1,512)


def sheet(title):
    page=ground().copy()
    d=ImageDraw.Draw(page)
    word(d,48,48,'CHRONO CROSS',30,WHITE,'b')
    word(d,298,48,'Another Resolution',30,MINT,'b')
    word(d,1872,48,'US DISC 1    /    PCSX-ReARMed    /    2 MB',25,GRAY,'m','rm')
    d.line((48,84,1872,84),fill=RULE,width=2)
    word(d,46,144,title,58,WHITE,'b')
    for x,label,mode,c in COLUMNS:
        d.rectangle((x,212,x+6,241),fill=c)
        word(d,x+21,225,label,36,c,'d')
        word(d,x+592,225,mode,29,c,'m','rm')
    return page,d


def draw(roots,out):
    compare(roots,19)
    page,d=sheet('Allocate / Use Elements')
    for (x,label,mode,c),folder in zip(COLUMNS,roots):
        frame=image(folder,42)
        page.paste(display(frame,592),(x,265))
        bracket(d,(x+406,294,x+572,319),c,7,2)
        crop=small(frame,(350,15,148,16),592,126)
        page.paste(crop,(x,755))
    d.line((48,901,1872,901),fill=RULE,width=2)
    word(d,48,957,'Seven-pixel capitals and a five-pixel x-height',46,WHITE,'b')
    word(d,48,1020,'The slash has three clear columns on each side. The underline now has its own row.',34,GRAY,'s')
    page.save(out/'Chrono_Cross_Allocate_Comparison.png')
    page,d=sheet('The six main menu headings')
    for j,sel in enumerate([41,42,43,44,45,46]):
        for (x,label,mode,c),folder in zip(COLUMNS,roots):
            f=image(folder,sel)
            crop=small(f,(339,15,155,16),592,110)
            page.paste(crop,(x,266+117*j))
    d.line((48,979,1872,979),fill=RULE,width=2)
    word(d,48,1025,'All six keep their original widths and right edge. Each detail uses the same screen coordinates.',33,GRAY,'s')
    page.save(out/'Chrono_Cross_Six_Headings.png')


if __name__=='__main__':
    assert __debug__
    *folders,output=map(Path,sys.argv[1:])
    assert len(folders)==3
    draw(folders,output)
