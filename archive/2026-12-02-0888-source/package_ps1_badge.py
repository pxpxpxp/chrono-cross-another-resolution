"""Build and re-read the private zip. No source images or disc output."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys,zlib

from ps1_tracking import STEM
import verify_r12

ROOT = Path(__file__).resolve().parent
NAME = STEM.split('_Disc')[0].format(12)


def package(r6,r12,chart,out):
    assert chart.name=='Chrono_Cross_R12_Badge.png'
    old = (r6/'README.txt').read_text()
    install = old[old.index('Installation'):old.index('Evidence and limits')]
    install = install.replace('R6 inherits two inferred source sectors from R5.',
        'R12 relies on inferred sectors 934, 935 and 953.').replace('verify_r6','verify_r12')
    install = install.replace('both inferred sectors','all three inferred sectors')
    note = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R12  /  US 240p  /  PRIVATE TEST

Elements quantity badge
R12 selects even rows on the single-sample x1 badge before Tablet.
The native center dot is visible again in the model. No new drawing
packets. R11 right-side quantities, R4 native letters, R5 lowercase t
and all name origins carry forward. This is an experimental pair.

"""+install+"""Evidence and limits
The chart compares archived original 480i samples with R11 and R12
host models. Transparent texels use a solid backdrop. Check the actual
cross, numeral, edges and tint on both lists and Use, scrolling from
top to bottom. Check disabled and neutral colors, fades and the
existing right-side x5. Confirm the two-dot outer rows and the center
read as a cross at 640 x 240. Keep R11 and R4 available.

Header offsets in the log are separate host trials. This build keeps
the original placement. Inspect Single Ally over black and blue and
the bottom of a full party roster. Verify menu speed, repeated returns,
disc changes and memory card behavior with 2 MB and 8 MB. Live emulator,
hardware and clean disc checks are pending. Stop on hangs or missing text.

https://github.com/pxpxpxp/chrono-cross-another-resolution/blob/0888-ps1-layout-badge/archive/2026-12-02-0888-source/PS1_BADGE.md
"""
    files = {'README.txt':note.encode(),chart.name:chart.read_bytes(),
             'verify_r12.py':Path(verify_r12.__file__).read_bytes()}
    for name in ('ps1-r12-host.txt','ps1-r12-badge.csv'):
        files[name] = (ROOT/name).read_bytes()
    cues = []
    for d in (1,2):
        name = STEM.format(12,d)
        p = (r12/name).read_bytes()
        assert sha256(p).hexdigest()==verify_r12.DISCS[d][1]
        assert zlib.crc32(p[:-4])==int.from_bytes(p[-4:],'little')
        assert verify_r12.DISCS[d][0] in note
        files[name] = p
        cue = Path(name).with_suffix('.cue').name
        files[cue] = (r6/cue.replace('_R12_','_R6_')).read_bytes().replace(b'_R6_',b'_R12_')
        assert name.replace('.bps','.bin').encode() in files[cue]
        cues.append(cue)
    files[NAME+'.m3u'] = ('\r\n'.join(cues)+'\r\n').encode()
    files['SHA256SUMS.txt'] = ''.join(sha256(v).hexdigest()+'  '+k+'\n'
                                      for k,v in sorted(files.items())).encode()
    path = out/(NAME+'_Both_Discs.zip')
    with ZipFile(path,'x') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,12,13,0,0,0)),v,compress_type=ZIP_DEFLATED)
    with ZipFile(path) as z:
        assert z.testzip() is None and set(z.namelist())==set(files)
        assert all(z.read(k)==v for k,v in files.items())
    print(path.name,sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    package(*map(Path,sys.argv[1:]))
