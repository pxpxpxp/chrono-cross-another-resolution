"""Run the R7 Customize options caller on the host. No game or SDK needed."""
from test_ps1_controller import Controls
from native_items import QUADS

COPY, TOKEN, VIBRATE = 0x80010994, 0x80010a94, 0x800159d4


class Customize(Controls):
    stops = ()

    def start(self, r, mem):
        super().start(r, mem)
        r[4:6] = [48, 44]  # Register at the archived Customize frame.
        self.bars = []
        self.tokens = []
        return 0x801e8c84

    def instruction(self, pc):
        for shim in (COPY, TOKEN, VIBRATE):
            if pc in (shim, shim+4):
                return 0x03e00008 if pc == shim else 0
        return super().instruction(pc)

    def observe(self, pc, r, mem):
        # Simulate strcpy and strtok at their external boundaries. The overlay
        # still supplies the record pointer, token delimiters, colors and tabs.
        if pc == COPY:
            addr = r[5]-0x80020000+0xa0
            assert 0xa0 <= addr < 0x18b4 and r[4] == r[29]+16
            raw = self.gfx[addr:self.gfx.index(0, addr)]
            assert len(raw) < 0x68
            for j in range(0, len(raw)+1, 4):
                mem[r[4]+j] = int.from_bytes(raw[j:j+4], 'little')
            r[2] = r[4]
        elif pc == TOKEN:
            def byte(p):
                return mem[p & ~3] >> (8*(p & 3)) & 255

            assert [byte(r[5]+i) for i in range(3)] == [9, 10, 0]
            p = r[4] or self.resume
            while byte(p) in (9, 10):
                p += 1
            r[2] = p if byte(p) else 0
            while byte(p) not in (9, 10, 0):
                p += 1
            if r[2]:
                self.tokens.append(bytes(byte(j) for j in range(r[2], p)).decode('ascii'))
            self.resume = p + int(byte(p) != 0)
            mem[p & ~3] &= ~(255 << (8*(p & 3)))
        elif pc == VIBRATE:
            r[2] = self.controller
        elif pc == 0x800113a4:
            ptr = r[5]
            assert ptr == QUADS + 40*len(self.commands) + 24*len(self.bars)
            size = mem[ptr] >> 24
            assert size in (5, 9)
            packet = tuple(mem[ptr+i] for i in range(4, 4*size+1, 4))
            (self.bars if size == 5 else self.commands).append(packet)
        else:
            super().observe(pc, r, mem)


def custom(code, gfx, flags=2, active=0, stick=0):
    call = Customize(code, b'', 5, 0, 0, 0)
    call.setup(gfx)
    return call.go(controller=active, flags=flags, sticks=(stick, 1-stick, 0, 1))
