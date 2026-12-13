"""Assemble private R8 tests outside the project using the prior US cue layout."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import sys,zlib

from test_ps1_card_disc import DIGEST
from ps1_controller import STEM,DISCS

ROOT=Path(__file__).resolve().parent


def package(r6,r8,chart,out):
    stem=STEM.split('_Disc')[0].format(8)
    path=out/(stem+'_Both_Discs.zip')
    readme=(r6/'README.txt').read_text()
    install=readme[readme.index('Installation'):readme.index('Evidence and limits')]
    readme="""CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R8  /  US 240p  /  PRIVATE TEST

Memory card
The original US SAVE DATA and LOAD DATA prompts return to their
original starting position and length. Only these two message
records change. R7 Controller titles, R6 Items, R5 tracking and
R4 sampling are unchanged.

"""+install.replace('R6','R8').replace('verify_r6','verify_r8')+"""Verification and limits
Both disc patches reproduced. Two independent BPS readers agreed
on synthetic sources. The chart compares archived original samples
with estimated R8 lettering. No verified clean disc, emulator or
hardware tests were available. Use the included verifier first.

Compare the memory prompts, slot selection, confirmation, Back and
repeated returns to field with R7. Check the Q in Quill and Papyrus,
the Elements sort menu, Controller and long item descriptions.
Use disposable saves. Check both RAM sizes (2 MB and 8 MB) and US
discs, including a disc change. Keep R7 and R4 separately.

Source and results
https://github.com/pxpxpxp/chrono-cross-another-resolution/blob/0888-ps1-layout-card/archive/2026-12-02-0888-source/PS1_CARD.md
"""
    files={'README.txt':readme.encode(),chart.name:chart.read_bytes(),
           'verify_r8.py':(r8/'verify_r8.py').read_bytes()}
    assert chart.name=='Chrono_Cross_R8_Memory_Card.png'
    for record in sorted(ROOT.glob('ps1-r8-*')):
        assert record.suffix in ('.csv','.txt')
        files[record.name]=record.read_bytes()
    cues=[]
    for disc in (1,2):
        name=STEM.format(8,disc)
        data=(r8/name).read_bytes()
        assert sha256(data).hexdigest()==DIGEST[disc]
        assert DIGEST[disc].encode() in files['verify_r8.py']
        assert DISCS[disc][0].encode() in files['README.txt']
        assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
        files[name]=data
        cue=Path(name).with_suffix('.cue').name
        files[cue]=(r6/cue.replace('_R8_','_R6_')).read_bytes().replace(b'_R6_',b'_R8_')
        assert name.replace('.bps','.bin').encode() in files[cue]
        cues.append(cue)
    files[stem+'.m3u']=('\r\n'.join(cues)+'\r\n').encode()
    files['SHA256SUMS.txt']=''.join(sha256(v).hexdigest()+'  '+k+'\n'
                                      for k,v in sorted(files.items())).encode()
    with ZipFile(path,'x') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,12,13,0,0,0)),v,compress_type=ZIP_DEFLATED)
    with ZipFile(path) as z:
        assert z.testzip() is None and set(z.namelist())==set(files)
        assert all(z.read(k)==v for k,v in files.items())
    print(path.name,sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    package(*map(Path,sys.argv[1:]))
