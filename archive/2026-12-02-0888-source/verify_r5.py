"""Optional local source check for Another Resolution R5. Python 3, standard library, read-only."""
import argparse
import hashlib
from pathlib import Path
import zlib

DISCS = {
    1: ('01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da',
        '607cead66915e247dd4887d138c4a0f7fdf489ad2710c743833d02e5922ef585'),
    2: ('e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899',
        '9bc74d2fd0500349f604c6f9f7bbcd79b48a4dfafe44bddbf42b3068a835c47d'),
}
BLOCKS = {934:'0c770e129d0de17695d73d7d9f24081b3ea7d34f627b219cc622b3f8ff485e65',
          935:'464ab59c2e03ba674e9a5733899a44c0ad88452f619a30e81f74e1fd55d21eb4'}


def check_sectors(f):
    for sector,digest in BLOCKS.items():
        f.seek(sector*2352+16)
        if hashlib.sha256(f.read(2336)).hexdigest()!=digest:
            raise ValueError(f'LBA {sector} differs from the reconstructed R5 input. Keep R4.')


def verify(path,disc):
    clean,patch=DISCS[disc]
    patch_file=Path(__file__).with_name(f'Chrono_Cross_PS1_Layout_240p_R5_Disc{disc}.bps')
    data=patch_file.read_bytes()
    if hashlib.sha256(data).hexdigest()!=patch:
        raise ValueError(f'Unexpected BPS file for disc {disc}')
    digest=hashlib.sha256()
    crc=0
    with path.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):
            digest.update(block)
            crc=zlib.crc32(block,crc)
        if digest.hexdigest()!=clean or crc!=int.from_bytes(data[-12:-8],'little'):
            raise ValueError(f'Clean US Disc {disc} hash mismatch. Check file and disc order.')
        check_sectors(f)
    print(f'Disc {disc} passed input SHA-256, BPS hash, source CRC and both sector comparisons.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('disc1',type=Path)
    cli.add_argument('disc2',type=Path)
    args=cli.parse_args()
    try:
        verify(args.disc1,1)
        verify(args.disc2,2)
    except (OSError,ValueError) as exc:
        cli.error(str(exc))
    print('Inputs checked. Apply each patch directly to its corresponding clean US BIN.')
