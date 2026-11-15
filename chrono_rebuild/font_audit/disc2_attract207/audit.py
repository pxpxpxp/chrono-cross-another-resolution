from pathlib import Path
import struct,importlib.util,json
from PIL import Image,ImageChops
sp=importlib.util.spec_from_file_location('p','chrono_rebuild/font_audit/video_range202/parse_trace.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
r={}
for name in ['original','module']:
 p=Path('chrono_private/disc2_'+name+'_attract207');r[name]=m.parse(p.with_suffix('.log').read_text());r[name]['final_image_size']=Image.open(p.with_suffix('.png')).size
ram=Path('chrono_private/disc2_module_attract207.ram').read_bytes();base=Path('chrono_private/module195_continue_open197.ram').read_bytes();assert ram[0x10008:0x100b4]==base[0x10008:0x100b4];assert struct.unpack_from('<II',ram,0x13c34)==(0x08004021,0);assert not r['module']['anomalies'];r['module']['resident_guard_identity']=True
x=Image.open('chrono_private/disc2_original_attract207.png');y=Image.open('chrono_private/disc2_module_attract207.png');r['final_pixel_identical']=x.size==y.size and ImageChops.difference(x,y).getbbox()is None
Path(__file__).with_name('results.json').write_text(json.dumps(r,indent=2));print('final_pixels',r['final_pixel_identical']);print('modes',r['module']['modes']);print('ranges',r['module']['ranges'])
