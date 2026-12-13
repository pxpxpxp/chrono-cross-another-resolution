"""Build and re-read the private zip. No source images or disc output."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys,zlib

from ps1_tracking import STEM
import verify_r11

ROOT = Path(__file__).resolve().parent
NAME = STEM.split('_Disc')[0].format(11)


def package(r6,r11,chart,out):
    assert chart.name=='Chrono_Cross_R11_Elements.png'
    old = (r6/'README.txt').read_text()
    install = old[old.index('Installation'):old.index('Evidence and limits')]
    install = install.replace('R6 inherits two inferred source sectors from R5.',
        'R11 relies on inferred sectors 934, 935 and 953.').replace('verify_r6','verify_r11')
    install = install.replace('both inferred sectors','all three inferred sectors')
    note = """CHRONO CROSS  /  ANOTHER RESOLUTION
PS1 Layout R11  /  US 240p  /  PRIVATE TEST

Assigned Elements
R11 tests full-height level signs and quantities beside assigned
Elements. The right-side x5 beside Tablet should be easier to read.
The separate small badge before Tablet is unchanged. R10 spacing,
native glyphs and the lowercase t correction carry forward.

"""+install+"""Evidence and limits
Both US patches reproduced. Two readers agreed on synthetic data.
The upper crops show archived stock and 0.999e. The R10 and R11
panels are host projections. Actual packet type, fades, disabled
colors, clean sectors, timings, menu returns and hardware are open.
Keep R10 and R4. Use the verifier before patching.

Check the assigned list at the top and bottom. Compare Tablet x5,
two-digit counts, positive and negative levels, pink selection,
disabled entries, transitions and scrolling on both Elements pages.
Check other menus and repeated returns to the field on 2 MB and 8 MB,
both US discs. Stop on a failed checksum, hang or missing text.

The CSV lists projected bright pixels and exclusive bounds. IDs 1
and 2 are plus and minus. IDs 4 and 6 are level digits 2 and 4.
IDs 10 and 16 are the multiplication sign and quantity 5.

https://github.com/pxpxpxp/chrono-cross-another-resolution/blob/0888-ps1-layout-symbols/archive/2026-12-02-0888-source/PS1_SYMBOLS.md
"""
    files = {'README.txt':note.encode(),chart.name:chart.read_bytes(),
             'verify_r11.py':Path(verify_r11.__file__).read_bytes()}
    for name in ('ps1-r11-host.txt','ps1-r11-examples.csv'):
        files[name] = (ROOT/name).read_bytes()
    cues = []
    for d in (1,2):
        name = STEM.format(11,d)
        p = (r11/name).read_bytes()
        assert sha256(p).hexdigest()==verify_r11.DISCS[d][1]
        assert zlib.crc32(p[:-4])==int.from_bytes(p[-4:],'little')
        assert verify_r11.DISCS[d][0] in note
        files[name] = p
        cue = Path(name).with_suffix('.cue').name
        files[cue] = (r6/cue.replace('_R11_','_R6_')).read_bytes().replace(b'_R6_',b'_R11_')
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
