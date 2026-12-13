// Registered vertical audit. Use identical crops on the same 448-line grid.
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const dir=process.argv[2],read=f=>fs.readFileSync(path.join(dir,f))
const bands=JSON.parse(read('vertical.json')),grids={party:read('party.rgb'),equipment:read('equipment.rgb')}
const dims={width:512,height:448,channels:3}
const pixel=(buf,x,y)=>buf.subarray(3*(y*512+x),3*(y*512+x)+3)
const ink=v=>v[0]+v[1]+v[2]>=264
function render(key){
 const src=grids[key], out=Buffer.from(src)
 for(let i=0;i<448;i+=2) src.copy(out,i*1536,(i+1)*1536,(i+2)*1536)
 for(const b of bands.filter(v=>v.grid===key)){
   for(const [ch,sx,sy,w,h,x] of b.new){
     const ox=ch==='y' && b.label==='Mythril Mail'?x:sx
     const oy=ch==='y' && b.label==='Mythril Mail'?b.y:sy
     for(let i=0;i<h+(h%2);i++) for(let j=0;j<w;j++){
       const v=pixel(out,ox+j,oy+i)
       if(b.label==='Mythril Mail'&&oy+i>=b.y+16)
         pixel(src,ox+j+20,(oy+i)|1).copy(v)
       else if(ink(v)) Buffer.from([53,32,20]).copy(v)
     }
   }
   if(key==='party'&&!b.label.endsWith(' card')){
     for(let x=b.x;x<b.x+96;x++) for(let y=b.y+16;y<b.y+18;y++){
       const v=pixel(out,x,y)
       for(let k=0;k<3;k++) v[k]=Math.round(v[k]*72/128)
     }
   }
   for(const [,sx,sy,w,,x,y,draws] of b.new){
     for(const [gain,indices] of draws) indices.forEach((row,i)=>{
       for(let j=0;j<w;j++){
         const v=pixel(src,sx+j,sy+row)
         if(!ink(v))continue
         const rgb=Buffer.from([...v].map(c=>Math.round(c*gain/128)))
         for(let d=0;d<2;d++) rgb.copy(pixel(out,x+j,y+2*i+d))
       }
     })
   }
 }
 return out
}
async function make(){
 const fg='#fbf7ef',gray='#b4c1ce',mint='#80e4cb',gold='#ffca85',navy='#0e1822'
 const w=1496,h=1290,wide=660,left=52,right=784,blocks=[]
 const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'"><rect width="100%" height="100%" fill="'+navy+'"/>']
 const txt=(x,y,t,c,s,b=false)=>svg.push('<text font-family="DejaVu Sans" x="'+x+'" y="'+y+'" fill="'+c+'" font-size="'+s+'" font-weight="'+(b?700:400)+'">'+t+'</text>')
 const line=(x,y,u,v,c,weight)=>svg.push('<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" stroke-width="'+weight+'"/>')
 txt(52,49,'CHRONO CROSS    /    ANOTHER RESOLUTION',gray,19,true)
 txt(1210,49,'PS1 LAYOUT    /    R5',mint,19,true)
 txt(49,113,'Vertical alignment against the original 480i menus',fg,43,true)
 txt(left,177,'480i   /   US reference',gold,26,true)
 txt(right,177,'240p   /   R5 projection',mint,26,true)
 const data={party:render('party'),equipment:render('equipment')}
 const rows=[
  ['party',263,128,184,86,250,234,'Main    /    Kid','HP, the slash and INNATE share a baseline in the projection.',[[152,151],[170,169],[186,185],[202,201]]],
  ['party',280,218,48,24,264,566,'Main    /    Miki','The bright baseline is half a 240p row higher.',[[236,235]]],
  ['equipment',74,256,96,28,154,906,'Equipment    /    Mythril Mail','The name starts two rows higher to clear the divider.',[[278,273]]],
  ['equipment',282,340,192,30,81,1135,'Equipment    /    Description','The first line keeps its original starting position.',[[358,357]]]
 ]
 for(const [key,x,y,width,height,dh,top,section,summary,links] of rows){
   txt(left,top-18,section,fg,22,true)
   txt(right,top-18,summary,gray,20)
   for(const [buf,where] of [[grids[key],left],[data[key],right]]){
     const input=await sharp(buf,{raw:dims}).extract({left:x,top:y,width,height})
      .resize(wide,dh,{fit:'fill',kernel:sharp.kernel.nearest}).png().toBuffer()
     blocks.push({input,top,left:where})
   }
   for(const [a,b] of links){
     const y0=top+(a+1-y)*dh/height,y1=top+(b+1-y)*dh/height
     line(left+wide+22,y0,right-22,y1,'#778794',1.5)
     line(left+wide+3,y0,left+wide+22,y0,gold,3)
     line(right-22,y1,right-3,y1,mint,3)
   }
 }
 txt(left,1262,'The center marks join the last bright rows. Each 240p row is shown twice. Backgrounds are estimated. Live capture pending.',gray,20)
 await sharp(Buffer.from(svg.join('')+'</svg>')).composite(blocks).png().toFile(path.join(dir,'Chrono_Cross_R5_Vertical_Alignment.png'))
}
make().catch(e=>{console.error(e);process.exitCode=1})
