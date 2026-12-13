// Private comparison. All projected pixels come from checked game commands.
const sharp=require('sharp')
const data=JSON.parse(require('fs').readFileSync(process.argv[2]))
const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="880">']
const layers=[]
const mint='#7ae4ce',text='#f5f5ee',muted='#c2cdd7',gold='#ffd391'
function label(x,y,s,size,c=text,bold=false){
  svg.push('<text x="'+x+'" y="'+y+'" font-family="DejaVu Sans" font-size="'+size+'" fill="'+c+'" font-weight="'+(bold?700:400)+'">'+s+'</text>')
}
function line(y){
  svg.push('<path d="M42 '+y+'h1476" stroke="#4a5967"/>')
}
async function main(){
  svg.push('<rect width="1560" height="880" fill="#111c27"/>')
  label(42,54,'CHRONO CROSS    /    ANOTHER RESOLUTION      •      US    /    ELEMENTS',21,mint,true)
  label(42,120,'One row more space above the description',49,text,true)
  label(42,164,'R10 raises only the Consumable label. The level, target, description and frame stay fixed.',25,muted)
  line(195)
  label(42,486,'Detail   /   Watch the opening parenthesis above the R in Restores.',24,text,true)
  for(const [i,g] of data.entries()){
    const x=42+i*502
    label(x,244,['Original 480i   /   archived','R9   /   projected 240p','R10   /   projected 240p'][i],25,i===2?mint:gold,true)
    const h=i===0?1:2
    for(const zoom of [2,8]){
      const detail=zoom===8
      const p=detail?g.slice(26/h,56/h).map(row=>row.slice(4,63)):g
      const width=p[0].length,height=p.length
      const buf=await sharp(Buffer.from(p.flat()),{raw:{width,height,channels:1}})
        .resize(width*zoom,height*h*zoom,{fit:'fill',kernel:'nearest'}).png().toBuffer()
      layers.push({input:buf,left:x,top:detail?510:265})
    }
  }
  line(778)
  label(42,818,'Stock video at 45.5 seconds. Models show the brightest ink at each position on black, with each 240p row doubled.',22,muted)
  label(42,853,'R9 shares two faint pixels with the R. R10 leaves one blank row between bright strokes. Live R10 capture pending.',22,mint)
  svg.push('</svg>')
  await sharp(Buffer.from(svg.join(''))).composite(layers).png().toFile(process.argv[3])
}
main().catch(e=>{console.error(e);process.exitCode=1})
