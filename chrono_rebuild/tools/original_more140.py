from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for key,orig,current,label in [('Equip', 'original128_populated_equip', 'module140_more_equip', 'Current140: earlier prototype; aspect typography pending'), ('Elements', 'original128_populated_elements', 'module140_more_elements', 'Current140: earlier prototype; aspect typography pending'), ('Customize', 'original128_populated_customize', 'module140_more_customize', 'Current140: earlier prototype; aspect typography pending'), ('Saveload_Menu', 'original128_populated_saveload_menu', 'module140_more_saveload_menu', 'Current140: earlier prototype; aspect typography pending')]:
 c=Image.new('RGB',(1312,600),'#141a20');d=ImageDraw.Draw(c)
 d.text((16,12),'Chrono Cross: Another Resolution | '+key+' | Genuine emulator captures',font=f,fill='white')
 for i,(name,t) in enumerate([(orig,'Original unmodified game'),(current,label)]):
  im=Image.open('chrono_private/'+name+'.png').convert('RGB').resize((640,480),Image.Resampling.NEAREST)
  d.text((16+640*i,48),t,font=f,fill='#e0cda7');c.paste(im,(16+640*i,78))
 d.text((16,568),'Same 4:3 framing; animation/timer may differ. Incomplete prototype, not hardware/parity verified.',font=f,fill='white')
 c.save('chrono_rebuild/previews/ChronoCross_original_current140_'+key+'.png')
