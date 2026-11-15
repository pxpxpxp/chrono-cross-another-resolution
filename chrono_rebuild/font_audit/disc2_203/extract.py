import ctypes as C, pathlib,json,hashlib
p=pathlib.Path('chrono_private/disc2_input/Chrono Cross (Disc 2).7z')
assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()=='096c06fbe09e650e57a0c87e1c236e1c6bae9f0c8c9a2dfde6d802dcb717ef22'
l=C.CDLL('libarchive.so.13')
def bind(n,r,*a):
 f=getattr(l,n);f.restype=r;f.argtypes=a;return f
ptr=C.c_void_p;integer=C.c_int
new=bind('archive_read_new',ptr);support=bind('archive_read_support_format_all',integer,ptr);filters=bind('archive_read_support_filter_all',integer,ptr);op=bind('archive_read_open_filename',integer,ptr,C.c_char_p,C.c_size_t);nxt=bind('archive_read_next_header',integer,ptr,C.POINTER(ptr));name=bind('archive_entry_pathname',C.c_char_p,ptr);size=bind('archive_entry_size',C.c_longlong,ptr);typ=bind('archive_entry_filetype',C.c_uint,ptr);data=bind('archive_read_data',C.c_ssize_t,ptr,ptr,C.c_size_t);err=bind('archive_error_string',C.c_char_p,ptr);free=bind('archive_read_free',integer,ptr)
a=new();support(a);filters(a);assert op(a,str(p).encode(),1024*1024)==0
out=p.parent/'extracted';out.mkdir(exist_ok=True);e=ptr();rows=[];buf=C.create_string_buffer(1024*1024)
while (r:=nxt(a,C.byref(e)))==0:
 n=name(e).decode();rel=pathlib.PurePosixPath(n);assert not rel.is_absolute() and '..' not in rel.parts
 print('ENTRY',n,typ(e),size(e),flush=True)
 if typ(e)!=0o100000 or rel.suffix.lower() not in ('.bin','.cue'):continue
 target=out/rel;target.parent.mkdir(parents=True,exist_ok=True);print(n,size(e),flush=True);h=hashlib.sha256();count=0
 if target.exists():
  assert target.stat().st_size==size(e)
  rows.append(dict(name=n,size=size(e),sha256=hashlib.file_digest(target.open('rb'),'sha256').hexdigest()));continue
 with target.open('xb') as f:
  while True:
   k=data(a,buf,len(buf));assert k>=0,err(a)
   if not k:break
   b=buf.raw[:k];f.write(b);h.update(b);count+=k
 assert count==size(e)
 rows.append(dict(name=n,size=count,sha256=h.hexdigest()))
assert r==1,err(a);free(a)
pathlib.Path(__file__).with_name('archive_manifest.json').write_text(json.dumps(rows,indent=2));print(rows)
