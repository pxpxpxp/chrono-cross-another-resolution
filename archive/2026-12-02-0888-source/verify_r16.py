"""Local source check for Another Resolution R16. Python 3, standard library, read-only."""
import argparse
import hashlib
from pathlib import Path
import zlib
import mmap

DISCS = {
    1: ('01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da',
        'deaa2a4077375ee350997e271af85523cbcb3e70edf4fe9eeb0943508a917dfc'),
    2: ('e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899',
        '82d34ecbe609657ed1ceead61b5646c9de80e2a97264c054551dcfdc7a6f13aa'),
}
TARGET = {1: '2af8d74c17af7b096689105ddb534f51964e2e57d543a5e23f3fbc1c66692fcc',
          2: '623dac5dc780e7524f095c54103c6b63a6b3a66abedbf62d87482cf5fbc96ea2'}
BLOCKS = {953:'2334235e398c2c3b336fc4359502f3033c5b20d9346366b57456500bc411d1f9',
          934:'0c770e129d0de17695d73d7d9f24081b3ea7d34f627b219cc622b3f8ff485e65',
          935:'464ab59c2e03ba674e9a5733899a44c0ad88452f619a30e81f74e1fd55d21eb4'}


def check_sectors(f):
    for sector,digest in BLOCKS.items():
        f.seek(sector*2352+16)
        if hashlib.sha256(f.read(2336)).hexdigest()!=digest:
            raise ValueError(f'LBA {sector} differs from the verified R16 input. Keep R15 as a fallback.')


def stream_hash(source,patch):
    """Replay the two pinned, sector-bounded R16 BPS streams. Never write a BIN."""
    if patch[:4]!=b'BPS1' or zlib.crc32(patch[:-4])!=int.from_bytes(patch[-4:],'little'):
        raise ValueError('BPS header or patch CRC mismatch')
    end=len(patch)-12
    offset=4

    def number():
        nonlocal offset
        value=0
        for shift in range(0,64,7):
            if offset>=end:
                raise ValueError('Truncated BPS number')
            byte=patch[offset]
            offset+=1
            value+=(byte&127)<<shift
            if byte&128:
                return value
            value+=128<<shift
        raise ValueError('Oversized BPS number')

    size,target,metadata=number(),number(),number()
    start=offset+metadata
    if size!=len(source) or target%2352 or start>end:
        raise ValueError('BPS size mismatch')

    def actions():
        nonlocal offset
        offset=start
        pos=0
        cursor=[0,0,0,0]
        while offset<end:
            token=number()
            mode,count=token&3,(token>>2)+1
            ref=pos
            if mode==1:
                ref=offset
                offset+=count
            elif mode>=2:
                delta=number()
                ref=cursor[mode]+(delta>>1)*(-1 if delta&1 else 1)
                cursor[mode]=ref+count
            if (ref<0 or pos%2352+count>2352 or pos+count>target or offset>end
                    or (mode in (0,2) and ref+count>size)
                    or (mode==3 and (ref+count>pos or ref%2352+count>2352))):
                raise ValueError('Unexpected R16 copy or sector boundary')
            yield pos,mode,ref,count
            pos+=count
        if pos!=target:
            raise ValueError('Incomplete BPS target')

    # Retain only the target sectors needed by later copies.
    cache={ref//2352:bytearray(2352) for pos,k,ref,n in actions() if k==3}
    digest=hashlib.sha256()
    crc=0
    for pos,k,ref,n in actions():
        if k==3:
            sector,i=divmod(ref,2352)
            piece=cache[sector][i:i+n]
        else:
            piece=(patch if k==1 else source)[ref:ref+n]
        if len(piece)!=n:
            raise ValueError('Truncated input')
        sector,i=divmod(pos,2352)
        if sector in cache:
            cache[sector][i:i+n]=piece
        crc=zlib.crc32(piece,crc)
        digest.update(piece)
    return crc,digest.hexdigest()


def verify(path,disc):
    clean,patch=DISCS[disc]
    patch_file=Path(__file__).with_name(f'Chrono_Cross_PS1_Layout_240p_R16_Disc{disc}.bps')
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
        with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as source:
            output_crc,output_sha=stream_hash(source,data)
        if output_sha!=TARGET[disc]:
            raise ValueError('Output SHA-256 mismatch')
        if output_crc!=int.from_bytes(data[-8:-4],'little'):
            raise ValueError(f'Disc {disc} target CRC mismatch. Keep R15 as a fallback.')
    print(f'Disc {disc} passed clean and patch hashes, sector checks and full output CRC.')
    print(f'Expected patched Disc {disc} SHA-256  {output_sha}')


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
