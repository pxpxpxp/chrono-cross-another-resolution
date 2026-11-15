"""Compose genuine original and candidate177 emulator frames at matched4:3. No mockup/game pixel edits."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
c=Image.new('RGB',(1312,695),'#141a20');d=ImageDraw.Draw(c)
d.text((16,12),'Chrono Cross: Another Resolution | Actual emulator captures, matched 4:3',font=f,fill='white')
for i,(name,label) in enumerate([('original165_three_party_ready','Unmodified original'),('module177_three_party_ready','Prototype177: coherent lower menu/footer')]):
 im=Image.open(Path('chrono_private')/(name+'.png')).convert('RGB').resize((640,480),Image.Resampling.NEAREST);c.paste(im,(16+640*i,78));d.text((16+640*i,48),label,font=f,fill='#e0cda7')
for y,t in [(570,'Lower labels, clock, stars and currency use the same master lettering; native artwork retained.'),(599,'Incomplete: upper cards/header still use thinner roles. Other menus are not yet unified.'),(628,'Natural third party differs (Irenes/Korcha); clock and values reflect separate genuine runs.'),(657,'Emulator prototype only. No hardware validation or release patch; not a generated mockup.')]:d.text((16,y),t,font=f,fill='white')
c.save('chrono_rebuild/previews/ChronoCross_AnotherResolution_OriginalMain177.png')
