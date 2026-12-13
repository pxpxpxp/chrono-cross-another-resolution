// Pixel measurements on archived menu data with host-traced command positions.
const fs=require('fs'), path=require('path'), sharp=require('sharp')
const dir=process.argv[2], read=f=>fs.readFileSync(path.join(dir,f))
const bands=JSON.parse(read('tracking.json')), src=read('equipment.rgb')
const pixel=(buf,x,y)=>buf.subarray(3*(y*512+x),3*(y*512+x)+3)
const ink=v=>v[0]+v[1]+v[2]>=264
const dims={width:512,height:448,channels:3}
function projection(rev){
  const out=Buffer.from(src)
  for(let y=0;y<448;y+=2) src.copy(out,y*1536,(y+1)*1536,(y+2)*1536)
  for(const b of bands.filter(b=>b.grid==='equipment')){
    for(const [ch,,,w,h,x] of b.old){
      const y=ch==='.'?b.y+12:b.y
      for(let i=0;i<h+(h%2);i++) for(let j=0;j<w;j++){
        const v=pixel(out,x+j,y+i)
        if(b.label==='Mythril Mail' && y+i>=b.y+16)
          pixel(src,x+j+20,(y+i)|1).copy(v)
        else if(ink(v)) Buffer.from([53,32,20]).copy(v)
      }
    }
    for(const [,sx,sy,w,,x,y,draws] of b[rev]){
      for(const [gain,indices] of draws) indices.forEach((row,i)=>{
        for(let j=0;j<w;j++){
          const v=pixel(src,sx+j,sy+row)
          if(!ink(v)) continue
          const rgb=Buffer.from([...v].map(c=>Math.round(c*gain/128)))
          for(let dy=0;dy<2;dy++) rgb.copy(pixel(out,x+j,y+2*i+dy))
        }
      })
    }
  }
  return out
}
async function make(){
  const width=1440,height=1116,fg='#f7f6ed',gray='#b4c1ce',teal='#80e4cb',gold='#ffca85'
  const svg=['<svg width="'+width+'" height="'+height+'" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#0e1822"/>']
  const layers=[]
  const label=(x,y,t,c,s,b=false)=>svg.push('<text font-family="DejaVu Sans" x="'+x+'" y="'+y+'" fill="'+c+'" font-size="'+s+'" font-weight="'+(b?700:400)+'">'+t+'</text>')
  const rule=(x,y,w,h,c)=>svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
  label(52,49,'CHRONO CROSS    /    ANOTHER RESOLUTION',gray,18,true)
  label(1148,49,'PS1 LAYOUT    /    R5',teal,19,true)
  label(50,111,'One clear column before the lowercase t',fg,43,true)
  label(52,157,'Equipment menu    •    240p host projections from archived US lettering',gray,22)
  const rows=[
    [324,340,30,24,276,396,'Description   /   out',0,5],
    [79,256,84,28,739,171,'Armor   /   Mythril Mail',1,1],
    [282,340,192,30,995,80,'Full description',0,null]
  ]
  for(const [x,y,w,h,top,dh,heading] of rows) label(52,top-17,heading,fg,21,true)
  for(const [rev,left,title,color] of [['old',52,'R4    /    Touching edges',gold],['new',748,'R5    /    One pixel apart',teal]]){
    label(left,207,title,color,26,true)
    const raster=projection(rev)
    for(const [x,y,w,h,top,dh,,idx,contact] of rows){
      const input=await sharp(raster,{raw:dims}).extract({left:x,top:y,width:w,height:h})
        .resize(640,dh,{fit:'fill',kernel:'nearest'}).png().toBuffer()
      layers.push({input,left,top})
      if(contact===null) continue
      const glyphs=bands[idx][rev]
      const first=glyphs[contact],second=glyphs[contact+1]
      const s=640/w, end=first[5]+first[3]
      if(second[0]!=='t'||second[5]-end!==(rev==='old'?0:1)) throw Error('Wrong boundary')
      const pos=left+(end-x)*s
      const center=rev==='old'?pos:pos+s/2
      svg.push('<path d="M '+center+' '+(top+dh+3)+' l -8 12 h 16 z" fill="'+color+'"/>')
      if(rev==='new') rule(pos,top+dh,s,3,color)
    }
  }
  await sharp(Buffer.from(svg.join('')+'</svg>')).composite(layers).png()
    .toFile(path.join(dir,'Chrono_Cross_R5_Letter_Spacing.png'))
}
make().catch(e=>{console.error(e);process.exitCode=1})
