"""Genuine emulator before/after, not original-game baseline or mockup."""
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
c=Image.new('RGB',(1312,630),'#141a20');d=ImageDraw.Draw(c)
d.text((16,12),'Chrono Cross: Another Resolution | Real emulator captures at matched 4:3',font=f,fill='white')
for i,(v,label)in enumerate([(161,'Previous prototype 161'),(165,'Current prototype 165: coordinated three-card layout')]):
 im=Image.open(f'chrono_private/module{v}_three_party_ready.png').convert('RGB').resize((640,480),Image.Resampling.NEAREST);c.paste(im,(16+640*i,78));d.text((16+640*i,48),label,font=f,fill='#e0cda7')
d.text((16,568),'Incomplete: dense stat spacing, menu/footer and other screens still need refinement.',font=f,fill='white')
d.text((16,598),'Not the unmodified original. No hardware test or release approval. No generated game content.',font=f,fill='white')
c.save('chrono_rebuild/previews/ChronoCross_AnotherResolution_ThreeCards165.png')
