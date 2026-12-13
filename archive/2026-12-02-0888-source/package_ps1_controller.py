"""Assemble private R7 tests outside the project using the prior US cue layout."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import sys,zlib

from test_ps1_controller_disc import DIGEST
from ps1_controller import STEM,DISCS

ROOT=Path(__file__).resolve().parent


def package(r6,r7,chart,out):
    stem=STEM.split('_Disc')[0].format(7)
    path=out/(stem+'_Both_Discs.zip')
    readme=(r6/'README.txt').read_text()
    install=readme[readme.index('Installation'):readme.index('Evidence and limits')]
    readme="""CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R7  /  US 240p  /  PRIVATE TEST

Controller
Five original US messages return in the Field and Battle menus,
including both screen titles. The change also affects the repeated
Cancel action for R3. Field and Battle retain their original anchors.
R6 Items, R5 tracking, the original artwork and code remain intact.

"""+install.replace('R6','R7').replace('verify_r6','verify_r7')+"""Verification and limits
Two builds of both patches agreed. Two readers agreed on synthetic
outputs. The chart shows archived 480i panels and estimated title
pixels from host traces. No live R7 image or hardware result.

Keep R6 for Controller comparisons and R4 as the fallback if the
two inferred source sectors fail validation. Check Field and Battle,
both analog states, the small mark by the closing parenthesis,
cursor motion, button remapping, horizontal arrow clearance and
repeated returns to field. Test both discs on 2 MB and 8 MB, with
save/load and disc change before promotion.

Source and results
https://github.com/pxpxpxp/chrono-cross-another-resolution/blob/0888-ps1-layout-controller/archive/2026-12-02-0888-source/PS1_CONTROLLER.md
"""
    files={'README.txt':readme.encode(),chart.name:chart.read_bytes(),
           'verify_r7.py':(r7/'verify_r7.py').read_bytes()}
    assert chart.name=='Chrono_Cross_R7_Controller.png'
    for record in sorted(ROOT.glob('ps1-r7-*')):
        assert record.suffix in ('.csv','.txt')
        files[record.name]=record.read_bytes()
    cues=[]
    for disc in (1,2):
        name=STEM.format(7,disc)
        data=(r7/name).read_bytes()
        assert sha256(data).hexdigest()==DIGEST[disc]
        assert DIGEST[disc].encode() in files['verify_r7.py']
        assert DISCS[disc][0].encode() in files['README.txt']
        assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
        files[name]=data
        cue=Path(name).with_suffix('.cue').name
        files[cue]=(r6/cue.replace('_R7_','_R6_')).read_bytes().replace(b'_R6_',b'_R7_')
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
