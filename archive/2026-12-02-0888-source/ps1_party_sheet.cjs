// Measurement chart for private use. Input is derived locally from the pinned BPS and video.
const sharp=require('sharp')
const data=JSON.parse(require('fs').readFileSync(process.argv[2]))
const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1100">']
const layers=[]
function rect(x,y,w,h,c){
  svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
}
function label(x,y,s,size,c,weight=500){
  svg.push('<text font-family="DejaVu Sans" font-size="'+size+'" font-weight="'+weight+'" x="'+x+'" y="'+y+'" fill="'+c+'">'+s+'</text>')
}
const gold='#ffd599', mint='#79e6ce', white='#f6f6f0', mute='#bdccd7'
async function main(){
  rect(0,0,1500,1100,'#111d29')
  label(42,56,'CHRONO CROSS    /    ANOTHER RESOLUTION     •     US    /    R9',22,mint,700)
  label(42,120,'One column of breathing room',49,white,700)
  label(42,166,'The M.RES. label moves left on Main and right on Status and Equipment. All digits keep their positions.',23,mute)
  for (const [i,s] of ['480i   /   STOCK VIDEO','240p   /   R8 MODEL','240p   /   R9 MODEL'].entries())
    label(42+480*i,240,s,23,i===2?mint:gold,700)
  const labels=[
    'Main    /    Serge     •     More space between the period and 28',
    'Main    /    Norris     •     The same adjustment before 21',
    'Status    /    Pip     •     More space after the AGL value of 20',
    'Main    /    Norris     •     HP and INNATE stay in place'
  ]
  for (const [j,row] of data.entries()){
    const y=270+j*164,zoom=j===3?2:4
    rect(42,y,1416,1,'#425768')
    label(42,y+36,labels[j],23,white)
    for(const [i,grid] of row.entries()){
      const width=grid[0].length,height=grid.length
      const input=await sharp(Buffer.from(grid.flat()),{raw:{width,height,channels:1}})
        .resize(width*zoom,height*(i===0?1:2)*zoom,{fit:'fill',kernel:'nearest'}).png().toBuffer()
      rect(42+480*i,y+56,444,78,'#000000')
      layers.push({input,left:42+480*i+Math.floor((444-width*zoom)/2),top:y+63})
    }
  }
  rect(42,930,1416,1,'#425768')
  label(42,977,'Registered monochrome crops from the original US pane. Each 240p row is doubled for comparison.',22,mute)
  label(42,1016,'Top three rows at 4× horizontal scale. HP at 2×. The models isolate the text on black.',22,mute)
  label(42,1059,'Live R9 captures and tests on both memory configurations remain open.',21,gold)
  svg.push('</svg>')
  await sharp(Buffer.from(svg.join(''))).composite(layers).png().toFile(process.argv[3])
}
main().catch(e=>{console.error(e);process.exitCode=1})
