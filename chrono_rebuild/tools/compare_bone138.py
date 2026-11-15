"""Actual captures only, unchanged pixels nearest-neighbor 4:3 framing."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
out=Path('chrono_rebuild/previews/ChronoCross_AnotherResolution_Bone_uniform138.png')
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
c=Image.new('RGB',(1312,600),'#141a20');d=ImageDraw.Draw(c)
d.text((16,12),'Chrono Cross: Another Resolution | Real emulator captures, 4:3 framing',font=f,fill='white')
for i,(n,t) in enumerate([('136','Before: position-dependent letter shapes'),('138','After: consistent glyph-local letter shapes')]):
 im=Image.open('chrono_private/module'+n+'_bone_items.png').convert('RGB').resize((640,480),Image.Resampling.NEAREST)
 d.text((16+i*640,48),t,font=f,fill='#e0cda7');c.paste(im,(16+i*640,78))
d.text((16,568),'Incomplete Bone-only prototype. Other menus not updated; no hardware or full-parity claim.',font=f,fill='white');c.save(out)
print(out)
