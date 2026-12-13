"""CPU-only stepper for the two .888 compact loops, including R3000 delays."""
import struct
import string

from audit_alphabet import alphabet, ink, samples, sides
from compact_type import guarded, candidate, original, single
from menu_text_metrics import HELPER_BASE
from menu_type import advance, fit, index, strings
from status_spacing import audit_layout, DESCRIPTORS, RUNS
from status_packets import MAIN_RAM, BUFFERS, plan_capture
from test_status_packets import fixture

TEXT = 0x80010000
MASK = 0xffffffff


def run(font, text, role, scale, draw, batched=False, *, call=None):
    """Enter at the width helper or after draw admission. Observe real packet writes."""
    regs = [0]*32
    memory = {0x8019d1c0:int(batched), 0x9004:0x70000, 0x9000:0x808080, 0x8008:0}
    stream = text.encode('latin1') + bytes(1)
    if call is not None:
        pc = call.start(regs, memory)
    elif draw:
        regs[12], regs[17], regs[18], regs[19] = stream[0], 0x8000, scale, 65535
        regs[21], regs[29], regs[30], regs[31] = 0x20000, 0x9000, role, TEXT
        pc = 0x801914fc
    else:
        regs[4], regs[5], regs[6] = TEXT, role, scale
        pc = 0x80191398
    hi = lo = 0
    branch = load = None
    output = []
    stops = getattr(call, "stops", ())
    regions = getattr(call, "regions", ())
    packed = getattr(call, "word_memory", False)
    for _ in range(getattr(call, "max_steps", 200000)):
        if call is not None:
            call.observe(pc,regs,memory)
        if pc == 0 or pc in stops or (pc == 0x8019173c and call is None):
            return regs[2], output
        if pc == 0x801916e4:
            pos = regs[15] + (0 if regs[21]-regs[15] == 12 else 4)
            xy, wh = memory[pos+4], memory[pos+8]
            output.append((xy & 65535, ((xy >> 16)+4)&65535, wh & 65535, wh >> 16))
        if HELPER_BASE <= pc < HELPER_BASE+len(font):
            w, = struct.unpack_from('<I',font,pc-HELPER_BASE)
        else:
            assert call is not None, hex(pc)
            w = call.instruction(pc)
        op, rs, rt, rd = w>>26, w>>21&31, w>>16&31, w>>11&31
        a,b = regs[rs],regs[rt]
        k = (w+32768)%65536-32768
        after = branch if branch is not None else pc+4
        branch = None
        if load is not None:
            regs[load[0]]=load[1]
            load = None
        if op == 0:
            fn = w & 63
            shift = w>>6&31
            if fn == 8:
                branch = a
            elif fn == 9:  # jalr
                regs[rd] = pc+8
                branch = a
            elif fn == 24:
                # Signed MULT. Grid quantities use MFHI with the division-by-10 constant.
                product = ((a ^ 0x80000000)-0x80000000)*((b ^ 0x80000000)-0x80000000)
                lo,hi = product & MASK,(product >> 32) & MASK
            elif fn == 16:
                regs[rd] = hi
            elif fn == 18:
                regs[rd] = lo
            elif fn == 0:
                regs[rd] = (b<<shift)&MASK
            elif fn == 2:
                regs[rd] = b>>shift
            elif fn == 3:  # sra
                regs[rd] = ((((b ^ 0x80000000) - 0x80000000) >> shift) & MASK)
            elif fn == 4:
                regs[rd] = (b << (a & 31)) & MASK
            elif fn == 6:
                regs[rd] = b>>(a&31)
            elif fn == 7:  # srav
                regs[rd] = ((b ^ 0x80000000) - 0x80000000) >> (a & 31) & MASK
            elif fn == 33:
                regs[rd] = (a+b)&MASK
            elif fn == 35:
                regs[rd] = (a-b)&MASK
            elif fn == 36:
                regs[rd] = a&b
            elif fn == 37:
                regs[rd] = a|b
            elif fn == 39:  # nor
                regs[rd] = ~(a|b) & MASK
            elif fn == 38:
                regs[rd] = a^b
            elif fn == 42:
                regs[rd] = int((a ^ 0x80000000) < (b ^ 0x80000000))
            elif fn == 43:
                regs[rd] = int(a<b)
            else:
                raise AssertionError((hex(pc),fn))
        elif op == 1 and rt == 1:  # bgez
            if a < 0x80000000:
                branch = pc+4+4*k
        elif op == 1 and rt == 0:  # bltz
            if a >= 0x80000000:
                branch = pc+4+4*k
        elif op == 1 and rt == 17 and a < 0x80000000:
            regs[31] = pc+8
            branch = pc+4+4*k
        elif op in (2,3):
            if op == 3:
                regs[31] = pc+8
            branch = (pc & 0xf0000000)|((w & 0x3ffffff)<<2)
        elif op in (4,5):
            if (a==b) == (op==4):
                branch = pc+4+4*k
        elif op == 7:  # bgtz
            if 0 < a < 0x80000000:
                branch = pc+4+4*k
        elif op == 6:
            if not a or a>=0x80000000:
                branch = pc+4+4*k
        elif op == 10:
            regs[rt]=int((a ^ 0x80000000) < ((k & MASK) ^ 0x80000000))
        elif op == 14:
            regs[rt]=a^(w&65535)
        elif op == 9:
            regs[rt]=(a+k)&MASK
        elif op == 11:
            regs[rt]=int(a<(k&MASK))
        elif op == 12:
            regs[rt]=a&(w&65535)
        elif op == 13:
            regs[rt]=a|(w&65535)
        elif op == 15:
            regs[rt]=(w&65535)<<16
        elif op in (34,38):
            # The controller path uses an aligned lwl/lwr pair on our
            # synthetic, word-aligned stream. Each loads the whole word.
            ptr=(a+k)&MASK
            assert ptr==TEXT+(3 if op==34 else 0) and len(stream)>=4
            load=(rt,int.from_bytes(stream[:4],'little'))
        elif op in (32,33,35,36,37):
            ptr = (a+k)&MASK
            if TEXT<=ptr<TEXT+len(stream):
                val=stream[ptr-TEXT]
            elif HELPER_BASE<=ptr<HELPER_BASE+len(font):
                val=struct.unpack_from({32:'b',33:'<h',35:'<I',36:'B',37:'<H'}[op],font,ptr-HELPER_BASE)[0]
            elif packed and (ptr & ~3) in memory:
                size = {32:1,33:2,35:4,36:1,37:2}[op]
                assert ptr % size == 0
                val = (memory[ptr & ~3] >> (8*(ptr & 3))) & ((1 << (8*size))-1)
            elif ptr in memory:
                val=memory[ptr]
            else:
                for base, data in regions:
                    if base <= ptr < base+len(data):
                        val=struct.unpack_from({32:'b',33:'<h',35:'<I',36:'B',37:'<H'}[op],data,ptr-base)[0]
                        break
                else:
                    val=(memory[ptr & ~3]>>(8*(ptr&3)))&255
            if op == 32:  # signed byte, including mock memory
                val = ((val + 128) & 255) - 128
            if op == 33:  # sign-extend lh, including values from mock memory
                val = ((val + 32768) & 65535) - 32768
            load=(rt,val & MASK)
        elif op in (40,41) and packed:
            ptr = (a+k)&MASK
            shift = 8*(ptr & 3)
            assert op == 40 or not (ptr & 1)
            mask = (255 if op == 40 else 65535) << shift
            memory[ptr & ~3] = (memory[ptr & ~3] & ~mask) | ((b << shift) & mask)
        elif op == 43:
            memory[(a+k)&MASK]=b
        else:
            raise AssertionError((hex(pc),hex(w)))
        regs[0]=0
        pc=after
    raise AssertionError("loop")


def compare(font, forms, steps, role, text, scale, batched):
    width=advance(steps,role,text)*scale//8
    assert run(font,text,role,scale,False)[0]==width
    cursor, rects = run(font,text,role,scale,True,batched)
    assert cursor==width, (text,role,scale,width,cursor)
    pos=pen=0
    for ch in text:
        step=steps[index(role,ch)+3]
        runs=forms[role,ch]
        expected=ink(runs,scale,pen,step if guarded(ch) else 0)
        actual=set()
        for x,y,w,h in rects[pos:pos+len(runs)]:
            assert 1<=w<=30 and 1<=h<=12
            actual.update((i,j) for i in range(x,x+w) for j in range(y,y+h))
        assert actual==expected, (text,role,scale,ch,actual^expected)
        pen+=step
        pos+=len(runs)
    assert len(rects)==pos


def check_alphabet(main, old, font, code, gfx, version=56):
    assert version in (56, 112)
    if version == 56:
        assert candidate(main,old,56)==font
    small, large = single(font,6),single(font,8)
    forms={(r,c):original(font,r,c) for r in (0,1) for c in map(chr, range(32,127))}
    assert alphabet(forms,small)==(0,0)
    for (r,c),runs in forms.items():
        if not c.isalpha() and not (version == 112 and c in "0248"):
            assert sorted(runs)==sorted(original(old,r,c))
        for scale in range(6,18):
            step=(small if scale<8 else large)[index(r,c)+3]
            for phase in range(8):
                if c==' ':
                    continue
                left, right, _, _ = sides(runs,scale,phase,step if guarded(c) else 0)
                assert left>=phase*scale//8
                if guarded(c):
                    assert right+1 < (phase+step)*scale//8
    print("104 letters separated at 12 scales and 8 pen phases. Punctuation preserved.")
    for r in range(2):
        for w,gap in ((165,2),(188,3)):
            assert audit_layout(large,r,8,w,gap)[1]==6000
            for ram in (MAIN_RAM,4*MAIN_RAM):
                for buf in BUFFERS:
                    assert len(plan_capture(fixture(ram,buf),large,r,w)['fields'])==6
    for name in strings(main,old)[1]:
        assert fit(large,name)>=8
    print("24,000 host Status cases, 16 synthetic RAM plans, 15 frame choices passed")
    count=0
    for r in (0,1):
        for scale in range(6,18):
            steps=small if scale<8 else large
            for mode in (False,True):
                compare(font,forms,steps,r,''.join(map(chr,range(32,127))),scale,mode)
                count+=1
        for text in ('', 'X'*160, 'X'*161, 'abc\x1f', 'a\x7f', '\xff'):
            assert run(font,text,r,8,False)[0] == (0 if not text else
                   advance(large,r,text) if text=='X'*160 else MASK)
    for i, (_,_,text) in enumerate(samples(main,old,code,gfx)):
        for r in range(2):
            for scale in range(6,11):
                compare(font,forms,small if scale<8 else large,r,text,scale,bool((i+r+scale)%2))
                count+=1
    print(count,"paired measurement and draw traces, 12 bounds checks passed")
