exec(open('chrono_rebuild/font_audit/master191_8px/test.py').read())
def components(points):
 points=set(points);n=0
 while points:
  n+=1; todo=[points.pop()]
  while todo:
   x,y=todo.pop()
   for q in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
    if q in points:points.remove(q);todo.append(q)
 return n
def topo(p):
 x0=min(x for x,y in p)-1;x1=max(x for x,y in p)+1;y0=min(y for x,y in p)-1;y1=max(y for x,y in p)+1
 return components(p),components({(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)}-p)-1
changes=[]
for ch,p in glyphs.items():
 if not p:continue
 o=(ctypes.c_uint32*1024)();n=lib.render(font,adv,ch.encode(),8,o,1024);q=set()
 for i in range(0,n,4):
  x=o[i+2]&65535;y=o[i+2]>>16;q|={(xx,yy)for xx in range(x,x+(o[i+3]&65535))for yy in range(y,y+(o[i+3]>>16))}
 if topo(p)!=topo(q):changes.append({'char':ch,'role8':topo(q),'role14':topo(p)})
Path('chrono_rebuild/font_audit/master191_8px/topology.json').write_text(json.dumps({'connection':'4-neighbor','role8_to12_changes':changes,'note':'Topology is not optical approval; thin strokes consistently1px instead of2.'},indent=2));print(changes)
