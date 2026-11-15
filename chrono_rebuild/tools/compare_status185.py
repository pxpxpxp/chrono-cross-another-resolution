"""Actual original/current emulator captures, matched4:3, no mockup pixels."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
c=Image.new('RGB',(1312,695),'#141a20');d=ImageDraw.Draw(c)
d.text((16,12),'Chrono Cross: Another Resolution | Status: actual emulator captures, matched 4:3',font=font,fill='white')
for i,(name,label) in enumerate([('original128_postshop_status','Unmodified original'),('module185_postshop_status','Prototype185: coherent master lettering')]):
 im=Image.open(Path('chrono_private')/(name+'.png')).convert('RGB').resize((640,480),Image.Resampling.NEAREST);c.paste(im,(16+640*i,78));d.text((16+640*i,48),label,font=font,fill='#e0cda7')
for y,t in [(570,'Names, stats and profile share one master alphabet. Panels expand left; character area retained.'),(599,'Incomplete: footer and native turquoise grid still need work; wider values use the old layout.'),(628,'Character pose and clock differ between genuine runs. Not a generated mockup or full parity.'),(657,'Emulator prototype only. CRT/hardware readability and full-game coverage remain unverified.')]:d.text((16,y),t,font=font,fill='white')
c.save('chrono_rebuild/previews/ChronoCross_AnotherResolution_OriginalStatus185.png')
