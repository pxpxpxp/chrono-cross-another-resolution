"""Build and re-read the private zip. No source images or disc output."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys,zlib

from ps1_tracking import STEM
import verify_r10

ROOT = Path(__file__).resolve().parent
NAME = STEM.split('_Disc')[0].format(10)


def package(r6,r10,chart,out):
    assert chart.name=='Chrono_Cross_R10_Elements.png'
    old = (r6/'README.txt').read_text()
    install = old[old.index('Installation'):old.index('Evidence and limits')]
    install = install.replace('R6 inherits two inferred source sectors from R5.',
        'R10 relies on inferred sectors 934, 935 and 953.').replace('verify_r6','verify_r10')
    install = install.replace('both inferred sectors','all three inferred sectors')
    note = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R10  /  US 240p  /  PRIVATE TEST

Elements
The Consumable tag moves up one active row in the Use information
panel. The change separates it from the first description line.
The private R9 layout and native glyphs otherwise remain intact.

"""+install+"""Evidence and limits
Both builds reproduced. Two readers agreed on synthetic sources.
The comparison shows archived stock footage and host projections.
Clean input sectors, emulator, disc changes and hardware are unverified.
Run the included verifier before applying the patches. Keep R9 and R4.

Check Tablet, other consumables, two-line descriptions, level symbols,
targets, a long inventory and selected pink text. Use backup saves.
Check the short roster with Razzly and Zappa at the bottom. The roster
is unchanged. Test repeated returns to field on 2 MB and 8 MB on both
US discs. Stop on a failed checksum, hang or missing text.

https://github.com/pxpxpxp/chrono-cross-another-resolution/blob/0888-ps1-layout-scroll/archive/2026-12-02-0888-source/PS1_SCROLL.md
"""
    files = {'README.txt':note.encode(),chart.name:chart.read_bytes(),
             'verify_r10.py':Path(verify_r10.__file__).read_bytes()}
    for name in ('ps1-r10-host.txt','ps1-r10-tablet.csv','ps1-r10-tablet-gaps.csv',
                 'ps1-r9-scroll.csv','ps1-r9-actions.csv','ps1-r9-pink.csv'):
        files[name] = (ROOT/name).read_bytes()
    cues = []
    for d in (1,2):
        name = STEM.format(10,d)
        p = (r10/name).read_bytes()
        assert sha256(p).hexdigest()==verify_r10.DISCS[d][1]
        assert zlib.crc32(p[:-4])==int.from_bytes(p[-4:],'little')
        assert verify_r10.DISCS[d][0] in note
        files[name] = p
        cue = Path(name).with_suffix('.cue').name
        files[cue] = (r6/cue.replace('_R10_','_R6_')).read_bytes().replace(b'_R6_',b'_R10_')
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
