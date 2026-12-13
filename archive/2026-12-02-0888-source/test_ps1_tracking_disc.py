"""Bound R5 changes, including the independent synthetic full-stream CRC difference."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import sys

from build_equipment_spacing import Sectors, Target
from native_items import graphics
from party_spacing import PAYLOAD, decoded_overlay, SOURCE_CRC
from ps1_tracking import Inferred, START, STOP, STEM, R4, adjust, EDITS
from test_menu_type import replay
from test_origins import modules
from test_party_hp import GeneratedSource
from build_party_hp import BASE, resources


def test(old,new,lighter,disc):
    p=(old/STEM.format(4,disc)).read_bytes()
    data=(new/STEM.format(5,disc)).read_bytes()
    assert sha256(p).hexdigest()==R4[disc] and int.from_bytes(data[-12:-8],'little')==SOURCE_CRC[disc]
    original=modules(p)
    installed=modules(data)
    assert original[:3]==installed[:3] and graphics(p)==graphics(data)
    assert installed[3]==adjust(original[3])
    assert {BASE+i for i in range(0,len(original[3]),4)
            if original[3][i:i+4]!=installed[3][i:i+4]}==set(EDITS)
    partial=Inferred(p,original[3])
    source=resources(lighter.read_bytes())[0].source
    source.known.update(partial.known)
    src=GeneratedSource(source)
    a,b=Target(src,p),Target(src,data)
    print('US disc',disc,sha256(data).hexdigest())
    changed=replay(a,b)
    prior,now=Sectors(a),Sectors(b)
    allowed={36,944,945,5125,5126}
    for s in (944,5125):
        assert now.payload(s,0,STOP-START)==installed[3][START:STOP]
    for idx in (6184,6188):
        lo,hi=unpack_from('<II',now.payload(24,4*idx,8))
        start,end=lo&0x7fffff,hi&0x7fffff
        assert now.payload(24,idx*4,3)==prior.payload(24,idx*4,3)
        assert now.payload(24,idx*4+4,4)==prior.payload(24,idx*4+4,4)
        allowed.update(range(start+2,end))
        zipped=now.payload(start,4096,(end-start)*PAYLOAD-4096)
        used=(int.from_bytes(zipped[:4],'little')+7)&~7
        assert len(zipped)-used==(lo>>24)*8 and not any(zipped[used:])
        assert decoded_overlay(zipped,len(installed[3]),True)[0]==installed[3]
    assert changed<=allowed
    print('Direct, cached, and both staged copies agree. Inferred clean LBAs 934 and 935. Real source and runtime unverified.')


if __name__=='__main__':
    for disc in (1,2):
        test(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[2+disc]),disc)
