// Show the reference menu around the exact crops in the private R3 diagram.
const fs=require('fs'),sharp=require('sharp'),path=require('path')
const {execFileSync:run}=require('child_process')
const dir=process.argv[2],file=n=>path.join(dir,n), W=1920,H=1080
const cases=[
  ['Main','Party names','party',280,218,48,24,251,192,'Miki','The M now uses eight rows.','The underline is lighter than the letter strokes.'],
  ['Equipment','Equipped armor','equipment',74,256,96,28,510,112,'Mythril Mail','The name moves up two rows.','Watch the tail of the y above the divider.'],
  ['Equipment','Description','equipment',281,340,192,30,674,60,'Silver Swallow','Check both forms of M.','The period also keeps all three source rows.'],
  ['Equipment','Line spacing','weapon',254,330,240,90,805,180,'Sea Swallow','Line spacing increases from eight to twelve rows.','The third line stays inside the description panel.']
]
const sheet=file('Chrono_Cross_R3_Menu_Comparison.png')
const navy='#0f1922',white='#fbf6ec',muted='#b8c7cf',mint='#83e4c9',sand='#ffd295'
const rect=(x,y,w,h,fill)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'"/>'
const txt=(x,y,label,px,c,b=false)=>'<text x="'+x+'" y="'+y+'" font-size="'+px+'" fill="'+c+'" font-family="DejaVu Sans" font-weight="'+(b?700:400)+'">'+label+'</text>'
const svg=(w,h,body)=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'">'+body+'</svg>')
async function go(){
 const meta=[';FFMETADATA1','title=Chrono Cross / Another Resolution / PS1 Layout R3']
 for(let i=0;i<cases.length;i++){
  const [menu,subtitle,s,x,y,w,h,top,height,title,line1,line2]=cases[i]
  const buf=fs.readFileSync(file(s+'.rgb')), rows=buf.length/1536
  const left=68,up=240,r=938,factor=1.92, dw=922,dh=Math.min(346,Math.round(height*factor))
  const base=svg(W,H,rect(0,0,W,H,navy)+txt(66,66,'CHRONO CROSS     /     ANOTHER RESOLUTION',24,muted,true)+
    txt(1600,66,'PS1 LAYOUT   /   R3',24,mint,true)+txt(64,145,menu+'    /    '+subtitle,52,white,true)+
    txt(68,219,'Original US menu   ·   480i reference',28,muted,true)+
    txt(r,219,'R2   /   240p projection',28,sand,true)+txt(r,618,'R3   /   240p projection',28,mint,true)+
    rect(r,240,dw,348,'#0a121a')+rect(r,638,dw,348,'#0a121a')+
    txt(68,914,title,32,white,true)+txt(68,957,line1,25,mint,true)+txt(68,999,line2,24,muted)+
    txt(r,1041,'Host projections from archived pixels and patch commands. Live capture pending.',21,muted))
  const raw=await sharp(buf,{raw:{width:512,height:rows,channels:3}}).resize(800,600,{fit:'fill',kernel:'nearest'}).png().toBuffer()
  const box=svg(800,600,'<rect x="'+(x*800/512-4)+'" y="'+(y*600/rows-4)+'" width="'+(w*800/512+8)+'" height="'+(h*600/rows+8)+'" stroke="'+mint+'" stroke-width="3" fill="none"/>')
  const parts=[{input:raw,left,top:up},{input:box,left,top:up}]
  for(let j=0;j<2;j++){
   let input=await sharp(sheet).extract({left:[556,1064][j],top,width:480,height})
       .resize(dw,dh,{kernel:'nearest',fit:'fill'}).png().toBuffer()
   parts.push({input,left:r,top:Math.floor((348-dh)/2)+(j?638:240)})
  }
  await sharp(base).composite(parts).png().toFile(file('view'+i+'.png'))
  meta.push('[CHAPTER]','TIMEBASE=1/1000','START='+6000*i,'END='+6000*(i+1),'title='+title)
 }
 fs.writeFileSync(file('r3.ffmeta'),meta.join('\n')+'\n')
 run('ffmpeg',['-y','-v','error','-framerate','1/6','-i',file('view%d.png'),'-i',file('r3.ffmeta'),'-map','0:v','-map_metadata','1','-map_chapters','1','-vf','fps=24,format=yuv420p','-frames:v','576','-c:v','libx264','-threads','4','-crf','12','-g','144','-movflags','+faststart',file('Chrono_Cross_R3_Menu_Details.mp4')])
}
go().catch(e=>{console.error(e);process.exitCode=1})
