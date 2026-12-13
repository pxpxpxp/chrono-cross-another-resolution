// Private reference chart. All positions use the recorded memory panel's own X scale.
const sharp = require('sharp')
const fs = require('fs')
const data = JSON.parse(fs.readFileSync(process.argv[2]))
const width = 1328, height = 1068, x0 = 64
const doc = ['<svg width="'+width+'" height="'+height+'" xmlns="http://www.w3.org/2000/svg">']
const layers = []
const fg='#f4f4ed', gray='#bfccd8', gold='#ffcb87', mint='#82ead1', muted='#405567'
function box(x,y,w,h,c){
  doc.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
}
function label(x,y,txt,c,size,weight=500,align='start'){
  doc.push('<text font-family="Inter, DejaVu Sans" text-anchor="'+align+'" x="'+x+'" y="'+y+
           '" font-size="'+size+'" font-weight="'+weight+'" fill="'+c+'">'+txt+'</text>')
}
async function strip(grid,y){
  const h=grid.length
  if(grid.some(line=>line.length!==400)) throw Error('Wrong width')
  const input=await sharp(Buffer.from(grid.flat()),{raw:{width:400,height:h,channels:1}})
    .resize(1200,78,{fit:'fill',kernel:'nearest'}).png().toBuffer()
  layers.push({input,left:x0,top:y})
}
async function draw(){
  box(0,0,width,height,'#0c1620')
  label(64,53,'CHRONO CROSS    /    ANOTHER RESOLUTION',gray,22,650)
  label(1264,53,'PS1 LAYOUT    /    R8',mint,22,650,'end')
  label(62,116,'Memory card prompts',fg,51,700)
  label(64,158,'Original US lettering and 240p text projected from R8 drawing commands',gray,25)
  for(const [i,n] of [38,39].entries()){
    const v=data[n], y=197+392*i
    if(v.new-v.old!==84 || v.x!==8) throw Error('Check endpoints')
    const model=Array.from({length:13},()=>Array(400).fill(33))
    v.target.forEach((line,j)=>line.forEach((ink,k)=>{
      if(ink) model[v.y+j][v.x+k]=ink
    }))
    box(64,y,1200,2,muted)
    label(64,y+42,i?'Load':'Save',fg,32,700)
    label(1264,y+42,'Shared start   X 96',gray,23,500,'end')
    label(64,y+86,'Original 480i   /   registered sample',gold,23,620)
    label(1264,y+86,'End   '+v.new,gold,23,620,'end')
    await strip(v.stock,y+102)
    label(64,y+216,'R8 240p   /   host projection',mint,23,620)
    label(1264,y+216,'End   '+v.new,mint,23,620,'end')
    await strip(model,y+232)
    const start=x0+v.x*3, old=x0+(v.old-88)*3, end=x0+(v.new-88)*3
    box(start,y+323,old-start,5,muted)
    box(old,y+323,end-old,5,mint)
    for(const [pos,c] of [[old,gray],[end,mint]])box(pos-1,y+318,3,15,c)
    label(old-12,y+359,'R7 end   '+v.old,gray,22,550,'end')
    label(end,y+359,'R8    +84 px',mint,22,620,'end')
  }
  box(64,983,1200,1,muted)
  label(64,1028,'3× horizontal detail. Grayscale samples on an estimated ground. Live R8 capture pending.',gray,23)
  await sharp(Buffer.from(doc.join('')+'</svg>')).composite(layers).png().toFile(process.argv[3])
}
draw().catch(e=>{console.error(e);process.exitCode=1})
