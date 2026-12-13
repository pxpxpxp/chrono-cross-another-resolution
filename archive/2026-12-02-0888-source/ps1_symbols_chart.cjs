// Private, numerical comparison. Never commit the input arrays or the output chart.
const sharp = require('sharp')
const data = JSON.parse(require('fs').readFileSync(process.argv[2]))
const parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="978">',
  '<rect width="1440" height="978" fill="#101b27"/>']
const layers=[]
const ink='#faf8ee',muted='#bbcad8',mint='#77e1c8',gold='#ffd296'
function label(x,y,s,size,color=ink,bold=false){
  parts.push('<text x="'+x+'" y="'+y+'" font-family="DejaVu Sans" font-size="'+size+'" fill="'+color+'" font-weight="'+(bold?700:400)+'">'+s+'</text>')
}
function rule(y){
  parts.push('<path d="M52 '+y+'h1336" stroke="#465968"/>')
}
async function cell(rows,x,y,w,h){
  const input=await sharp(Buffer.from(rows.flat()),{raw:{width:rows[0].length,height:rows.length,channels:1}})
    .resize(w,h,{kernel:'nearest',fit:'fill'}).png().toBuffer()
  layers.push({input,left:x,top:y})
}
async function draw(){
  label(52,48,'ANOTHER RESOLUTION     /     ELEMENTS     /     ASSIGNED SLOT',21,mint,true)
  label(52,110,'Reading the count beside Tablet',48,ink,true)
  label(52,151,'The 240p conversion drops two horizontal strokes from the 5. R11 keeps all 27 bright pixels in the model.',25,muted)
  rule(183)
  for(const i of [0,1]){
    const x=52+i*696
    label(x,230,i?'0.999e   ·   240p':'Original   ·   480i',26,gold,true)
    label(x+500,230,'ARCHIVE',20,muted,true)
    await cell(data.archive[i],x,248,640,112)
    label(x,444,i?'R11   ·   full-height symbols':'R10',26,i?mint:ink,true)
    label(x+500,444,'PROJECTED',20,muted,true)
    await cell(data.model[i],x,462,640,112)
  }
  label(52,612,'The small ×1 badge before Tablet is a separate glyph. It remains unchanged in R11.',22,muted)
  rule(635)
  label(52,694,'Level adjustments',28,ink,true)
  label(52,737,'R10 loses the minus sign’s bright stroke.',22,muted)
  label(52,770,'R10 loses the plus sign’s crossbar.',22,muted)
  for(const i of [0,1]){
    const x=536+i*448
    label(x,689,i?'R11   /   −2 and +4':'R10   /   −2 and +4',23,i?mint:ink,true)
    for(const j of [0,1]) await cell(data.adjust[j][i],x+204*j,706,180,168)
  }
  rule(904)
  label(52,948,'Beetle PSX archive at 47 s. Grayscale crops above, host models on flat gray below. No live R10 or R11 capture.',21,muted)
  parts.push('</svg>')
  await sharp(Buffer.from(parts.join(''))).composite(layers).png().toFile(process.argv[3])
}
draw().catch(e=>{console.error(e);process.exitCode=1})
