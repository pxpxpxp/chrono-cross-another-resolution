// Reproducible comparison of archived title panels and projected grayscale glyph grids.
const fs=require('fs'), path=require('path'), sharp=require('sharp')
const [dir,out]=process.argv.slice(2)
const read=n=>fs.readFileSync(path.join(dir,n))
const rows=JSON.parse(read('controller.json'))
const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1740" height="990">']
const txt='#f2f0e8', dim='#b6c3d0', mint='#74e2c7', amber='#f6c178'
function label(x,y,s,size=23,c=txt,weight=400,anchor='start'){
  svg.push(`<text x="${x}" y="${y}" fill="${c}" font-family="DejaVu Sans" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}">${s}</text>`)
}
function box(x,y,w,h,c){
  svg.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`)
}
async function draw(){
  box(0,0,1740,990,'#131e2b')
  label(52,51,'ANOTHER RESOLUTION     /     PS1 LAYOUT     /     R7',21,mint,700)
  label(52,115,'Controller titles in the original US layout',48,txt,700)
  const images=[]
  for(const mode of [0,1]){
    const x=52+836*mode
    const input=await sharp(read(mode+'.rgb'),{raw:{width:640,height:480,channels:3}})
      .extract({left:40,top:27,width:400,height:54}).resize(800,108,{kernel:'nearest'}).png().toBuffer()
    images.push({input,left:x,top:203})
    label(x,177,mode?'Battle':'Field',29,txt,700)
    label(x+800,177,'480i reference  /  '+(mode?'76.8':'74.1')+' s',21,dim,400,'end')
    const row=rows.find(q=>q.mode===mode && q.row===0)
    for(const [idx,grid] of JSON.parse(read(mode+'.json')).entries()){
      const y=374+144*idx
      const rev=idx?'R7':'R6',color=idx?mint:amber
      label(x,y-16,rev+'   /   projected title',22,color,700)
      label(x+800,y-16,'Right edge   '+row[rev],21,dim,400,'end')
      box(x,y,800,90,'#0c1119')
      for(const [j,line] of grid.entries()) for(const [i,n] of line.entries()) if(n){
        const l=Math.round(i*2.5), r=Math.round((i+1)*2.5)
        box(x+l,y+20+j*4,r-l,4,`rgb(${n},${n},${n})`)
      }
      box(x+(row.stock[1]-40)*2,y+2,2,12,dim)
      box(x+(row[rev]-40)*2,y+73,2,15,color)
    }
  }
  box(52,649,1636,2,'#394b5e')
  label(52,707,'Distance from the original right edge',31,txt,700)
  label(1688,707,'Columns at 640 wide   /   closer to zero is better',22,dim,400,'end')
  const sorted=[rows[0],rows[5],...rows.slice(1,5)]
  for(const [i,row] of sorted.entries()){
    const x=52+i*276
    label(x,764,row.label,23,dim)
    label(x,813,Math.abs(row.R6-row.stock[1]),34,amber,700)
    label(x+85,813,'→',31,dim)
    label(x+140,813,Math.abs(row.R7-row.stock[1]),34,mint,700)
  }
  label(52,890,'The upper panels come from the archived comparison video. The projections use sampled original letters and traced positions.',22,txt)
  label(52,933,'Ticks mark the recorded ink edge above and the projected cell edge below. Live R7 capture is still pending.',22,dim)
  svg.push('</svg>')
  await sharp(Buffer.from(svg.join(''))).composite(images).png().toFile(out)
}
draw().catch(e=>{console.error(e);process.exitCode=1})
