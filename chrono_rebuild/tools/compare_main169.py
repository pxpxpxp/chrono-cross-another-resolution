"""Assemble only actual original/current emulator captures; no invented game pixels."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
c=Image.new('RGB',(1312,665),'#141a20');d=ImageDraw.Draw(c)
d.text((16,12),'Chrono Cross: Another Resolution | Actual emulator captures, matched 4:3',font=f,fill='white')
for i,(name,label) in enumerate([('original165_three_party_ready','Unmodified original'),('module169_three_party_ready','Prototype169: smaller Main menu labels')]):
 im=Image.open(Path('chrono_private')/(name+'.png')).convert('RGB').resize((640,480),Image.Resampling.NEAREST);c.paste(im,(16+640*i,78));d.text((16+640*i,48),label,font=f,fill='#e0cda7')
for y,text in [(570,'Native underline/connector artwork retained; actual menu lettering adjusted above lines.'),(599,'Incomplete: font weight/proportions, footer and other screens still differ. No hardware validation.'),(628,'Native third party member differs between runs (Irenes/Korcha). Not a release or generated mockup.')]:d.text((16,y),text,font=f,fill='white')
c.save('chrono_rebuild/previews/ChronoCross_AnotherResolution_OriginalMain169.png')
