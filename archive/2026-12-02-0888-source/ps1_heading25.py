"""Shared WIND section headings for the US 1.5 base. Only for verified private inputs."""
from pathlib import Path
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from struct import pack, pack_into, unpack_from, iter_unpack
import sys
from audit_hp_spacing import repack
from build_menu_type import MAIN_COPIES, CHECK_LOAD, stage, load_t3, replace
from build_ps1_layout import BASE, DETAIL
from party_spacing import decoded_overlay, require, PAYLOAD
from ps1_asm import assemble
from ps1_margins import modules
from ps1_headings import PAGES, TABLES, STEM, Sectors, Target, compose, staged, verify_mapping
from verify_r24 import DISCS, check_sectors, stream_hash

ART='d93869c91c42de61dc99f0062dbf9ec0236319359dafda41c3c796db44db82c0'
TABLE='8194de22095c719b233acbac75e9756b6641e2cf3056e3e493fdd2e22610cd3b'
MAIN='0b47ebba56bd4a4ffef9db34efb625a1c2b41a7f1d5ad834e2881f4ad0260f7d'
CODE='7756767cb0929a4cb7e9092dd6eb1ed369fc0aef80f57f1dd9f351462234ed63'
# Shared metrics in progressive rows. Last two rows are clearance and rule.
CAP=7
BODY=5
HEIGHT=CAP+2
RULE=9
PIXELS=0x8ea4+76
# Local columns measured on the joined US words. Retain the native widths,
# anchors, original palette and page. The final n needs two empty rows above it.
# Pieces in visual order (descriptor offset, U, V, width, original height).
HEADINGS={
 5: ('Current Party Member',(0,8,15,20,25,32,39,47,54,61,66,71,80,89,95,104,111,117),
     ((0x34a0,8,75,123,10),)),
 41: ("Member's Condition",(0,9,15,24,31,37,43,47,55,62,69,76,84,87,92,96,103),
      ((0x3a70,8,85,109,10),)),
 42: ('Allocate / Use Elements',(1,9,12,15,22,28,35,40,49,59,67,73,83,90,93,100,108,114,121,126),
      ((0x3a8c,112,95,114,10),(0x3a80,186,76,19,9))),
 43: ('Change Equipment',(0,7,14,21,28,35,44,51,58,65,69,76,84,90,97),
      ((0x3a9c,8,95,103,10),)),
 44: ('Key Items',(1,8,15,24,27,32,39,47),((0x3aac,132,75,53,10),)),
 45: ('Configuration',(0,8,14,21,27,30,36,44,49,56,61,64,71),
      ((0x3abc,183,58,71,10),(0x3ac8,247,51,8,7))),
 46: ('MEMORY CARD Operations',(1,10,17,26,34,42,52,59,68,76,86,94,100,107,112,119,124,127,134,141),
      ((0x3ad8,118,85,83,10),(0x3ae4,177,20,64,10)))}

# Hand-fit the original shapes once per letter. Hex digits select existing
# WIND shades. Preserve the original narrow l, open e and broad M shoulders.
HINTS={
 'A':'00aea00 06e7e60 0bb0bb0 4e505e4 9eddde9 cd000cc f70008f',
 'C':'06cdc8 7e7049 cb0000 e90000 cb0000 7e7049 06cdc9',
 'D':'eddd80 d807ea d8008e d8006f d8008e d807ea eddd80',
 'E':'eddddd d80000 d80000 edddc0 d80000 d80000 eddddd',
 'I':'d9 d9 d9 d9 d9 d9 d9',
 'K':'d800be d808e5 d9bd50 eeb000 dbce30 d80acb d8009e',
 'M':'db0000bd ef6006fe dbe66ebd caaddaac ca6ee6ac d906609d e700007e',
 'O':'07cdc70 8e506e8 cd000bc e90008e cd000bc 8e506e8 07cdc70',
 'P':'eddd90 d805dc d805dc eddd90 d80000 d80000 d80000',
 'R':'eddd900 d805dc0 d805dc0 eddda00 d89e600 d80bc60 d800ac9',
 'U':'d80007d d80007d d80007d d80007d ca000ac 7e706e7 07cdc70',
 'Y':'da000ad 6e607e6 0ae6eb0 02cfc20 006e600 006e600 006e600',
 'a':'6bda40 1007d9 7bccda db00ca 7cdcda',
 'b':'d80000 d80000 dbbd90 de50ca d9008d dc50ca dabc90',
 'c':'5bdc8 ce303 e8000 ce303 5bdc8',
 'd':'00008d 00008d 09dbbd ac05ed d8009d ac05cd 09cbad',
 'e':'09dd80 bd00c8 eddddd cc0000 09cdc9',
 'f':'07db 0d80 bdd8 0d80 0d80 0d80 0d80',
 'g':'09cbbd ca06dc d900ac 8dabdc 0097db 5bb960',
 'h':'d80000 d80000 d9bd90 df60cb d8009d d8009d d8009d',
 'i':'bc 00 c9 c9 c9 c9 c9',
 'l':'ca ca ca ca ca ca ca',
 'm':'d9bbcb7 ce3db4c c80d70c c80d70c c80d70c',
 'n':'d9bd80 de50da d800ac d800ac d800ac',
 'o':'08cc80 bc00bb e8008e bc00bb 08cc80',
 'p':'dacc80 dd50da d800ac de50da dacc80 750000',
 'q':'08ccad ad05dd ca008d ad05ed 08ccad 000057',
 'r':'c7bc de80 d800 d800 d800',
 's':'7cdc9 da000 5bcb5 000ad 9cdc7',
 't':'0a60 bdcb 0d80 0d80 0d80 08cb',
 'u':'ca008d ca008d ca008d ad06ed 09cb9d',
 'y':'da00ad 9e00bc 0caacb 07bccc 0006dc 49b960',
 "'":'6d c6 30',
 '/':'000006d 00006d4 0006e50 006e500 05e5000 6e50000 d400000',
}


def run(k):
    text,starts,pieces=HEADINGS[k]
    width=sum(e[3] for e in pieces)
    return zip(text.replace(' ',''),starts,starts[1:]+(width,),strict=True)


def shape(c,room):
    rows=HINTS[c].split()
    need=len(rows[0])
    require(all(len(line)==need for line in rows),'Malformed hint '+c)
    top=0 if c.isupper() or c in "bdhfil'/" else CAP-BODY-int(c=='t')
    require(need<=room+1,'Insufficient width for '+c)
    # Some original slots are a column narrower. Take it from a straight
    # interior, preserving both outside strokes.
    if need>room:
        mid=need//2
        rows=[line[:mid]+line[mid+1:] for line in rows]
    return top,rows


def lettering(k):
    width=sum(p[3] for p in HEADINGS[k][2])
    grid=[bytearray(width) for _ in range(HEIGHT)]
    for c,start,right in run(k):
        top,rows=shape(c,right-start-1)
        for j,line in enumerate(rows):
            require(top+j<HEIGHT-1 and start+len(line)<right,'Heading overflow')
            grid[top+j][start:start+len(line)]=bytes(int(v,16) for v in line)
    grid[-1][:]=bytes([RULE])*width
    return grid


def rect(u,v,h):
    return u,v-max(0,HEIGHT-h)


def refit(art,table):
    require(sha256(art).hexdigest()==ART and sha256(table).hexdigest()==TABLE,
            'Only original R24 / 1.5 resources are supported')
    output,records=bytearray(art),bytearray(table)
    for k,(_,_,pieces) in HEADINGS.items():
        grid=lettering(k)
        width=len(grid[0])
        for pos,u,v,w,h in pieces:
            x,y,s,t,clut,sw,sh,page=unpack_from('<hhBBHBBH',table,pos)
            require((u,v,w,h)==(s,t,sw,sh) and clut==0x34f6 and page&0x19f==13 and
                    (x,y)==((0,0) if k==5 else (-width,-h)),'Unexpected heading descriptor')
            start=0 if k==5 else len(grid[0])+x
            _,top=rect(u,v,h)
            for j in range(v+h-top):
                for col in range(w):
                    a=PIXELS+(top+j)*128+(u+col)//2
                    shift=4*((u+col)%2)
                    if top+j<v:
                        require(not (art[a]>>shift)&15,'Configuration extension occupied')
                    index=grid[j][start+col] if j<HEIGHT else 0
                    output[a]=(output[a]&~(15<<shift))|(index<<shift)
            # In 1.5 the rule shares the baseline. Extend one row down
            # and fit the extra cap height upward. Keep every right edge.
            pack_into('<hBB',records,pos+2,y+h-2*(HEIGHT-1),u,top)
            records[pos+9]=HEIGHT
            width-=w
    return bytes(output),bytes(records)


HOOK=0x8018ada0
FREE=0x8018a6e8
LIMIT=0x8018a7a8


def converter(main):
    require(sha256(main).hexdigest()==MAIN,'Wrong renderer')
    prologue,helper=Path(__file__).with_suffix('.s').read_text().split('# helper')
    tests=[]
    for _,_,pieces in HEADINGS.values():
        for pos,u,v,w,h in pieces:
            u,v=rect(u,v,h)
            tests.extend([f'xori $at,$t0,{v*256+u}','beq $at,$zero,matched'])
    helper=helper.replace('CHECK_TITLES','\n'.join(tests)).replace('HEIGHT_BYTES',str(HEIGHT*256)).replace('HEIGHT',str(HEIGHT))
    hook,code,_,_,_=assemble([(HOOK,prologue),(FREE,helper),(DETAIL,'party_rule:'),
                             (0x8018adbc,'filter:'),(0x8018b094,'emit:')])
    require(len(hook)==16 and FREE+len(code)<=LIMIT,'Renderer budget')
    for i,(w,) in enumerate(iter_unpack('<I',main)):
        pc,op=BASE+i*4,w>>26
        dest=w
        if op in (2,3):
            dest=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
        if op in (1,4,5,6,7):
            dest=pc+4+4*(((w&0xffff)^32768)-32768)
        require(not FREE<=dest<FREE+len(code) or FREE<=pc<LIMIT,'Live code references title helper')
    require(unpack_from('<II',main,FREE-BASE-8)==(0x08062d42,0x02808825),'Suspended return')
    expected=pack('<4I',0x3c0834f6,0x35081158,0x11090000|(((DETAIL-HOOK-12)//4)&65535),0x0009c402)
    updated=bytearray(replace(main,HOOK-BASE,expected,hook))
    updated[FREE-BASE:FREE-BASE+len(code)]=code
    return bytes(updated)


def build(src,p,d):
    require((sha256(src).hexdigest(),sha256(p).hexdigest())==DISCS[d],'Clean US and 1.5 required')
    check_sectors(src)
    main,font,header,code=modules(p)
    require(sha256(code).hexdigest()==CODE,'Wrong overlay')
    new=converter(main)
    updated=replace(code,CHECK_LOAD,load_t3(sum(main)),load_t3(sum(new)))
    prior=Target(src,p)
    s=Sectors(prior)
    art,table=s.payload(1010,0,117864),s.payload(1068,0,38904)
    pixels,records=refit(art,table)
    for copies,indices,old,revised in ((PAGES,(6185,6189),art,pixels),
                                       (TABLES,(6186,6190),table,records)):
        for lba,offset in copies:
            require(s.payload(lba,offset,len(revised),revised)==old,'Menu copies disagree')
        for idx in indices:
            staged(s,idx,old,revised)
    for lba,offset in MAIN_COPIES:
        require(s.payload(lba,offset,len(new),new)==main,'Renderer mismatch')
    require(s.payload(5113,112,4,pack('<I',sum(new)))==pack('<I',sum(main)),'Cache checksum')
    for lba in (939,5120):
        require(s.payload(lba,CHECK_LOAD,8,updated[CHECK_LOAD:CHECK_LOAD+8])==
                code[CHECK_LOAD:CHECK_LOAD+8],'Module load check')
    packed=repack(updated)
    require(decoded_overlay(packed,len(updated),True)[0]==updated,'Overlay round trip')
    for i in (6184,6188):
        lo,hi=unpack_from('<II',s.payload(24,i*4,8))
        a,b=lo&0x7fffff,hi&0x7fffff
        budget=(b-a)*PAYLOAD-4096
        data=s.payload(a,4096,budget)
        used=(int.from_bytes(data[:4],'little')+7)&~7
        require(decoded_overlay(data,len(code),True)[0]==code and not any(data[used:]) and
                budget-used==(lo>>24)*8,'Staged overlay mismatch')
        free=(budget-len(packed))//8
        require(0<=free<=255,'Overlay size')
        s.payload(a,4096,budget,packed.ljust(budget,b'\0'))
        s.payload(24,i*4+3,1,bytes([free]))
        stage(s,i+1,main+font,new+font)
    edits=dict(s.edits())
    target=Target(src,compose(prior,edits))
    verify_mapping(prior,target,edits)
    require(modules(target.patch)==(new,font,header,updated),'Module copy disagreement')
    crc,digest=stream_hash(src,target.patch)
    require(crc==int.from_bytes(target.patch[-8:-4],'little'),'Target CRC')
    print('US',d,len(edits),'edited bytes with parity',sha256(target.patch).hexdigest(),digest)
    return target.patch


if __name__=='__main__':
    parent,one,two,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=False)
    for d,path in enumerate((one,two),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            p=build(src,(parent/STEM.format(24,d)).read_bytes(),d)
            (out/STEM.format(25,d)).write_bytes(p)
