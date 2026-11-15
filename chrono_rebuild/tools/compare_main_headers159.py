"""Real original/current native navigation captures. No painted game content."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for name,old,new,title in [('Equip','original158_main_equip','module159_main_equip','Change Equipment'),('Elements','original158_main_elements_ready','module159_main_elements','Allocate / Use Elements')]:
 c=Image.new('RGB',(1312,600),'#141a20');d=ImageDraw.Draw(c);d.text((16,12),'Chrono Cross: Another Resolution | Actual emulator captures, 4:3',font=f,fill='white')
 for i,(p,t)in enumerate([(old,'Original unmodified'),(new,'Current159: '+title)]):
  im=Image.open('chrono_private/'+p+'.png').convert('RGB').resize((640,480),Image.Resampling.NEAREST);c.paste(im,(16+640*i,78));d.text((16+640*i,48),t,font=f,fill='#e0cda7')
 d.text((16,568),'Incomplete: headings too high/tall vs original; Main/footer unfinished. Emulator, not hardware.',font=f,fill='white');c.save('chrono_rebuild/previews/ChronoCross_AnotherResolution_Main'+name+'159.png')
