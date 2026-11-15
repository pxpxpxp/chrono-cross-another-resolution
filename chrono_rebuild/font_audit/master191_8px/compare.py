exec(open('chrono_rebuild/font_audit/master191_8px/test.py').read())
import subprocess
oldsrc=Path('chrono_rebuild/font_audit/master191_8px/old.c');oldsrc.write_text('#include "../items_helper187/renderer.h"\n'+Path('chrono_rebuild/font_audit/master179/wrapper.c').read_text().split('\n',1)[1])
subprocess.run(['gcc','-shared','-fPIC','-O2',str(oldsrc),'-o','chrono_private/master191_8px_old.so'],check=True)
old=ctypes.CDLL(str(Path('chrono_private/master191_8px_old.so').resolve()));old.render.argtypes=lib.render.argtypes
chars=list(glyphs);count=0
for ratio in [1,3,8,9,10,11]:
 for a in chars:
  for b in chars:
   text=(a+b).encode();u=(ctypes.c_uint32*2048)();v=(ctypes.c_uint32*2048)();n=old.render(font,adv,text,ratio,u,2048);m=lib.render(font,adv,text,ratio,v,2048);assert n==m
   # Linked packet pointers vary with buffer address; compare all command words only.
   assert all(u[i]==v[i] for i in range(n) if i%4);count+=1
phrases=["Member's Condition",'STAMINA RECOVERY','Profile','Silent Protagonist','Right-handed','Serge','HP','INNATE','STR.','ACC.','MAG.','RES.','AGL.','M.RES.']
metrics=[]
for t in phrases:
 row={'text':t}
 for ratio in [8,14]:
  out=(ctypes.c_uint32*8192)();n=lib.render(font,adv,t.encode(),ratio,out,8192);assert n
  xs=[];ys=[]
  for i in range(0,n,4):
   x=out[i+2]&65535;y=out[i+2]>>16;xs.extend([x,x+(out[i+3]&65535)]);ys.extend([y,y+(out[i+3]>>16)])
  row[str(ratio)]={'ink_x':[min(xs),max(xs)],'ink_y':[min(ys),max(ys)],'advance':sum(((adv[codes[ord(c)-32]-32]*8+2)//5 if ratio==8 else (adv[codes[ord(c)-32]-32]*8+2)//5) for c in t)}
 metrics.append(row)
Path('chrono_rebuild/font_audit/master191_8px/metrics.json').write_text(json.dumps({'old_role_pair_cases':count,'equal':True,'metrics':metrics},indent=2));print('old role exact commands',count);print(metrics)
