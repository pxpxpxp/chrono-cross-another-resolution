// Nine private technical comparisons, alternating a single row and the R2 estimate.
// Pass the calibration directory and an MP4 output filename on the command line.
const {projected,groups}=require('./ps1_sheets.cjs')
const sharp=require('sharp'),fs=require('fs'),path=require('path')
const {spawn}=require('child_process'),{once}=require('events')
const root=process.argv[2], out=process.argv[3]
const read=n=>fs.readFileSync(path.join(root,n))
const names=groups.flat()
const crop=[[314,97,34],[56,114,34],[56,210,34],[56,113,34],[304,364,34,3],[319,374,24],[136,103,33],[82,59,34],[138,365,34]]
const note=['Serge’s stats','Recovery value','Profile text','Equipment stats','Item description','Element description','Button assignments','Settings labels','Block selection']
const W=1920,H=1080,gold='#ffd192',mint='#77e2c5',ink='#fbf6ea',muted='#b3c9ce'
const frameRate=24,seconds=6
async function render(i,dual) {
  const name=names[i], src=read(name+'0.rgb')
  const windows=JSON.parse(read(name+'.json'))
  const right=projected(src,windows,dual)
  const layers=[], [x,y,height,zoomFactor=4]=crop[i]
  let svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><rect width="1920" height="1080" fill="#0b171d"/>`
  const txt=(x,y,t,n,c=ink,w=400,anchor='start')=>{svg+=`<text x="${x}" y="${y}" font-size="${n}" font-family="DejaVu Sans" font-weight="${w}" fill="${c}" text-anchor="${anchor}">${t}</text>`}
  txt(72,51,'CHRONO CROSS   /   ANOTHER RESOLUTION',22,muted)
  txt(1848,51,'PS1 LAYOUT    •    R2        /        0'+(i+1)+'   OF   09',22,muted,400,'end')
  txt(69,117,name,48,ink,700)
  txt(1848,110,'128 settings tested per menu',25,muted,400,'end')
  txt(72,173,'Archived original  ·  480i',29,gold,700)
  txt(984,173,dual?'R2 two-sample projection  ·  240p':'Single-sample projection  ·  240p',29,dual?mint:muted,700)
  for (const [left,input] of [[72,src],[984,right]]){
    const image=()=>sharp(input,{raw:{width:640,height:480,channels:3}})
    const full=await image().resize(864,648,{fit:'fill',kernel:'lanczos3'}).png().toBuffer()
    const zoom=await image().extract({left:x,top:y,width:864/zoomFactor,height})
      .resize(864,height*zoomFactor,{kernel:'nearest'}).png().toBuffer()
    layers.push({left,top:195,input:full},{left,top:870+Math.floor((136-height*zoomFactor)/2),input:zoom})
  }
  txt(72,1051,zoomFactor+'× detail    /    '+note[i],24,ink)
  txt(1848,1050,'Right side is a host model. Live verification is pending.',23,muted,400,'end')
  return sharp(Buffer.from(svg+'</svg>')).composite(layers).removeAlpha().raw().toBuffer()
}
async function encode(){
  const metadata=path.join(root,'r2.ffmeta')
  const times=names.map((name,i)=>'[CHAPTER]\nTIMEBASE=1/1\nSTART='+i*seconds+'\nEND='+(i+1)*seconds+'\ntitle='+name+'\n')
  fs.writeFileSync(metadata,';FFMETADATA1\ntitle=Another Resolution  /  PS1 Layout R2\n'+times.join(''))
  const ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',W+'x'+H,
    '-r',String(frameRate),'-i','pipe:0','-i',metadata,'-map','0:v','-map_metadata','1','-map_chapters','1',
    '-c:v','libx264','-threads','4','-preset','fast','-crf','12','-pix_fmt','yuv420p','-movflags','+faststart',out],
    {stdio:['pipe','ignore','inherit']})
  const end=once(ff,'exit')
  for(let i=0;i<names.length;i++){
    for(const dual of [false,true]){
      const frame=await render(i,dual)
      if(frame.length!==W*H*3) throw Error('size')
      for(let f=0;f<frameRate*(dual?4:2);f++){
        if(!ff.stdin.write(frame))await once(ff.stdin,'drain')
      }
    }
  }
  ff.stdin.end()
  if((await end)[0]!==0) throw Error('encode failed')
}
encode().catch(e=>{console.error(e);process.exit(1)})
