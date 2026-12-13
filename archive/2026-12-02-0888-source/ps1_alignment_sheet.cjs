// Exact sample coordinates from ps1_alignment.py. Keep the raster private.
const fs=require('fs'), path=require('path'), sharp=require('sharp'), assert=require('assert')
const dir=process.argv[2], read=f=>fs.readFileSync(path.join(dir,f))
const bands=JSON.parse(read('cells.json')), grids={}
for(const k of ['party','equipment']) grids[k]=read(k+'.rgb')
const pixel=(buf,x,y)=>buf.subarray(3*(y*512+x),3*(y*512+x)+3)
const ink=v=>v[0]+v[1]+v[2]>=264
const dims={width:512,height:448,channels:3}
function project(b,rev){
  const src=grids[b.grid], out=Buffer.from(src)
  if(rev===0) return out
  // Keep rule edges visible. Inpaint only the observed lettering, then
  // map the two sets of samples onto the measured output rectangles.
  for(let y=0;y<448;y+=2) src.copy(out,y*1536,(y+1)*1536,(y+2)*1536)
  for(const [ch,x,y,w,h] of b.cells){
    for(let i=0;i<h+(h%2);i++) for(let j=0;j<w;j++){
      const v=pixel(out,x+j,y+i)
      if(b.label==='Mythril Mail' && y+i>=b.y+16)
        pixel(src,x+j+20,(y+i)|1).copy(v)
      else if(ink(v)) Buffer.from([53,32,20]).copy(v)
    }
  }
  if(b.grid==='party'){
    for(let x=b.x;x<b.x+96;x++) for(let y=b.y+16;y<b.y+18;y++){
      const v=pixel(out,x,y)
      for(let k=0;k<3;k++) v[k]=Math.round(v[k]*72/128)
    }
  }
  for(const [ch,x,y,w,h,top,r3,r4] of b.cells){
    for(const [gain,indices] of rev===3?r3:r4) indices.forEach((row,i)=>{
      assert(row<h)
      for(let j=0;j<w;j++){
        const v=ch==='y' && b.label==='Mythril Mail' ?
          pixel(src,387+j,344+row) : pixel(src,x+j,y+row)
        if(!ink(v)) continue
        const rgb=Buffer.from([...v].map(c=>Math.round(c*gain/128)))
        for(let dy=0;dy<2;dy++) rgb.copy(pixel(out,x+j,top+2*i+dy))
      }
    })
  }
  return out
}
const rows=[
  [4,264,134,48,24,192,'Main   /   Kid','The K and i now end on the same bright row as the d.'],
  [1,74,256,96,28,112,'Equipment   /   Mythril Mail','Both capital Ms line up with the a. The tail of the y clears the divider.'],
  [2,72,208,120,28,90,'Equipment   /   Silver Swallow','Both capital S letters sit level with the lowercase letters.'],
  [0,281,340,192,30,60,'Equipment   /   Description','The M in Made and the m in mythril now sit level with the rounded letters.'],
  [3,280,218,48,24,192,'Main   /   Miki','This name already lined up. R4 uses the same row as Kid.']
]
const fg='#faf8f1',gray='#b6c4d0',teal='#82e6cd',gold='#ffcc85',dark='#0e1822'
async function make(){
  const w=1592,h=1440
  const layers=[],svg=['<svg width="'+w+'" height="'+h+'" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="'+dark+'"/>']
  const title=(x,y,t,c,s,b=false)=>svg.push('<text font-family="DejaVu Sans" x="'+x+'" y="'+y+'" fill="'+c+'" font-size="'+s+'" font-weight="'+(b?700:400)+'">'+t+'</text>')
  const rect=(x,y,w,h,c)=>svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
  title(48,50,'CHRONO CROSS     /     ANOTHER RESOLUTION',gray,19,true)
  title(1290,50,'PS1 LAYOUT     •     R4',teal,19,true)
  title(46,113,'A shared baseline for tall and short letters',fg,43,true)
  const left=[48,556,1064]
  ;['Original 480i','R3  /  projection','R4  /  projection'].forEach((t,j)=>title(left[j],178,t,[gray,gold,teal][j],26,true))
  let top=240
  for(const [n,x,y,width,height,dh,heading,caption] of rows){
    const band=bands[n]
    title(48,top-18,heading,fg,21,true)
    title(556,top-18,caption,gray,20)
    for(const [j,rev] of [0,3,4].entries()){
      const raster=project(band,rev)
      const input=await sharp(raster,{raw:dims}).extract({left:x,top:y,width,height})
        .resize(480,dh,{fit:'fill',kernel:sharp.kernel.nearest}).png().toBuffer()
      layers.push({input,left:left[j],top})
      if(!rev) continue
      const col=rev===3?gold:teal
      const scale=480/width
      for(const [ch,xx,yy,ww,hh,drawY] of band.cells){
        if(!/[a-zA-Z]/.test(ch)||'gjpqyQ'.includes(ch)) continue
        let last=-1
        for(let i=0;i<Math.ceil(hh/2);i++) for(let k=0;k<ww;k++){
          const v=pixel(raster,xx+k,drawY+2*i)
          if(v[0]+v[1]+v[2]>=3*156) last=i
        }
        assert(last===6 || (rev===3 && last===7))
        rect(left[j]+(xx-x)*scale,top+dh+9+9*(last-6),Math.max(2,ww*scale-1),4,col)
      }
    }
    top+=dh+86
  }
  rect(48,top-26,1496,1,'#30414c')
  title(48,top+14,'Reading the marks',teal,21,true)
  title(48,top+48,'Each mark tracks the last bright row of one letter. A lower mark means one extra 240p row. Tails and punctuation are excluded.',gray,20)
  title(48,top+80,'Left column from archived US menus. R3 and R4 use measured drawing commands and estimated backgrounds. Live capture pending.',gray,20)
  await sharp(Buffer.from(svg.join('')+'</svg>')).composite(layers).png()
    .toFile(path.join(dir,'Chrono_Cross_R4_Letter_Alignment.png'))
}
if(require.main===module) make().catch(e=>{console.error(e);process.exitCode=1})
module.exports={project,rows,bands,dims}
