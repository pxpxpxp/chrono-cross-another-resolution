// Show the reference menu around the exact crops in the private R4 diagram.
const fs=require('fs'),sharp=require('sharp'),path=require('path')
const {execFileSync:run}=require('child_process')
const dir=process.argv[2],file=n=>path.join(dir,n), W=1920,H=1080
const {rows,bands}=require('./ps1_alignment_sheet.cjs')
const notes=[
 ['Main','Party names','Kid','The K and i now sit level with the d.','The underline stays in place.'],
 ['Equipment','Armor','Mythril Mail','The Ms and the a now share the same baseline.','The y still has its full tail.'],
 ['Equipment','Weapon','Silver Swallow','Compare the two capital S letters with the w and l.','The bright strokes now finish on the same row.'],
 ['Equipment','Description','Made out of mythril silver.','Look at both the capital M and the lowercase m.','The new sampling keeps the original letter widths.'],
 ['Main','Party names','Miki','All four letters in this name already sat level.','R4 puts them on the same row as the letters in Kid.']
]
let line=240
const cases=rows.map(([n,x,y,w,h,height],i)=>{
 const [menu,part,...details]=notes[i]
 const info=[menu,part,bands[n].grid,x,y,w,h,line,height,...details]
 line+=height+86
 return info
})
const sheet=file('Chrono_Cross_R4_Letter_Alignment.png')
const navy='#0f1922',white='#fbf6ec',muted='#b8c7cf',mint='#83e4c9',sand='#ffd295'
const rect=(x,y,w,h,fill)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'"/>'
const txt=(x,y,label,px,c,b=false)=>'<text x="'+x+'" y="'+y+'" font-size="'+px+'" fill="'+c+'" font-family="DejaVu Sans" font-weight="'+(b?700:400)+'">'+label+'</text>'
const svg=(w,h,body)=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'">'+body+'</svg>')
async function go(){
 const meta=[';FFMETADATA1','title=Chrono Cross / Another Resolution / PS1 Layout R4']
 for(let i=0;i<cases.length;i++){
  const [menu,subtitle,s,x,y,w,h,top,height,title,line1,line2]=cases[i]
  const buf=fs.readFileSync(file(s+'.rgb')), rows=buf.length/1536
  const left=68,up=240,r=938,dw=922,dh=Math.min(336,Math.round((height+24)*dw/480))
  const base=svg(W,H,rect(0,0,W,H,navy)+txt(66,66,'CHRONO CROSS     /     ANOTHER RESOLUTION',24,muted,true)+
    txt(1600,66,'PS1 LAYOUT   /   R4',24,mint,true)+txt(64,145,menu+'    /    '+subtitle,52,white,true)+
    txt(68,219,'Original US menu   ·   480i reference',28,muted,true)+
    txt(r,219,'R3   /   240p projection',28,sand,true)+txt(r,618,'R4   /   240p projection',28,mint,true)+
    rect(r,240,dw,348,'#0a121a')+rect(r,638,dw,348,'#0a121a')+
    txt(68,914,title,32,white,true)+txt(68,957,line1,25,mint,true)+txt(68,999,line2,24,muted)+
    txt(r,1041,'Marks track each letter’s last bright row. Host projections only.',21,muted))
  const raw=await sharp(buf,{raw:{width:512,height:rows,channels:3}}).resize(800,600,{fit:'fill',kernel:'nearest'}).png().toBuffer()
  const box=svg(800,600,'<rect x="'+(x*800/512-4)+'" y="'+(y*600/rows-4)+'" width="'+(w*800/512+8)+'" height="'+(h*600/rows+8)+'" stroke="'+mint+'" stroke-width="3" fill="none"/>')
  const parts=[{input:raw,left,top:up},{input:box,left,top:up}]
  for(let j=0;j<2;j++){
   let input=await sharp(sheet).extract({left:[556,1064][j],top,width:480,height:height+24})
       .resize(dw,dh,{kernel:'nearest',fit:'fill'}).png().toBuffer()
   parts.push({input,left:r,top:Math.floor((348-dh)/2)+(j?638:240)})
  }
  await sharp(base).composite(parts).png().toFile(file('view'+i+'.png'))
  meta.push('[CHAPTER]','TIMEBASE=1/1000','START='+6000*i,'END='+6000*(i+1),'title='+title)
 }
 fs.writeFileSync(file('r4.ffmeta'),meta.join('\n')+'\n')
 run('ffmpeg',['-y','-v','error','-framerate','1/6','-i',file('view%d.png'),'-i',file('r4.ffmeta'),'-map','0:v','-map_metadata','1','-map_chapters','1','-vf','fps=24,format=yuv420p','-frames:v','720','-c:v','libx264','-threads','4','-crf','12','-g','144','-movflags','+faststart',file('Chrono_Cross_R4_Menu_Details.mp4')])
}
go().catch(e=>{console.error(e);process.exitCode=1})
