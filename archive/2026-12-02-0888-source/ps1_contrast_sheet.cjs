// Measurement chart for private use. Input is derived locally from the pinned BPS and video.
const sharp=require('sharp')
const data=JSON.parse(require('fs').readFileSync(process.argv[2]))
const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1816">']
const layers=[]
function rect(x,y,w,h,c){
  svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
}
function label(x,y,s,size,c,weight=500){
  svg.push('<text font-family="DejaVu Sans" font-size="'+size+'" font-weight="'+weight+'" x="'+x+'" y="'+y+'" fill="'+c+'">'+s+'</text>')
}
const gold='#ffd599', mint='#79e6ce', white='#f6f6f0', mute='#bdccd7'
async function main(){
  rect(0,0,1360,1816,'#111d29')
  label(48,60,'CHRONO CROSS    /    ANOTHER RESOLUTION     •     US    /    R9',22,mint,700)
  label(48,122,'Profile lettering and dim controls',46,white,700)
  label(48,170,'The archived original and the projected text use the same horizontal scale within each row.',23,mute)
  label(48,229,'480i    /    ORIGINAL VIDEO',22,gold,700)
  label(704,229,'240p    /    R9 HOST PROJECTION',22,mint,700)
  const rows=[
    [261,'Kid    /    Profile',3],
    [847,'Serge    /    Profile',3],
    [1433,'Field controller    /    Right stick action',3],
    [1574,'Customize    /    Vibration setting',4]
  ]
  for (const [j,pair] of data.entries()){
    const [y,title,zoom]=rows[j]
    rect(48,y,1264,1,'#425768')
    label(48,y+37,title,24,white)
    for(const [i,grid] of pair.entries()){
      const width=grid[0].length,height=grid.length
      const input=await sharp(Buffer.from(grid.flat()),{raw:{width,height,channels:1}})
        .resize(width*zoom,height*(i+1)*zoom,{fit:'fill',kernel:'nearest'}).png().toBuffer()
      const left=48+656*i
      rect(left,y+55,608,height*(i+1)*zoom,'#000000')
      layers.push({input,left:left+Math.floor((608-width*zoom)/2),top:y+55})
    }
  }
  rect(48,1741,1264,1,'#425768')
  label(48,1784,'Monochrome crops. Each R9 row is doubled. The right column isolates the text on black.',22,mute)
  svg.push('</svg>')
  await sharp(Buffer.from(svg.join(''))).composite(layers).png().toFile(process.argv[3])
}
main().catch(e=>{console.error(e);process.exitCode=1})
