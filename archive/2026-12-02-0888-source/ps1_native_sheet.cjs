// Measurement chart for private use. Input is derived locally from the pinned BPS and video.
const sharp=require('sharp')
const data=JSON.parse(require('fs').readFileSync(process.argv[2]))
const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1216">']
const layers=[]
function rect(x,y,w,h,c){
  svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
}
function label(x,y,s,size,c,weight=500){
  svg.push('<text font-family="DejaVu Sans" font-size="'+size+'" font-weight="'+weight+'" x="'+x+'" y="'+y+'" fill="'+c+'">'+s+'</text>')
}
const gold='#ffd599', mint='#79e6ce', white='#f6f6f0', mute='#bdccd7'
async function main(){
  rect(0,0,1440,1216,'#111d29')
  label(54,58,'CHRONO CROSS    /    ANOTHER RESOLUTION     •     R8',22,mint,700)
  label(54,122,'Native menu lettering',49,white,700)
  label(54,165,'The original US panel alongside a projection from the installed textures and drawing commands.',23,mute)
  label(54,232,'480i    /    ARCHIVED VIDEO',22,gold,700)
  label(758,232,'240p    /    HOST PROJECTION',22,mint,700)
  for(const [key,y,zoom,title,note] of [
    ['profile',282,4,'Profile    /    Pip','Two columns remain before the right frame.'],
    ['analog',469,3,'Controller    /    analog heading','The small mark clears the closing parenthesis.'],
    ['recovery',630,4,'Equipment and Profile    /    Recovery','Both caption paths use the same texture.'],
    ['forge',788,5,'Blacksmith    /    inventory counts','The p and k touch at the edges of their strokes.']
  ]){
    rect(54,y-21,1332,1,'#425768')
    label(54,y+15,title,24,white,700)
    label(758,y+15,note,22,mute)
    for(const [j,grid] of data[key].entries()){
      const width=grid[0].length,height=grid.length
      const input=await sharp(Buffer.from(grid.flat()),{raw:{width,height,channels:1}})
        .resize(width*zoom,height*(j+1)*zoom,{fit:'fill',kernel:'nearest'}).png().toBuffer()
      layers.push({input,left:j?758:54,top:y+39})
    }
  }
  rect(54,1054,1332,1,'#425768')
  label(54,1106,'Both sides use the same horizontal scale. Each projected row is shown twice for comparison.',22,mute)
  label(54,1147,'Crops isolate the text. The projection uses a flat background and the dim Controller setting.',22,mute)
  label(54,1185,'Live R8 captures are still pending.',21,gold)
  svg.push('</svg>')
  await sharp(Buffer.from(svg.join(''))).composite(layers).png().toFile(process.argv[3])
}
main().catch(e=>{console.error(e);process.exitCode=1})
