"""Actual original/current runtime images; no painted game content."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
out=Path('chrono_rebuild/previews/ChronoCross_AnotherResolution_Status151.png');c=Image.new('RGB',(1312,600),'#141a20');d=ImageDraw.Draw(c);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
d.text((16,12),'Chrono Cross: Another Resolution | Actual emulator captures, 4:3',font=f,fill='white')
for i,(p,t)in enumerate([('original128_postshop_status','Original unmodified'),('module151_postshop_status','Current151: native-width name and grouped stats')]):
 im=Image.open('chrono_private/'+p+'.png').convert('RGB').resize((640,480),Image.Resampling.NEAREST);c.paste(im,(16+640*i,78));d.text((16+640*i,48),t,font=f,fill='#e0cda7')
d.text((16,568),'Incomplete: HP, stamina, headers and other menus unfinished. Emulator only; not hardware validated.',font=f,fill='white');c.save(out)
