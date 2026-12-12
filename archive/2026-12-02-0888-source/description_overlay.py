"""Run the three indexed string lookups and encoded character loop. Mock sprite data."""
from string import ascii_letters, digits
from struct import unpack_from
from build_party_hp import BASE
from menu_caller import Caller, TEXT
from test_alphabet import run

ID = dict(zip(digits+ascii_letters[26:]+ascii_letters[:26], range(8,70)))
ID.update({' ':0,'.':6,',':4,'!':71,'?':78,'-':3})
BANK = 0x8000f000


class Overlay(Caller):
    stops = (0x801e705c,0x801e77d0)
    word_memory = True

    def start(self,r,m):
        r[29] = 0xc000
        self.calls,self.glyphs = [],[]
        for i in range(0xbf00,0xc020,4):
            m[i] = 0
        m.update({0x801f4410:BANK,0x801f4440:BANK,0x801f40d4:128,
                  0x800e6908:0x30000,0x8007ee0c:0})
        for i,offset in enumerate(self.offsets,3):
            ptr = BANK+2*i
            m[ptr&~3] = m.get(ptr&~3,0) | ((TEXT+offset-BANK)&65535) << ((ptr&2)*8)
        for c,num in ID.items():
            if not num:
                continue
            # Synthetic table with advances derived from the .888 packet descriptors.
            adv = self.metrics[c]
            entry = 0x200+num*16
            ptr = 0x30000+12+2*(num-1)
            m[ptr&~3] = m.get(ptr&~3,0) | entry << ((ptr&2)*8)
            m[0x30000+entry] = 1
            m[0x30000+entry+4] = 0
            m[0x30000+entry+12] = adv-1
        if self.mode==3:
            r[5] = 1
            return 0x801e6fe0
        assert self.mode==4
        r[17],r[22],r[23] = 1,318,238
        assert [self.instruction(pc) for pc in (0x801e7658,0x801e75ec)]==[0x2416013e,0x241700ee]
        return 0x801e7788

    def instruction(self,pc):
        if pc in (0x801d562c,0x801d5630):
            return 0x03e00008 if pc==0x801d562c else 0
        return unpack_from('<I',self.main,pc-BASE)[0]

    def observe(self,pc,r,m):
        if pc==0x801d57c4:
            assert r[4]==TEXT+self.offsets[len(self.calls)] and r[7]==0x808080
            self.calls.append((r[5],r[6]))
        if pc==0x801d562c:
            self.glyphs.append((r[4],r[5],(r[6]-0x30200)//16))

    def trace(self,records,lines):
        self.offsets = []
        stream = ''
        self.metrics = {}
        for c,num in ID.items():
            if num:
                a,b = records.sprites(100,100,c+'M')
                self.metrics[c] = (b[1]&65535)-100  # M has no left bearing adjustment
        for line in lines:
            self.offsets.append(len(stream))
            stream += ''.join(chr(ID[c]+32) if c in ID else c for c in line)+'\0'
        run(b'',stream,0,0,True,call=self)
        return self.calls,self.glyphs
