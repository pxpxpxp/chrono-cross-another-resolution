"""Tiny two-pass encoder for the instruction subset in ps1_layout.s."""
import re
from struct import pack

REGS = ('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 '
        's0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra').split()
R = dict(addu=33, subu=35, sltu=43, **{'and':36, 'or':37, 'xor':38})
I = dict(addiu=9, andi=12, ori=13, xori=14, sltiu=11)
MEM = dict(lw=35, sw=43, lhu=37, lh=33, sh=41)
SHIFT = dict(sll=0, srl=2, sra=3)


def assemble(parts):
    """Resolve branches between the two disjoint regions before encoding."""
    labels, programs = {}, []
    for pc,source in parts:
        code = []
        programs.append((pc,code))
        parse(source,pc,labels,code)
    return [encode(code,pc,labels) for pc,code in programs]


def parse(source,pc,labels,code):
    for raw in source.splitlines():
        line = raw.partition('#')[0].strip().replace('$','')
        if line.endswith(':'):
            assert line[:-1] not in labels
            labels[line[:-1]] = pc + len(code)*4
        elif line and not line.startswith('.'):
            code.append(re.split(r'[\s,()]+',line.rstrip(')')))
        elif line:
            assert line in ('.set noreorder','.set noat'), line


def encode(code,pc,labels):
    result = bytearray()
    reg = REGS.index
    for op, *p in code:
        addr = pc + len(result)
        if op == 'nop':
            word = 0
        elif op in R:
            d,s,t = map(reg,p)
            word = s<<21 | t<<16 | d<<11 | R[op]
        elif op in SHIFT:
            d,t = map(reg,p[:2])
            word = t<<16 | d<<11 | int(p[2])<<6 | SHIFT[op]
        elif op in I or op in MEM:
            t,s,k = p if op in I else (p[0],p[2],p[1])
            value = int(k,0)
            assert -32768 <= value <= (65535 if op in ('andi','ori','xori') else 32767)
            word = (I.get(op) or MEM[op])<<26 | reg(s)<<21 | reg(t)<<16 | (value&65535)
        elif op == 'lui':
            word = 15<<26 | reg(p[0])<<16 | int(p[1],0)
        elif op in ('beq','bne'):
            delta = (labels[p[2]]-addr-4)//4
            assert -32768 <= delta <= 32767
            word = (4+(op=='bne'))<<26 | reg(p[0])<<21 | reg(p[1])<<16 | (delta&65535)
        elif op == 'j':
            dst = int(p[0],0)
            assert not dst&3 and dst>>28 == addr>>28
            word = 2<<26 | (dst>>2 & 0x3ffffff)
        else:
            raise ValueError(op)
        result += pack('<I',word)
    return bytes(result)
