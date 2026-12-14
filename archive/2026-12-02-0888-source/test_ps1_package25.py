"""Validate the 1.5 Heading Test ZIP, references, standalone patches and read-only verification."""
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys

from package_ps1_heading25 import DISC, FILENAME, PATCHES, SOURCE, TARGETS, TITLE, package


def test(build, candidate, one, two):
    with TemporaryDirectory() as temp:
        root = Path(temp)
        repeat = root / FILENAME
        package(build, repeat)
        assert candidate.name == FILENAME and candidate.read_bytes() == repeat.read_bytes()
        print('The package reproduced byte for byte.')
        with ZipFile(candidate) as new:
            assert new.testzip() is None
            names = {'README.txt', 'verify.py', 'SHA256SUMS.txt', TITLE + '.m3u'}
            cues = new.read(TITLE + '.m3u').decode('ascii').splitlines()
            assert cues == [DISC.format(disc=d) + '.cue' for d in (1, 2)]
            for d, cue in enumerate(cues, 1):
                stem = DISC.format(disc=d)
                names.update([cue, stem + '.bps'])
                assert new.read(cue).decode('ascii').splitlines() == [
                    f'FILE "{stem}.bin" BINARY', '  TRACK 01 MODE2/2352', '    INDEX 01 00:00:00']
                assert (stem + '.bin').encode() in new.read('README.txt')
                data = new.read(stem + '.bps')
                assert data == (build / SOURCE.format(disc=d)).read_bytes()
                assert sha256(data).hexdigest() == PATCHES[d]
                print(f'Disc {d} Heading Test BPS', sha256(data).hexdigest())
            assert sorted(new.namelist()) == sorted(names)
            manifest = ''.join(f'{sha256(new.read(n)).hexdigest()}  {n}\n'
                               for n in sorted(names - {'SHA256SUMS.txt'}))
            assert manifest.encode() == new.read('SHA256SUMS.txt')
            for name in names:
                if not name.endswith('.bps'):
                    assert all(x not in new.read(name) for x in (b'R23', b'R24', b'R25'))
            new.extractall(root)
        print('Eight unique entries. CRC, manifest, playlist order and both cue targets passed.')
        command = [sys.executable, '-B', str(root / 'verify.py')]
        result = run(command + [one,two], check=True, capture_output=True, text=True)
        assert all(target in result.stdout for target in TARGETS.values())
        print(result.stdout, end='')
        assert not list(root.glob('*.bin'))
        result = run(command + [two,one], capture_output=True, text=True)
        assert result.returncode and 'Clean US Disc 1 hash mismatch' in result.stderr
        # Only invalidate the temporary test copy.
        (root / (DISC.format(disc=1) + '.bps')).write_bytes(b'BPS1')
        result = run(command + [one,two], capture_output=True, text=True)
        assert result.returncode and 'Unexpected BPS file for disc 1' in result.stderr
        print('Checker rejected reversed discs and a damaged patch.')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    test(*map(Path,sys.argv[1:]))
