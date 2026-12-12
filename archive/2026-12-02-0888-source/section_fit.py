"""Type 122. Align three Equipment headings and reconnect the detached plural."""
from struct import unpack_from

from build_party_hp import source_sector
from party_spacing import PAYLOAD, SECTOR_SIZE, projection, require

# Only change X. All three edits are in the two sectors with independent
# parity evidence for the existing M.RES. changes.
HEADINGS = {
    0x3de4: (32,-2,0x202b,0x36b6,46,12,12),
    0x4014: (33,-2,0x0883,0x36b6,71,11,12),
    0x47e0: (32,-2,0x202b,0x36b6,46,12,12),
}


def recover(base, graphics):
    """Extend the partial clean source for these two graphics sectors only."""
    read = projection(base.patch, base.commands)
    for index, x in ((7,780),(8,240)):
        start = index * PAYLOAD
        block = graphics[start:start+PAYLOAD]
        require(block[x:x+6] == bytes.fromhex('70003f009773'), 'Missing M.RES. record')
        target = (1068+index)*SECTOR_SIZE
        evidence = [read(target+i) for i in range(2072,SECTOR_SIZE)]
        require(None not in evidence[:4] and sum(b is not None for b in evidence[4:]) >= 30,
                'Insufficient parity evidence')
        base.source.known[1056+index] = source_sector(block, [(x,114)])
        require(base.read(target+16,SECTOR_SIZE-16) == source_sector(block,[])[16:],
                'Direct graphics differ from cached graphics')


def sections(sprites, sectors):
    out = bytearray(sprites)
    for pos, record in HEADINGS.items():
        require(unpack_from('<hhHHBBH',sprites,pos) == record, 'Unexpected title')
        out[pos] = 35
        for sector, start in ((1068,0),(5113,0x43c10)):
            require(sectors.payload(sector,start+pos,1,bytes([35])) == sprites[pos:pos+1],
                    'Unexpected title origin')
    return bytes(out)
