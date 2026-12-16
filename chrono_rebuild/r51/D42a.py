#!/usr/bin/env python3
"""Another Resolution R51 D42a. Rebuild the 2 MB test from the D41a
patch archive and both unmodified U.S. BIN files. No game data included.
Run with Python 3.9+, Tk and liblz4. Alternatively pass the D41a ZIP,
clean disc 1, clean disc 2 and a new output directory as arguments.
Only publish outputs matching the two emulator-tested SHA-256 values.
"""
import ctypes as ct
import ctypes.util
import hashlib
import mmap
import os
from pathlib import Path
import struct
import sys
import tempfile
import zipfile
import zlib

SOURCE = ["01a0716ed46b6bce7717be1f9220f9bf323cee52404c9cd7fd4ef747d41a98da",
          "e01c2367204f4d60a92011d4314ddad8db166f9211bdabb16cbf22d33e577899"]
BPS = ["eafb901b93507c79677992061388b9d6b4aa9cb28e59a43ae673c9a3e251ec40",
       "ad54294c0ecf553ff6b3e455097ac85f729aba6869ca7d80865f555d85d06333"]
BASE = ["2ffb8c7f30bcca7f5b3c1209411f38d7b8867a396bc91478c4064f08616fcf29",
        "5ef20c2d67446e33c178bb73f8eafc77492b54e5baed4be83e5d022076f160bd"]
TARGET = ["c373d9dae47731b997cffd703a73adb41cbbf42edf55e4cb29de3a81bdcc33c2",
          "499e2b41817be25e58132474fe733eec6855dca0f3e719f07aab23a45285a2e9"]

def check(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def codec():
    for name in [ctypes.util.find_library('lz4'), '/opt/homebrew/lib/liblz4.dylib',
                 '/usr/local/lib/liblz4.dylib', 'liblz4.so.1']:
        if name:
            try:
                return ct.CDLL(name)
            except OSError:
                pass
    raise RuntimeError("This source build requires liblz4. On macOS with Homebrew, use brew install lz4.")

# Six-row lettering. Each dot covers a two by two block of 4-bit texels.
alphabet = dict(S='78861e',t='4e4443',a=[0,12,2,14,18,14],u='099997',s='07861e',
                E='f8e88f',l=[12,4,4,4,4,14],e='069f87',m=[0,26,21,21,21,21],
                n='0e9999',q='799711',i=[4,0,12,4,4,14],p='e99e88',
                I=[14,4,4,4,4,14],C='698896',o='069996',z='0f124f',
                v=[0,17,17,17,10,4],L='88888f',d='117997')
alphabet.update({'.':[0,0,0,0,6,6],'/':[1,2,4,4,8,16]})
def bounds(c):
    if c in 'ilI':
        return 1,3
    if c=='.':
        return 2,2
    return 0,5 if c in 'mv/' else 4

def width(s):
    return sum(2*bounds(c)[1]+2 for c in s)-2

def redraw(tex, layout):
    positions = {}
    def draw(text,start):
        positions[text]=start
        for c in text:
            left,w=bounds(c)
            positions.setdefault(c,start)
            rows=alphabet[c]
            if isinstance(rows,str):
                rows=[int(d,16)*2 for d in rows]
            for y,row in enumerate(rows):
                for x in range(w):
                    if row & (16 >> (left+x)):
                        pos=97384+(147+2*y)*128+start//2+x
                        check(tex[pos]==tex[pos+128]==0,'Font slot in use')
                        tex[pos]=tex[pos+128]=17
            start+=w*2+2
    words=['Save/Load','Equip.','Items']
    for text,px in zip(words,[0,92,200]):
        draw(text,px)
    spaces=[[144,156],[176,192],[248,256]]
    for c in sorted(alphabet,key=lambda c:-width(c)):
        if c in positions:
            continue
        for gap in spaces:
            if gap[1]-gap[0]>=width(c):
                draw(c,gap[0])
                gap[0]+=width(c)
                break
        else:
            raise ValueError('Font does not fit')
    struct.pack_into('<HH',tex,97384+156*128+96,0,0x73be)
    # Recover space with identical palette colors, including the mask bit.
    palette=struct.unpack_from('<256H',tex,67520)
    for a,b in [(6,5),(20,17),(35,31)]:
        check(palette[a]==palette[b],'Palette mismatch')
        tex[68044:96716]=tex[68044:96716].replace(bytes([a]),bytes([b]))
    starts=[302,292,282,272,262,252]
    labels=['Status','Elements','Equip.','Items','Customize','Save/Load']
    offsets=[0,0x4c,0xb0,0xfc,0x13c,0x1ac]
    for r,s in enumerate(labels):
        p=23176+offsets[r]
        check(layout[p]==len(s),'Label count mismatch')
        pieces=[s] if s in words else s
        layout[p:p+4+12*len(s)]=bytes(4+12*len(s))
        layout[p]=len(pieces)
        x=starts[r]
        for j,c in enumerate(pieces):
            struct.pack_into('<hhBBHBBB',layout,p+4+12*j,x-446,2*(150+9*r)-367,
                             positions[c],147,156*64+35,width(c),12,8)
            x+=width(c)+2
    for i in range(-10,7):
        p=13384+i*12
        x,y=struct.unpack_from('<hh',layout,p)
        r=i+5 if -5<=i<=0 else -i-5 if i<=-6 else [2,0,5,4,3,1][i-1]
        shift=[0,0,4,9,18,25][r]
        if -5<=i<=0:
            nx=starts[r]-448
            layout[p+8]+=x-nx+shift
            x=nx
        else:
            x+=shift
            if i<=-6:
                layout[p+8]-=shift
        struct.pack_into('<hh',layout,p,x,y+2*r)

def unpack(lib,b,size):
    out=ct.create_string_buffer(size)
    check(lib.LZ4_decompress_safe(bytes(b),out,len(b),size)==size,'Menu decompression failed')
    return bytearray(out.raw)

def fit(lib,data,target):
    """Preserve compressed lengths, including the separate 128-byte suffix."""
    data=bytes(data)
    out=ct.create_string_buffer(len(data)+2048)
    n=lib.LZ4_compress_HC(data,out,len(data),len(out),12)
    check(0<n<=target,'Incompatible LZ4 compressor')
    enc=out.raw[:n]
    def ext(n):
        if n<15:
            return b''
        return b'\xff'*((n-15)//255)+bytes([(n-15)%255])
    def literal(b):
        return bytes([min(15,len(b))<<4])+ext(len(b))+b
    p=used=0
    while p<len(enc):
        begin=p
        token=enc[p]
        p+=1
        def length(l):
            nonlocal p
            if l==15:
                while True:
                    a=enc[p]
                    p+=1
                    l+=a
                    if a<255:
                        break
            return l
        n=length(token>>4)
        p+=n
        used+=n
        if p==len(enc):
            break
        off=enc[p:p+2]
        p+=2
        m=length(token&15)+4
        if begin+len(data)-used+n>=target-24 and begin+len(data)-used-m<target+8:
            for k in range(m,3,-1):
                new=(enc[:begin]+bytes([token&240|min(k-4,15)])+ext(n)+
                     data[used-n:used]+off+ext(k-4)+literal(data[used+k:]))
                if len(new)==target and unpack(lib,new,len(data))==data:
                    return new
        used+=m
    raise ValueError("Unable to reproduce compressed block with this LZ4 version")

def tables():
    f=[0]*256
    b=[0]*256
    e=[0]*256
    for i in range(256):
        f[i]=(i<<1)^(0x11d if i>=128 else 0)
        b[i^f[i]]=i
        a=i
        for _ in range(8):
            a=(a>>1)^(0xd8018001 if a&1 else 0)
        e[i]=a
    return f,b,e

F,B,E=tables()
def sector(raw):
    block=bytearray(raw)
    check(block[15]==2 and not (block[18]&32),'Expected Mode 2 Form 1')
    edc=0
    for x in block[16:2072]:
        edc=(edc>>8)^E[(edc^x)&255]
    struct.pack_into('<I',block,2072,edc)
    block[12:16]=bytes(4)
    for major,minor,step,inc,base in [(86,24,2,86,2076),(52,43,86,88,2248)]:
        for i in range(major):
            j=(i>>1)*step+(i&1)
            a=b=0
            for _ in range(minor):
                v=block[12+j]
                j=(j+inc)%(major*minor)
                a=F[a^v]
                b^=v
            a=B[F[a]^b]
            block[base+i]=a
            block[base+i+major]=a^b
    block[12:16]=raw[12:16]
    return block

def update(lib,out,disc):
    shift=836*disc
    sets=[(127735-shift,32432,47),(127782-shift,0,9)]
    blocks=[]
    payloads=[]
    for lba,skip,count in sets:
        raw=b''.join(out[j*2352+24:j*2352+2072] for j in range(lba,lba+count))
        blocks.append(raw)
        h,n,k,_=struct.unpack_from('<4I',raw,skip)
        check((k+19)//4*4+128==h,'Unexpected compression header')
        payloads.append(unpack(lib,raw[skip+16:skip+16+k],n-128))
    redraw(*payloads)
    for t,(lba,skip,count) in enumerate(sets):
        old=blocks[t]
        new=bytearray(old)
        k=struct.unpack_from('<I',old,skip+8)[0]
        new[skip+16:skip+16+k]=fit(lib,payloads[t],k)
        for i in range(skip//2048,count):
            src=old[i*2048:i*2048+2048]
            dst=new[i*2048:i*2048+2048]
            if src==dst:
                continue
            replicas=([1182,2308,21385,lba]+([21928] if i>=34 else [])+
                      ([21430] if i>=44 else [])) if not t else [1229,2355,21432,21465,21975,lba]
            for base in replicas:
                pos=(base+i)*2352
                b=bytearray(out[pos:pos+2352])
                check(b[24:2072]==src and sector(b)==b,'Sector replica mismatch')
                b[24:2072]=dst
                out[pos:pos+2352]=sector(b)

def build_one(lib,disc,patch,src,dest):
    check(digest(patch)==BPS[disc],'Expected the D41a archive')
    with src.open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as raw:
        check(digest(raw)==SOURCE[disc],f'Choose clean US disc {disc+1}')
        p=4
        def number():
            nonlocal p
            v=0
            shift=1
            while True:
                b=patch[p]
                p+=1
                v+=(b&127)*shift
                if b&128:
                    return v
                shift*=128
                v+=shift
        size,total,metadata=number(),number(),number()
        p+=metadata
        check(size==len(raw),'Wrong input size')
        with dest.open('x+b') as g:
            g.truncate(total)
            with mmap.mmap(g.fileno(),total) as out:
                cursor=[0]*4
                pos=0
                while p<len(patch)-12:
                    action=number()
                    kind=action&3
                    n=(action>>2)+1
                    if kind==0:
                        out[pos:pos+n]=raw[pos:pos+n]
                    elif kind==1:
                        out[pos:pos+n]=patch[p:p+n]
                        p+=n
                    else:
                        delta=number()
                        cursor[kind]+=(-1 if delta&1 else 1)*(delta>>1)
                        r=cursor[kind]
                        data=raw if kind==2 else out
                        out[pos:pos+n]=data[r:r+n]
                        cursor[kind]+=n
                    pos+=n
                check(pos==total and digest(out)==BASE[disc],'D41a base checksum failed')
                update(lib,out,disc)
                check(digest(out)==TARGET[disc], 'D42a verification failed. Check the liblz4 version.')
                out.flush()

def build(archive,d1,d2,dest):
    dest=Path(dest).resolve()
    check(not dest.exists(),'Choose a new output folder')
    lib=codec()
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='D42a-') as temp:
        stage=Path(temp)/'D42a'
        stage.mkdir()
        with zipfile.ZipFile(archive) as z:
            for disc,src in enumerate([d1,d2]):
                k=disc+1
                patch=z.read('D41a Patcher/support/D41a-D%d.bps'%k)
                stem='D42a-D%d'%k
                build_one(lib,disc,patch,Path(src),stage/(stem+'.bin'))
                (stage/(stem+'.cue')).write_bytes(
                    ('FILE "'+stem+'.bin" BINARY\n TRACK 01 MODE2/2352\n INDEX 01 00:00:00\n').encode('ascii'))
        (stage/'D42a.m3u').write_bytes(b'D42a-D1.cue\nD42a-D2.cue\n')
        check(not dest.exists(),'Destination now exists')
        stage.rename(dest)
    return dest

def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox
    from concurrent.futures import ThreadPoolExecutor
    window=tk.Tk()
    window.title('Another Resolution  |  R51 D42a')
    window.geometry('610x310')
    paths=[tk.StringVar() for _ in range(4)]
    tk.Label(window,text='D42a    /    240p Party menu',font=('',18,'bold')).pack(pady=(16,4))
    tk.Label(window,text='Select the patch archive and both clean US single-track BINs. Allow 1.6 GB free.').pack(pady=(0,8))
    def select(i):
        if i==3:
            folder=filedialog.askdirectory(title='Choose a folder to hold D42a')
            if folder:
                paths[i].set(str(Path(folder)/'D42a'))
        else:
            f=filedialog.askopenfilename(title=labels[i])
            if f:
                paths[i].set(f)
    labels=['D41a patcher ZIP','Clean Disc 1','Clean Disc 2','Output folder']
    for i,name in enumerate(labels):
        row=tk.Frame(window)
        row.pack(fill='x',padx=20,pady=2)
        tk.Button(row,text=name,width=17,command=lambda i=i:select(i)).pack(side='left')
        tk.Entry(row,textvariable=paths[i],state='readonly').pack(side='left',fill='x',expand=True)
    status=tk.StringVar(value='The original files are read only.')
    executor=ThreadPoolExecutor(1)
    def run():
        values=[s.get() for s in paths]
        if not all(values):
            status.set('Choose all four paths first.')
            return
        button.config(state='disabled')
        status.set('Building and verifying both discs…')
        task=executor.submit(build,*values)
        def poll():
            if not task.done():
                window.after(200,poll)
                return
            try:
                result=task.result()
                status.set('Both discs verified. Boot D42a-D1.cue.')
                messagebox.showinfo('D42a verified',str(result))
            except Exception as e:
                status.set('Build stopped. No output published.')
                messagebox.showerror('Build stopped',str(e))
            button.config(state='normal')
        poll()
    button=tk.Button(window,text='Build and verify D42a',command=run)
    button.pack(pady=8)
    tk.Label(window,textvariable=status).pack()
    window.mainloop()

if __name__=='__main__':
    if len(sys.argv)==5:
        print(build(*sys.argv[1:]))
    elif len(sys.argv)==1:
        gui()
    else:
        raise SystemExit('python3 D42a.py D41a.zip clean1.bin clean2.bin new_folder')
