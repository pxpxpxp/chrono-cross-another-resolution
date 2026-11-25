"""Reproduce the experimental 0.999L BPS pair from verified 0.999k BPS inputs."""
import argparse
import hashlib
from pathlib import Path


import bisect
import struct
import zlib

def number(b,p):
    n,s=0,1
    while p<len(b):
        x=b[p];p+=1;n+=(x&127)*s
        if x&128:return n,p
        s*=128;n+=s
    raise ValueError("short BPS number")
def enc(n):
    assert n>=0
    out=bytearray()
    while n>=128:
        out.append(n&127);n=(n>>7)-1
    out.append(n|128)
    return bytes(out)
def parse(b):
    assert b[:4]==b'BPS1' and zlib.crc32(b[:-4])==struct.unpack_from('<I',b,len(b)-4)[0]
    s,p=number(b,4);t,p=number(b,p);m,p=number(b,p);p+=m
    header=b[:p]; pos=sr=tr=0;ops=[]
    while p<len(b)-12:
        begin=p
        op,p=number(b,p);k=op&3;n=(op>>2)+1
        a=pos
        if k==1:a=p;p+=n
        if k in (2,3):
            v,p=number(b,p);x=-(v>>1) if v&1 else v>>1
            if k==2:sr+=x;a=sr;sr+=n
            else:tr+=x;a=tr;tr+=n
        assert p<=len(b)-12 and a>=0
        assert (a+n<=s if k in (0,2) else a<pos if k==3 else True)
        ops.append((pos,n,k,a,begin,p));pos+=n
    assert pos==t and p==len(b)-12
    return s,t,header,ops
def projection(b,ops):
    starts=[x[0] for x in ops]
    def byte(p):
        for _ in range(200):
            q,n,k,a,*_=ops[bisect.bisect_right(starts,p)-1]
            assert q<=p<q+n
            if k==1:return b[a+p-q]
            if k!=3:return None
            if q-a<=p-q:p=a+((p-q)%(q-a))
            else:p=a+p-q
        raise ValueError("long target-copy chain")
    return byte
def crc_delta(size, edits):
    d=zlib.crc32
    block=bytes(1<<20)
    c=z=pos=0
    for off,newxor in sorted(edits.items())+[(size,None)]:
        while off>pos:
            chunk=block[:min(len(block),off-pos)]
            c=d(chunk,c);z=d(chunk,z);pos+=len(chunk)
        if newxor is not None:
            c=d(bytes([newxor]),c);z=d(b'\0',z);pos+=1
    return c^z

def rewrite(b, header, ops, edits, get, t):
    out=bytearray(header); sr=tr=0
    def emit(k,n,a=0,lit=b''):
        nonlocal sr,tr
        if not n:return
        out.extend(enc((n-1)*4+k))
        if k==1:
            assert len(lit)==n
            out.extend(lit)
        if k in (2,3):
            d=a-(sr if k==2 else tr)
            out.extend(enc(abs(d)*2+(d<0)))
            if k==2:sr=a+n
            else:tr=a+n
    keys=sorted(edits)
    done=set()
    for p,n,k,a,i,j in ops:
        local={q:edits[q] for q in keys[bisect.bisect_left(keys,p):bisect.bisect_left(keys,p+n)]}
        done.update(local)
        if k==3:
            for q in keys[bisect.bisect_left(keys,a):bisect.bisect_left(keys,a+n)]:
                target=p+q-a
                if target not in local:
                    old=get(target)
                    assert old is not None
                    local[target]=old
        if not local:
            if k<2:
                out.extend(b[i:j]);continue
            emit(k,n,a);continue
        if k==1:
            lit=bytearray(b[a:a+n])
            for q,v in local.items():lit[q-p]=v
            emit(1,n,lit=lit)
        else:
            cur=p
            for q,v in sorted(local.items()):
                emit(k,q-cur,a+cur-p)
                emit(1,1,lit=bytes([v]));cur=q+1
            emit(k,p+n-cur,a+cur-p)
    assert done==set(edits)
    sc,tc=struct.unpack_from('<II',b,len(b)-12)
    xor={}
    for q,v in edits.items():
        old=get(q);assert old is not None
        xor[q]=v^old
    out.extend(struct.pack('<II',sc,tc^crc_delta(t,xor)))
    out.extend(struct.pack('<I',zlib.crc32(out)))
    return bytes(out)


SECTOR_SIZE=2352
PAYLOAD=slice(24,2072)

def lookup_tables():
    forward = [0] * 256
    reverse = [0] * 256
    edc = [0] * 256
    for byte in range(256):
        doubled = (byte << 1) ^ (0x11d if byte & 0x80 else 0)
        forward[byte] = doubled
        reverse[byte ^ doubled] = byte
        value = byte
        for _ in range(8):
            value = (value >> 1) ^ (0xd8018001 if value & 1 else 0)
        edc[byte] = value
    return forward, reverse, edc


FORWARD, REVERSE, EDC = lookup_tables()


def parity(data, major_count, minor_count, major_mult, minor_increment):
    block = major_count * minor_count
    answer = bytearray(major_count * 2)
    for major in range(major_count):
        index = (major >> 1) * major_mult + (major & 1)
        a = b = 0
        for _ in range(minor_count):
            value = data[index]
            index = (index + minor_increment) % block
            a = FORWARD[a ^ value]
            b ^= value
        a = REVERSE[FORWARD[a] ^ b]
        answer[major] = a
        answer[major + major_count] = a ^ b
    return answer


def seal(sector):
    """Regenerate the Mode 2 Form 1 sector's EDC and P/Q parity."""
    data = bytearray(sector)
    sync = b"\0" + b"\xff" * 10 + b"\0"
    if (data[:12] != sync or data[15] != 2 or
            data[16:20] != data[20:24] or data[18] & 0x20):
        raise ValueError("Expected a Mode 2 Form 1 sector")
    crc = 0
    for byte in data[16:2072]:
        crc = (crc >> 8) ^ EDC[(crc ^ byte) & 255]
    struct.pack_into("<I", data, 2072, crc)
    address = data[12:16]
    data[12:16] = bytes(4)
    data[2076:2248] = parity(data[12:2076], 86, 24, 2, 86)
    data[2248:2352] = parity(data[12:2248], 52, 43, 86, 88)
    data[12:16] = address
    return bytes(data)


PATCHES = {
    1: (
        "ad9d8e465673d89490368b542331e0db4acba7a03db2b0f2da1cced0b17b3735",
        "8a80bd7c208221d898c29da2cff4b8870c400495848c83ba3935dfde3f6f8c0c",
    ),
    2: (
        "a7f1ab301213e99419e17e535fb3b482febb6475af38a953a6c73edd411505d9",
        "a1549d2ae29bd42d83d228961d23d3eaadc7a2340ccdc1eccebf9a190e8dea14",
    ),
}

# Raw sector number, byte offset, expected immediate, new immediate.
CHANGES = (
    (109, 2048, 32, 16),  # minimum aligned bulk copy length
    (110, 316, 4, 2),    # arrival input delay
    (110, 328, 8, 4),    # arrival fade
    (5117, 1404, 8, 4),  # cached-room outgoing fade
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rebuild(blob, disc):
    old_hash, new_hash = PATCHES[disc]
    if digest(blob) != old_hash:
        raise ValueError(f"Disc {disc}: not the exact 0.999k BPS")
    source_size, target_size, header, actions = parse(blob)
    read = projection(blob, actions)
    base = bytearray(SECTOR_SIZE)
    base[1:11] = b"\xff" * 10
    base[15] = 2
    blank = seal(base)
    edits = {}
    for sector in sorted({row[0] for row in CHANGES}):
        start = sector * SECTOR_SIZE
        delta = bytearray(base)
        for _, off, old, new in (row for row in CHANGES if row[0] == sector):
            if read(start + off) != old:
                raise ValueError(f"Disc {disc}: wrong original byte at sector {sector}:{off}")
            delta[off] = old ^ new
            edits[start + off] = new
        parity = seal(delta)
        for off in range(2072, SECTOR_SIZE):
            difference = parity[off] ^ blank[off]
            if difference:
                old = read(start + off)
                if old is None:
                    raise ValueError(f"Disc {disc}: unknown original sector parity")
                edits[start + off] = old ^ difference
    if len(edits) != 118:
        raise ValueError("Unexpected patch footprint")
    output = rewrite(blob, header, actions, edits, read, target_size)
    if digest(output) != new_hash:
        raise ValueError(f"Disc {disc}: output does not match the experimental test patch")
    return output


def main():
    if not __debug__:
        raise SystemExit("Run without Python's -O flag so structural assertions stay enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc1", type=Path, help="Disc 1 0.999k BPS")
    parser.add_argument("disc2", type=Path, help="Disc 2 0.999k BPS")
    parser.add_argument("out", type=Path, help="New output directory (will not overwrite)")
    args = parser.parse_args()
    outputs = [rebuild(path.read_bytes(), disc)
               for disc, path in enumerate((args.disc1, args.disc2), 1)]
    args.out.mkdir()
    for disc, output in enumerate(outputs, 1):
        path = args.out / f"ChronoCross_0999L_UNVALIDATED_Disc{disc}.bps"
        with path.open("xb") as stream:
            stream.write(output)
        print(f"{digest(output)}  {path.name}")


if __name__ == "__main__":
    main()
