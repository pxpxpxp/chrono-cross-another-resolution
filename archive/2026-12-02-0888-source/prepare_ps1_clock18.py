"""Log sector requests in a disposable PCSX-ReARMed font trace core."""
from pathlib import Path

p=Path('libpcsxcore/cdrom.c')
s=p.read_text()
key='ret = cdra_readTrack(time);'
assert s.count(key)==1 and 'CC_CLOCK' not in s
s='#include <stdio.h>\n#include <stdlib.h>\n'+s.replace(key,key+r'''
    if (getenv("CC_CLOCK")) {
        int lba=(time[0]*60+time[1])*75+time[2]-150;
        fprintf(stderr,"READ %s %d %d\n",getenv("CC_CLOCK"),lba,ret);
    }''')
p.write_text(s)
