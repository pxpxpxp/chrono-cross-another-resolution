// Diagnostic plots from archived samples and host traces. No inferred game assets in git.
const fs = require('fs'), path = require('path'), sharp = require('sharp'), assert = require('assert')
const dir=process.argv[2], read=f=>fs.readFileSync(path.join(dir,f))
const bands=JSON.parse(read('rows.json')), grids={}
for(const k of ['party','equipment','weapon']) grids[k]=read(k+'.rgb')
const pixel=(buf,x,y)=>buf.subarray(3*(y*512+x),3*(y*512+x)+3)
const bright=v=>v[0]+v[1]+v[2]>=264 && Math.max(...v)-Math.min(...v)<60
const dims={width:512,height:448,channels:3}
function simulation(src,band,rev){
  const out=Buffer.from(src), weapon=band.grid==='weapon'
  // Native background represented by a single row from each pair. Inside
  // the trace, unknown translucent edges and occlusion are approximations.
  for(let y=0;y<src.length/1536;y+=2)
    src.copy(out,y*1536,(y+1)*1536,(y+2)*1536)
  if(weapon){
    for(let y=340;y<412;y++)
      for(let x=278;x<465;x++) pixel(src,463+(x%21),y|1).copy(pixel(out,x,y))
  }else{
    for(const [x,y,w,h] of band.cells){
      for(let i=0;i<h+(h%2);i++) for(let j=0;j<w;j++){
        if(y+i>=band.y+16 && band.label==='Mythril Mail'){
          if(rev===3) pixel(src,x+j+20,(y+i)|1).copy(pixel(out,x+j,y+i))
          continue
        }
        let v=pixel(out,x+j,y+i)
        if(bright(v)) Buffer.from([50,30,20]).copy(v)
      }
    }
  }
  if(band.grid==='party' && rev===3){
    for(let j=band.x;j<band.x+96;j++) for(let i=band.y+16;i<band.y+18;i++){
      const v=pixel(out,j,i)
      for(let k=0;k<3;k++) v[k]=Math.round(v[k]*72/128)
    }
  }
  for(const [x,y,w,h,y3,r2,r3] of band.cells){
    const top=rev===2?y:y3
    for(const [level,indices] of rev===2?r2:r3) indices.forEach((row,i)=>{
      assert(row<h)
      for(let j=0;j<w;j++){
        // The divider obscures the tail on the Armor line. Register y
        // from the description on the same frame for the displaced cells.
        const tail=band.label==='Mythril Mail' && y+row>=band.y+16
        if(tail && rev===2) continue
        const v=tail ? pixel(src,387+j,344+row) : pixel(src,x+j,y+row)
        if(!bright(v)) continue
        const rgb=Buffer.from([...v].map(c=>Math.round(c*level/128)))
        for(let dy=0;dy<2;dy++) rgb.copy(pixel(out,x+j,top+2*i+dy))
      }
    })
  }
  return out
}
async function make(){
  const w=1592,h=1172,fg='#faf8f2',gray='#b5c1cf',teal='#81e2cd',gold='#ffcd8a'
  const layers=[],svg=['<svg width="'+w+'" height="'+h+'" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#0f1922"/>']
  const title=(x,y,t,c,s,b=false)=>svg.push('<text font-family="DejaVu Sans" x="'+x+'" y="'+y+'" fill="'+c+'" font-size="'+s+'" font-weight="'+(b?700:400)+'">'+t+'</text>')
  title(48,52,'CHRONO CROSS     /     ANOTHER RESOLUTION',gray,19,true)
  title(1290,52,'PS1 LAYOUT     •     R3',teal,19,true)
  title(46,116,'A steadier M and more room between lines',fg,43,true)
  const left=[48,556,1064]
  ;['Original 480i','R2  /  projection','R3  /  projection'].forEach((t,j)=>title(left[j],185,t,[gray,gold,teal][j],26,true))
  const rows=[
    [0,280,218,48,24,480,192,251,'Main    /    Miki','R3 keeps the last row and softens the underline.'],
    [2,74,256,96,28,480,112,510,'Equipment    /    Mythril Mail','R3 lifts the name two rows so the y clears the rule.'],
    [4,281,340,192,30,480,60,674,'Equipment    /    Description','The capital M, lowercase m and final period now use all their source rows.'],
    [5,254,330,240,90,480,180,805,'Equipment    /    Sea Swallow','The three lines now start 12 rows apart, up from eight.']
  ]
  for(const [n,x,y,width,height,dw,dh,top,heading,caption] of rows){
    title(48,top-19,heading,fg,21,true)
    title(558,top-19,caption,gray,20)
    const band=bands[n],src=grids[band.grid]
    for(let j=0;j<3;j++){
      const values=j===0?src:simulation(src,band,j+1)
      const input=await sharp(values,{raw:{...dims,height:values.length/1536}}).extract({left:x,top:y,width,height})
           .resize(dw,dh,{kernel:'nearest',fit:'fill'}).png().toBuffer()
      layers.push({left:left[j],top,input})
    }
  }
  svg.push('<path stroke="#374852" d="M48 1025H1544"/>')
  title(48,1073,'How to read these images',teal,21,true)
  title(48,1110,'Archived US menu crops at left. The 240p models use the output coordinates and row samples from each patch.',gray,21)
  title(48,1142,'The last example uses a compressed video frame. Pixel coverage and background are approximate. Live R3 capture is pending.',gray,21)
  const bg=Buffer.from(svg.join('')+'</svg>')
  await sharp(bg).composite(layers).png().toFile(path.join(dir,'Chrono_Cross_R3_Menu_Comparison.png'))
}
make().catch(e=>{console.error(e);process.exitCode=1})
