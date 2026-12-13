// Private registered samples and host output. Only numerical reports belong in git.
const sharp = require('sharp')
const panels = JSON.parse(require('fs').readFileSync(process.argv[2]))
const parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="956">',
               '<rect width="1440" height="956" fill="#101b27"/>']
const pale='#f5f5ea', muted='#bed0de', gold='#ffd194', mint='#73e6ce'
const layers = []
function text(x,y,s,size,color=pale,bold=false) {
  parts.push('<text x="'+x+'" y="'+y+'" font-family="DejaVu Sans" font-size="'+size+'" fill="'+color+'" font-weight="'+(bold?700:400)+'">'+s+'</text>')
}
function rule(y) {
  parts.push('<path d="M48 '+y+'h1344" stroke="#44566a"/>')
}
async function tile(rows,x,y,w,h) {
  const raw={width:rows[0].length,height:rows.length,channels:3}
  const input=await sharp(Buffer.from(rows.flat(2)),{raw}).resize(w,h,{fit:'fill',kernel:'nearest'}).png().toBuffer()
  layers.push({input,left:x,top:y})
}
async function chart(){
  text(48,49,'ANOTHER RESOLUTION     /     ELEMENTS                                      US     •     PRIVATE TEST',22,mint,true)
  text(48,114,'The ×1 badge before Tablet',52,pale,true)
  text(48,156,'R12 samples the center of the × again. The name and its right edge stay in place.',25,muted)
  rule(189)
  const cols=[['archive','Original 480i','Archived video',gold],['prior','R11  240p','Host projection',pale],['candidate','R12  240p','Host projection',mint]]
  for(const [j,[key,title,source,color]] of cols.entries()){
    const x=195+404*j
    text(x,237,title,29,color,true)
    text(x,269,source,21,muted)
    for(const [i,row] of panels.entries()){
      const y=298+120*i
      if(!j){
        text(48,y+36,['Use','Allocate','Assigned'][i],22,pale,true)
        text(48,y+68,['45.5 s','47 s','47 s'][i],19,muted)
      }
      await tile(row[key],x,y,384,100)
    }
  }
  rule(670)
  text(48,723,'Detail',23,pale,true)
  text(48,755,'Assigned',20,muted)
  for(const [j,[key,title,source,color]] of cols.entries()){
    const rows = panels[2][key]
    const crop=rows.slice(j?1:2,j?9:18).map(r=>r.slice(2,18))
    const x=195+j*404
    await tile(crop,x,694,192,160)
    text(x+212,749,['5 rows','2 rows','3 rows'][j],24,color,true)
    text(x+212,781,['9 dark pixels¹','4 dark pixels','5 dark pixels'][j],20,muted)
  }
  text(48,900,'¹ Original count from the registered texture. Enlarged pixels use nearest-neighbor scaling.',20,muted)
  text(48,933,'Projections use the native palette over a solid backdrop. The R12 badge still needs a live 640 × 240 check.',20,muted)
  parts.push('</svg>')
  await sharp(Buffer.from(parts.join(''))).composite(layers).png().toFile(process.argv[3])
}
chart().catch(e=>{console.error(e);process.exitCode=1})
