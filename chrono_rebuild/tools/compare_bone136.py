"""Compose unaltered actual captures in matching4:3 framing, labels outside frames."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path('chrono_private');out=Path('chrono_rebuild/previews/ChronoCross_AnotherResolution_Bone_aspect136.png')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
canvas=Image.new('RGB',(1952,600),'#141a20');d=ImageDraw.Draw(canvas)
d.text((16,12),'Chrono Cross: Another Resolution | Actual emulator captures, same 4:3 display framing',font=font,fill='white')
for i,(name,label)in enumerate([('original128_bone_items','Original game: 512x480 interlaced'),('module128_bone_items','Previous 240p prototype: compressed glyph width'),('module136_bone_items','New 240p prototype: 8/5 width + reflow (Bone only)')]):
 im=Image.open(root/(name+'.png')).convert('RGB');im=im.resize((640,480),Image.Resampling.NEAREST);x=16+i*640;d.text((x,48),label,font=small,fill='#e0cda7');canvas.paste(im,(x,78))
d.text((16,568),'Incomplete research. Native bitmap rows retained; menu geometry differs. Bone animation differs. No hardware/parity/release claim.',font=small,fill='white');canvas.save(out);print(out)
