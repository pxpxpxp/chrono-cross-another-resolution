"""Element use list and information panel. Hosts supply the missing indexed banks."""
from pathlib import Path
from ps1_tablet import position as trial
from struct import pack_into
import sys
import numpy as np
from test_ps1_scroll import (Controls,rows,Frame,VIDEO,sha256,grid_at,load_pair,fit,extent,
                             table,convert,gaps,pair_gap,mask,packet,pieces)
from native_items import FONT, BASE, BUTTONS, descriptor
from cached_text import CHARS

NAMES,INFO,INDEX,DATA = 0x80090000,0x80091000,0x80092000,0x80093000


class Use(Controls):
    stops = (0x801df350,0x801df624)

    def start(self,r,m):
        super().start(r,m)
        r[29] = 0xbff0
        m.update({0x801f4110:self.layout,0x801f4128:0,0x801f4130:0,0x801f4134:0,
                  0x801f4138:0,0x801f4148:1,0x801f414c:16,0x801f4358:INDEX,INDEX:0,
                  0x80071760:1,0x800718e0:self.count,0x801f4350:DATA,DATA+44:16,
                  DATA+48:self.flags+(4<<8)+(1<<16),DATA+60:0,0x801f409c:0x800a0000,
                  0x801f4004:0x800b0000,0x801f32b0:0,0x801f4120:13,
                  0x80057848:INFO-0x8005783c,0x80057850:NAMES-0x8005783c})
        name = bytearray(128)
        desc = bytearray(128)
        pack_into('<H',name,2,16)
        pack_into('<HH',desc,8,16,64)
        for buf,offset,s in [(name,16,self.title),(desc,16,self.description),(desc,64,self.line2)]:
            buf[offset:offset+len(s)] = s
        self.regions += ((NAMES,name),(INFO,desc))
        self.encoded,self.formats = [],[]
        return 0x801dec7c

    def instruction(self,pc):
        for stub in (0x80029684,0x801d6974):
            if pc in (stub,stub+4):
                return 0x03e00008 if pc==stub else 0
        return super().instruction(pc)

    def observe(self,pc,r,m):
        if pc==0x8004257c and r[6]==FONT:
            assert m[r[29]+24]==(0x7a6aa5 if r[5]==47 else 0x808080)
        if pc==0x80029684:
            offset = r[5]-BASE
            fmt = self.main[offset:offset+3]
            assert fmt in (b'%1d',b'%2d') and self.main[offset+3]==0
            self.formats.append((fmt,r[6]))
            m[r[4]] = int.from_bytes(fmt%r[6],'little')
        if pc==0x801d57c4:
            self.encoded.append(r[4])
            self.rows.append((*r[4:8],len(self.commands)))
        super().observe(pc,r,m)

    def trace(self,gfx,flags=0x40,layout=0,prefix=b'',count=1,description='Restores HP (Small)',line2=''):
        self.setup(gfx)
        def encode(s):
            return bytes(CHARS[ch]+32 for ch in s)
        self.count = count
        self.title = prefix+encode('Tablet')
        self.description,self.line2 = map(encode,(description,line2))
        return self.go(layout,flags)


from string import ascii_letters
from test_ps1_contrast import runs,holes,components,pen
from test_ps1_roster import vertical


def tinted(ink,cmd):
    # Modulate RGB555 independently, as neutral mean times R would overstate coverage.
    assert cmd[0]==0x2c7a6aa5
    x,y,grid = ink.quad((0x2c808080,*cmd[1:]))
    w,h = grid.shape[::-1]
    u,v = cmd[2]&255,cmd[2]>>8&255
    step = (cmd[6]-(cmd[2]&65535))//(h*256)
    grid = ink.page[v:v+h*step:step,u:u+w]
    rgb = np.minimum(31,ink.palette*np.array([165,106,122])//128)*8
    return x,y,rgb[grid].mean(2)


def sample(code,gfx,f=64,layout=0,count=1,line2=''):
    q = Use(code,b'',2,0,0,0).trace(gfx,f,layout,b'\x80',count,line2=line2)
    assert q.encoded==[NAMES+16,INFO+16,INFO+64]
    assert q.formats==[(b'%2d',count),(b'%1d',1),(b'%1d',0)]
    assert q.gcalls[0]==(253,27,BUTTONS,186) and q.gcalls[-1]==(253,332,BUTTONS,54)
    assert q.gcalls[-5:-1]==[(297,340,FONT,9),(313,338,0x800a0000,1),
                               (313,344,0x800a0000,2),(325,340,FONT,8)]
    return q


def fields(q,frame,ink):
    result = {}
    for key,cmds in zip(('Tablet','restores','continuation','consumable','Lv','target'),rows(q),strict=True):
        if not cmds:
            continue
        if key=='Tablet':
            active = frame.draw(cmds)
            assert len(active)==len(cmds)
            # Use a neutral template for archive registration against the red channel.
            src = [ink.quad((0x2c808080,*c[1:])) for c in cmds]
            result[key] = src,[tinted(ink,c) for c in active]
        else:
            result[key] = [ink.quad(c) for c in cmds],convert(frame,cmds,ink)
    for key,(x,y,k,v) in zip(('count','level','plus','minus','range'),
                              [g for g in q.gcalls if g[2] in (FONT,0x800a0000)],strict=True):
        d = descriptor(q.gfx[0x8d3c if k==FONT else 0x2aa8:],v)
        c, = packet(d,x,y,True)
        if k==FONT:
            # Layout only for the selected count. Its color comes from stack argument 5.
            if key=='count':
                rgb = (0x2c7a6aa5,*c[1:])
                single, = frame.draw([rgb])
                result[key] = [ink.quad(c)],[tinted(ink,single)]
            else:
                result[key] = [ink.quad(c)],convert(frame,[c],ink)
        else:
            active, = frame.draw([c])
            result[key] = [[ink.art(z,suji_origin=(832,0))] for z in (c,active)]
    return result


def compare(stock,main,code,gfx,ink,video,out):
    img = grid_at(video,45.5)
    fr = Frame(main,b'',2,0,0,0)
    prior,current,revised = [sample(c,gfx) for c in (stock,code,trial(code))]
    a,b,c = [fields(q,fr,ink) for q in (prior,current,revised)]
    ledger = []
    for key in a:
        original = a[key][0]
        channel = img[:,:,0].astype(float)*112/152 if key=='Tablet' else img.mean(2)
        score,best,x,y = fit(original,channel)
        assert (x,y)==(0,0) and score>.75
        active = b[key][1]
        alt = c[key][1]
        assert extent(alt,1)==tuple(v-int(key=='consumable' and i%2) for i,v in enumerate(extent(active,1)))
        l,t,r,z = extent(active,1)
        ledger.append((key,score,best,x,y,*extent(original,112),*(extent(active,112) or ('',)*4),l,t,r,z,
                       l*1.25,t+8,r*1.25,z+8,*extent(alt,1),min(gaps(active,1),default='')))
    assert len(ledger)==10
    print('Tablet',len(ledger),'fields, worst stock Dice',min(r[1] for r in ledger))
    table(out/'ps1-r10-tablet-bounds.csv','part dice best dx dy src_x src_y src_end src_bottom '
          'bright_x bright_y bright_end bright_bottom x y end bottom x640 y240 end640 bottom240 '
          'r10_x r10_y r10_end r10_bottom gap',ledger)
    for side in [0,1]:
        shared = mask(b['consumable'][side],1)&mask(b['restores'][side],1)
        assert shared=={(x,376>>side) for x in (263,264)}
        assert not mask(c['consumable'][side],1)&mask(c['restores'][side],1)
    assert not mask(b['consumable'][1],112)&mask(b['restores'][1],112)
    assert fit(a['Tablet'][0][:1],img[:,:,0].astype(float)*112/152)[0]>.98


def check_trial(main,code,gfx,ink,out):
    frame = Frame(main,b'',2,0,0,0)
    digits = []
    for x in (297,325):
        for i in range(10):
            cmd, = packet(descriptor(gfx[0x8d3c:],i+8),x,340,True)
            digits.extend(convert(frame,[cmd],ink))
    ledger = []
    for layout in (0,1,2):
        for flags in (0,16,64,80,128,144,192,208):
            # Exercise an occupied fourth line with descenders. Keep the original pitch.
            a,b = [sample(c,gfx,flags,layout,line2='gypqj Mmt') for c in (code,trial(code))]
            assert a.messages==b.messages and a.gcalls==b.gcalls
            assert a.messages[0]==163 and a.messages[1] in range(155,161)
            assert len(a.commands)==len(b.commands)
            for j,(p,q) in enumerate(zip(rows(a),rows(b))):
                assert len(p)==len(q)
                for s,t in zip(p,q):
                    assert s[::2]==t[::2]
                    assert all(x-y==(2<<16 if j==3 else 0) for x,y in zip(s[1::2],t[1::2]))
            for tag,q in [('R9',a),('R10',b)]:
                assert frame.draw(q.commands)==Frame(main,b'',7,0,0,0).draw(q.commands)
                d = fields(q,frame,ink)
                top = digits+sum((d[key][1] for key in ('Lv','target','plus','minus')),[])
                label,desc,tail = [d[k][1] for k in ('consumable','restores','continuation')]
                assert extent(tail,1)[3]<=208 and max(extent(v[1],1)[2] for v in d.values())<=486
                measurements = [vertical(p,v,cut) for cut in (1,112)
                                for p,v in [(top,label),(label,desc),(desc,tail)]]
                ledger.append((layout,flags,q.messages[1],tag,*measurements))
    table(out/'ps1-r10-tablet-gaps.csv','layout flags message version top_tag tag_desc desc_tail '
          'top_tag112 tag_desc112 desc_tail112',ledger)
    for tag in ('R9','R10'):
        minima = list(map(min,zip(*(r[4:] for r in ledger if r[3]==tag))))
        print(tag,'gaps',minima)
        assert minima[0:2]==([1,-1] if tag=='R9' else [0,0])
        assert minima[3:5]==([2,0] if tag=='R9' else [1,1])


def letters(main,code,gfx,ink,out):
    frame = Frame(main,b'',2,0,0,0)
    letters = []
    for ch in sorted(ascii_letters):
        cmd, = pen(code,gfx,2,ch,32,47)
        pink = (0x2c7a6aa5,*cmd[1:])
        single, = frame.draw([pink])
        src = tinted(ink,pink)[2]
        active = tinted(ink,single)[2]
        assert np.array_equal(src[1::2],active)
        for cut in (1,96,112,128):
            def info(m):
                y,x = np.where(m>=cut)
                return int(y.min()),int(y.max()),holes(m,cut),components(m,cut)
            stems = runs(active[6]>=cut)
            if ch in 'Mm' and cut==112:
                assert stems==3
            letters.append((ch,cut,*info(src),*info(active),stems))
    print('Pink at 112, changed holes', [r[0] for r in letters if r[1]==112 and r[4]!=r[8]],
          'changed components',[r[0] for r in letters if r[1]==112 and r[5]!=r[9]])
    table(out/'ps1-r9-pink.csv','letter cut first last holes components first240 last240 '
          'holes240 components240 stems6',letters)


if __name__=='__main__':
    r2,r9,video,out = map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    assert sha256(video.read_bytes()).hexdigest()==VIDEO
    args = load_pair(r2,r9)
    compare(*args,video,out)
    letters(*args[1:],out)
    check_trial(*args[1:],out)
