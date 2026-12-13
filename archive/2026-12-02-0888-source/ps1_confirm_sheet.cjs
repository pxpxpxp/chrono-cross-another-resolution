// Private measurement chart. Never include reference pixels in the repository.
const sharp = require('sharp')
const data = JSON.parse(require('fs').readFileSync(process.argv[2]))
const w=1480, h=1240
const layers=[], svg=['<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'">']
const fg='#f3f1e7', warm='#ffd199', cool='#83e2cf', sub='#b8c8d5'
function rect(x,y,w,h,c) {
  svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
}
function text(x,y,s,size,c=fg,b=500) {
  svg.push('<text font-family="DejaVu Sans" fill="'+c+'" font-size="'+size+'" font-weight="'+b+'" x="'+x+'" y="'+y+'">'+s+'</text>')
}
function forge(project) {
  const grid=Array.from({length:project?21:42},()=>Array(135).fill(0))
  for(const n of [9,10]){
    const base=(project?2:4)+(n-9)*(project?8:16)
    data[n][project].forEach((row,j)=>row.forEach((v,i)=>{
      grid[j+base][i]=Math.max(grid[j+base][i],v)
    }))
  }
  return grid
}
async function strip(grid,x,y,project,scale) {
  const width=grid[0].length,height=grid.length
  const input=await sharp(Buffer.from(grid.flat()),{raw:{width,height,channels:1}})
     .resize(width*scale,height*scale*(1+project),{fit:'fill',kernel:'nearest'}).png().toBuffer()
  layers.push({input,left:x,top:y})
}
async function render(){
  rect(0,0,w,h,'#101c28')
  text(52,54,'CHRONO CROSS     /     ANOTHER RESOLUTION                                  PS1 LAYOUT    R8',20,cool,700)
  text(50,120,'Letter spacing at the original anchors',50,fg,700)
  text(52,163,'Registered 480i samples and a host projection of the 240p text. Each pair uses the same horizontal scale.',23,sub)
  text(52,225,'US ORIGINAL     /     ARCHIVED INK',22,warm,700)
  text(778,225,'R8     /     PROJECTED INK',22,cool,700)
  for(const [i,n,title,note] of [
    [0,0,'Profile    /    x and m','The final t advances one column.'],
    [1,2,'Profile    /    uppercase M','Two columns remain before the right frame.'],
    [2,6,'Profile    /    lowercase m','The last line also leaves two columns.'],
    [3,7,'Roster    /    Z','Zoah and Zappa use the same Z.'],
    [4,9,'Blacksmith    /    q and p','At lower thresholds the upper p can touch the k below.']
  ]){
    const y=266+i*161
    rect(52,y-17,1376,1,'#425768')
    text(52,y+14,title,22,fg,700)
    text(778,y+14,note,21,sub)
    for(const j of [0,1]){
      const x=52+j*726
      if(n===7){
        for(const s of [7,8])await strip(data[s][j].map(row=>row.slice(0,49)),x+(s-7)*313,y+33,j,5)
      } else if(n===9) {
        await strip(forge(j),x,y+33,j,4)
      } else {
        await strip(data[n][j],x,y+40,j,4)
        rect(x+644,y+40,3,80,j?cool:warm)
      }
    }
  }
  text(52,1152,'Profile markers show the frame edge. The projection doubles each active row on a flat background.',20,sub)
  text(52,1190,'The blacksmith estimate uses isolated p, k and t samples to separate two overlapping rows. No live R8 capture.',20,sub)
  svg.push('</svg>')
  await sharp(Buffer.from(svg.join(''))).composite(layers).png().toFile(process.argv[3])
}
render().catch(e=>{console.error(e);process.exitCode=1})
