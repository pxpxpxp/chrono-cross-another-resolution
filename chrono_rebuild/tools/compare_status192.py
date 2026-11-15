"""Actual original/current emulator captures, matched4:3, no mockup pixels."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
c=Image.new('RGB',(1312,695),'#141a20');d=ImageDraw.Draw(c)
d.text((16,12),'Chrono Cross: Another Resolution | Status: actual emulator captures, matched 4:3',font=font,fill='white')
for i,(name,label) in enumerate([('module186_postshop_status','9px master baseline186'),('module192_postshop_status','8px candidate192: corrected capital S')]):
 im=Image.open(Path('chrono_private')/(name+'.png')).convert('RGB').resize((640,480),Image.Resampling.NEAREST);c.paste(im,(16+640*i,78));d.text((16+640*i,48),label,font=font,fill='#e0cda7')
for y,t in [(570,'Actual game output: refined8px follows9px master strokes and spacing; capital S contour restored.'),(599,'Incomplete: dense stat layout and mixed footer remain; new goal layout is not implemented.'),(628,'Character pose and clock differ between genuine runs. Not a generated mockup or full parity.'),(657,'Emulator prototype only. CRT/hardware readability and full-game coverage remain unverified.')]:d.text((16,y),t,font=font,fill='white')
c.save('chrono_rebuild/previews/ChronoCross_Status_Actual9px_vs_8px192.png')
