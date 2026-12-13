// Pixel-grid inspection sheets from the local calibration. Keep images private.
const sharp=require('sharp'),fs=require('fs'),path=require('path'),assert=require('assert')
const root=process.argv[2]
const read=n=>fs.readFileSync(path.join(root,n))
const scores=JSON.parse(read('scores.json'))
const W=1424,H=1880, cream='#fbf5e8', gold='#ffca85', mint='#80dfc5',grey='#b8c6cb'
const groups=[['Main','Status','Profile'],['Equipment','Items','Elements'],['Controller','Customize','Memory card']]
const projected=(src,windows,dual=true)=>{
  const out=Buffer.alloc(640*480*3)
  for(let i=0;i<240;i++){
    const y=Math.floor((i+.5)*224/240)*2
    const ys=[0,1].map(d=>Math.floor((y+d+.5)*480/448))
    for(let x=0;x<640;x++){
      const ix=ys.map(v=>(v*640+x)*3)
      const main=ix[scores.primary],other=ix[1-scores.primary]
      const neutral=k=>{
        const a=src[k],b=src[k+1],c=src[k+2]
        return a+b+c>=270&&Math.max(a,b,c)-Math.min(a,b,c)<62
      }
      const fill=dual&&windows.some(([l,t,r,b])=>x>=l&&x<r&&2*i>=t&&2*i<b)
         && !neutral(main)&&neutral(other)
      for(let j=0;j<3;j++){
        let k=(i*1280+x)*3+j
        out[k]=out[k+1920]=fill?Math.round(src[other+j]*scores.gain/128):src[main+j]
      }
    }
  }
  return out
}
async function sheet(menus,index){
  const svg=[`<svg width="${W}" height="${H}" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#0c171e"/>`],layers=[]
  const text=(x,y,n,color,s,bold=false)=>svg.push(`<text x="${x}" y="${y}" fill="${color}" font-size="${n}" font-family="DejaVu Sans" font-weight="${bold?700:400}">${s}</text>`)
  text(48,49,18,grey,'CHRONO CROSS     /     ANOTHER RESOLUTION                                        ')
  text(1155,49,18,grey,'PS1 LAYOUT   •   R2    /    0'+(index+1))
  text(46,107,36,gold,'Original 480i',true)
  text(736,107,36,mint,'240p projection',true)
  menus.forEach((n,i)=>{
    const src=read(n+'0.rgb'),dst=projected(src,JSON.parse(read(n+'.json'))),top=188+i*551
    text(48,top-18,23,cream,n,true)
    text(736,top-18,21,grey,scores.menus[n].trials+' trials    /    shared text setting')
    for(let [left,input] of [[48,src],[736,dst]]){
      assert.equal(input.length,640*480*3)
      layers.push({left,top,input,raw:{width:640,height:480,channels:3}})
    }
  })
  text(48,1836,21,grey,'Archived US frames and a two-row text model. Patched footage is pending.')
  let buf=await sharp(Buffer.from(svg.join('')+'</svg>')).composite(layers).png().toBuffer()
  for (const layer of layers){
    const b=await sharp(buf).extract({left:layer.left,top:layer.top,width:640,height:480}).removeAlpha().raw().toBuffer()
    assert(b.equals(layer.input))
  }
  fs.writeFileSync(path.join(root,'PS1_Layout_R2_0'+(index+1)+'.png'),buf)
}
module.exports={projected,groups}
if(require.main===module) Promise.all(groups.map(sheet)).catch(e=>{console.error(e);process.exitCode=1})
