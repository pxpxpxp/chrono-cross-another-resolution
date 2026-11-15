from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for key,orig,current,label in [('Items','original128_bone_items','module140_bone_items','Current140: standardized native glyphs, fixed spacing/reflow'),('Main','original128_postshop_main','module140_postshop_main','Current140: earlier menu prototype, aspect typography pending'),('Status','original128_postshop_status','module140_postshop_status','Current140: earlier menu prototype, aspect typography pending')]:
 c=Image.new('RGB',(1312,600),'#141a20');d=ImageDraw.Draw(c)
 d.text((16,12),'Chrono Cross: Another Resolution | '+key+' | Genuine emulator captures',font=f,fill='white')
 for i,(name,t) in enumerate([(orig,'Original unmodified game'),(current,label)]):
  im=Image.open('chrono_private/'+name+'.png').convert('RGB').resize((640,480),Image.Resampling.NEAREST)
  d.text((16+640*i,48),t,font=f,fill='#e0cda7');c.paste(im,(16+640*i,78))
 d.text((16,568),'Same 4:3 framing; animation/timer may differ. Incomplete prototype, not hardware/parity verified.',font=f,fill='white')
 c.save('chrono_rebuild/previews/ChronoCross_original_current140_'+key+'.png')
