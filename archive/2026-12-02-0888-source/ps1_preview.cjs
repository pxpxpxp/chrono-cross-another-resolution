// Compare the two vertical sample grids using exact rows of the archived WebPs.
// Source images are read from docs. Do not commit the private comparison.
const sharp = require('sharp')
const fs = require('fs')
const path = require('path')
const assert = require('assert')
const hash = data => require('crypto').createHash('sha256').update(data).digest('hex')
const inputs = [
  ['party','Party','2f93d797d64c0a49d1a21c8a432698159b5e417f400956a94322bfc88fb6ac2c'],
  ['equipment','Equipment','1e5cd0be003f9ff51ec9c989ddf29fd40cc91f411cccd0898d88e2f3c08a2361']
]
const w=1408, h=1348, stride=640*3
const cream='#faf5e8', muted='#b1c4c9', gold='#f7c580', green='#7ee0c4'
const svg=[`<svg width="${w}" height="${h}" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#0b171e"/>`]
function text(x,y,s,c,t,bold=false){
  svg.push(`<text x="${x}" y="${y}" font-size="${s}" fill="${c}" font-family="DejaVu Sans" font-weight="${bold?700:400}">${t}</text>`)
}
async function proof(){
  text(48,48,19,muted,'CHRONO CROSS   /   ANOTHER RESOLUTION')
  text(1110,48,19,muted,'R1    /    MENU PREVIEW')
  text(46,112,42,cream,'Original menu layout',true)
  text(48,177,27,gold,'480i target',true)
  text(231,176,20,muted,'Archived PS1 reference')
  text(720,177,27,green,'240p projection',true)
  text(984,176,20,muted,'Alternate rows retained')
  const layers=[]
  for(let i=0;i<inputs.length;i++){
    const [name,label,digest] = inputs[i]
    const file=fs.readFileSync(path.join(__dirname,'../../docs',name+'-stock.webp'))
    assert.strictEqual(hash(file),digest)
    const raw={width:640,height:480,channels:3}
    const src=await sharp(file).removeAlpha().raw().toBuffer()
    assert.strictEqual(src.length,stride*480)
    const row=y=>src.subarray(y*stride,(y+1)*stride)
    if(name==='equipment'){
      // Reference-only. Confirm the two separated numeral spans in the 10 field.
      const cols=[]
      for(let x=238;x<265;x++){
        for(let y=134;y<=144;y++){
          if(Math.min(...row(y).subarray(x*3,x*3+3))>112){cols.push(x);break}
        }
      }
      assert.deepStrictEqual(cols,[242,243,244,245,246,247,248,251,252,253,254,255,256,257,258,259])
      console.log('Recovery 10 spans 242–248 and 251–259 in the 640-wide reference')
    }
    // Undo only the repeated rows of the archived 448-to-480 presentation.
    // Four ties in the 15:14 nearest-neighbor cadence lie one row earlier.
    const dup=Array.from({length:32},(_,k)=>7+15*k-(k>=2&&k<=5?1:0))
    for(const y of dup) assert(row(y).equals(row(y+1)))
    const rows=Array.from({length:480},(_,i)=>i).filter(y=>!dup.includes(y))
    const reduced=Buffer.concat(Array.from({length:240},(_,y)=>{
      const line=Math.floor((y+0.5)*224/240)
      const sample=row(rows[2*line+1])
      return Buffer.concat([sample,sample])
    }))
    assert.strictEqual(reduced.length,src.length)
    const top=200+551*i
    for(const [left,input] of [[48,src],[720,reduced]]){
      text(left,top+510,20,muted,label)
      layers.push({input,raw,top,left})
    }
    console.log(name,'verified input, 448 recovered rows, 224 selected, 240 doubled presentation rows')
  }
  text(48,1318,20,cream,'Both views are visual targets. The new patches still need live captures.')
  const png = await sharp(Buffer.from(svg.join('')+'</svg>')).composite(layers).png().toBuffer()
  for (const layer of layers) {
    const pixels=await sharp(png).extract({left:layer.left,top:layer.top,width:640,height:480}).removeAlpha().raw().toBuffer()
    assert(pixels.equals(layer.input))
  }
  fs.writeFileSync(process.argv[2],png)
}
proof().catch(e=>{console.error(e); process.exitCode=1})
