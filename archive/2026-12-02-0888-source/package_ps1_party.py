"""Assemble private R9 tests outside the project using the prior US cue layout."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import sys,zlib

from test_ps1_party_disc import DIGEST
from ps1_controller import STEM,DISCS

ROOT=Path(__file__).resolve().parent


def package(r6,r9,chart,out):
    stem=STEM.split('_Disc')[0].format(9)
    path=out/(stem+'_Both_Discs.zip')
    readme=(r6/'README.txt').read_text()
    install=readme[readme.index('Installation'):readme.index('Evidence and limits')]
    readme="""CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R9  /  US 240p  /  PRIVATE TEST

Party stats
The M.RES. label now has the same offset on Main, Status and
Equipment. It moves one native column left on Main and one right
on the other two layouts. No digit, glyph, code or baseline change.
R8 memory prompts, R7 Controller, R6 Items and R5 tracking remain.

"""+install.replace('R6','R9').replace('verify_r6','verify_r9')+"""Verification and limits
Both disc patches reproduced. Two independent BPS readers agreed
on synthetic sources. The chart compares archived original samples
with projected R8 and R9 text. No verified clean disc, emulator or
hardware tests were available. Use the included verifier first.

Check M.RES. after a two-digit AGL and before values 20 to 39.
Compare Main, Status and Equipment with R8. Check HP and INNATE,
submenu transitions and repeated returns to field on both discs.
Use disposable saves. Try both 2 MB and 8 MB and a disc change.
Keep the private R8 and R4 fallbacks separately.

Source and results
https://github.com/pxpxpxp/chrono-cross-another-resolution/blob/0888-ps1-layout-party/archive/2026-12-02-0888-source/PS1_PARTY_INK.md
"""
    files={'README.txt':readme.encode(),chart.name:chart.read_bytes(),
           'verify_r9.py':(r9/'verify_r9.py').read_bytes()}
    assert chart.name=='Chrono_Cross_R9_Party.png'
    for record in sorted(ROOT.glob('ps1-r9-*')):
        assert record.suffix in ('.csv','.txt')
        files[record.name]=record.read_bytes()
    cues=[]
    for disc in (1,2):
        name=STEM.format(9,disc)
        data=(r9/name).read_bytes()
        assert sha256(data).hexdigest()==DIGEST[disc]
        assert DIGEST[disc].encode() in files['verify_r9.py']
        assert DISCS[disc][0].encode() in files['README.txt']
        assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
        files[name]=data
        cue=Path(name).with_suffix('.cue').name
        files[cue]=(r6/cue.replace('_R9_','_R6_')).read_bytes().replace(b'_R6_',b'_R9_')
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
