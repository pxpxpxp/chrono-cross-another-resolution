// Compare archived frames with the R7 command trace. Keep all media private.
const fs = require('fs')
const path = require('path')
const sharp = require('sharp')
const dir = process.argv[2]
const file = name => path.join(dir, name)
const pages = {}
const W = 1920, H = 1080, panel = 880
const raw = (width, height) => ({raw:{width, height, channels:3}})
const flat = (x, y, w=512) => 3*(x+y*w)
const bright = p => (p[0]+p[1]+p[2])/3
const get = (a, i) => a.subarray(i,i+3)
const rect = (x,y,w,h,color) => '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+color+'"/>'
const wrap = (w,h,b) => Buffer.from('<svg width="'+w+'" height="'+h+'" xmlns="http://www.w3.org/2000/svg">'+b+'</svg>')

// Check the projected ink before compositing with the original background.
// Group same-word adjacent letters. Scale thresholds by the incoming pen level.
const audit = ['view,cutoff,letters,visible,pairs,shared_rows_pairs,min_gap,max_gap,tight_pairs,M_pairs,t_pairs']
function spacing(name, rows, mask){
  for(const threshold of [64,88,112,136]){
    let letters=0, visible=0, pairs=0, ms=0, ts=0
    const gaps=[]
    for(const row of rows){
      let prev
      for(const cell of row){
        const [,,width,,x,y,passes,level,,letter]=cell
        if(!letter){prev=null;continue}
        const lines = new Map()
        const height=Math.max(...passes.map(p=>p[1].length))
        for(let top=y;top<y+height;top++){
          const lit=[]
          for(let u=x;u<x+width;u++) if(mask[top*512+u]*128>=threshold*level) lit.push(u)
          if(lit.length) lines.set(top,lit)
        }
        letters++
        if(lines.size) visible++
        if(prev && x-prev.end===1){
          pairs++
          const widths=[]
          for(const [k,lit] of lines) if(prev.lines.has(k)) widths.push(lit[0]-prev.lines.get(k).at(-1)-1)
          if(widths.length){
            if(letter==='M'||prev.letter==='M') ms++
            if(letter==='t') ts++
            gaps.push(Math.min(...widths))
          }
        }
        prev={end:x+width,letter,lines}
      }
    }
    const tight=gaps.filter(v=>v<1).length
    if(tight || !gaps.length) throw Error('Check '+name+' at '+threshold)
    audit.push([name,threshold,letters,visible,pairs,gaps.length,Math.min(...gaps),Math.max(...gaps),tight,ms,ts].join(','))
  }
}
const observations = new Map()
async function page(name, collect) {
  const photo = name==='equipment' || name==='party'
  const width = photo ? 512 : 640, height = photo ? 448 : 480, lines = photo ? 224 : 216
  const rows = JSON.parse(fs.readFileSync(file(name+'.json')))
  const input = fs.readFileSync(file(name+'.rgb'))
  if(input.length!==3*width*height) throw Error('Wrong input length')
  const original = Buffer.alloc(512*lines*6), next = Buffer.alloc(512*lines*3)
  // Geometric registration to the crop in the specific archive, not an assumed TV phase.
  for(let y=0; y<lines*2; y++) for(let x=0; x<512; x++){
    const i = flat(Math.floor((x+.5)*width/512),Math.floor((y+.5)*height/(2*lines)),width)
    input.copy(original,flat(x,y),i,i+3)
    if(y%2===1) input.copy(next,flat(x,y>>1),i,i+3)
  }
  if(collect) {
    for(const row of rows) for(const [sx,sy,w,h,,,,level,,ch,uv] of row){
      if(photo || level!==128 || !ch) continue
      const key = [uv,w,h].join('-')
      if(!observations.has(key)) observations.set(key,Array.from({length:w*h},()=>[]))
      const samples = observations.get(key)
      for(let y=0;y<h;y++) for(let x=0;x<w;x++){
        samples[y*w+x].push(bright(get(original,flat(sx+x,sy+y))))
      }
    }
    return
  }
  // Only the registered text is projected. Keep stock background, sprites and controls as context.
  for(const [j,row] of rows.entries()){
    const left = row[0][0], right = row.at(-1)[0]+row.at(-1)[2]
    const top = row[0][1], bottom = Math.max(...row.map(v=>v[1]+v[3]).filter(b=>b<top+26))
    const level = row[0][7], amber = level===112
    for(let y=(top>>1)-(photo?0:1); y<Math.ceil(bottom/2)+(photo?0:1); y++){
      for(let x=left-1; x<=right; x++){
        const i = flat(x,y), rgb = get(next,i)
        if(amber && y>=top/2-1 && y<top/2+9){
          next.set([159,96,1], i)
          continue
        }
        // The archived armor y crosses the rule and reaches one row past it.
        // Keep the rule continuous using the identical adjacent stretch.
        if(name==='equipment' && j===1 && y===140){
          if(x>=94 && x<102) next.set(get(original,flat(105,281)),i)
          continue
        }
        if(bright(rgb)<(level===64 ? 53 : 68)) continue
        // Estimate the occluded brown ground from nearby bare texture.
        for(const d of [-9,10,-5,6,-12,12,1,-1]){
          const b = get(original,flat(x,2*y+d))
          if(bright(b)<50 && b[0]>b[2]+14){ next.set(b,i); break }
        }
        if(bright(get(next,i))>=53) next.set([53,32,19],i)
      }
    }
  }
  const mask = Buffer.alloc(512*lines)
  for(const [j,row] of rows.entries()){
    for(const [sx,sy,w,h,tx,ty,passes,level,cut,ch,uv] of row){
      // Reuse the registered y in the description where an armor rule covers the descender.
      const alt = name==='equipment' && j===1 && ch==='y'
      // Stabilize dim / amber samples using the same UV in bright text.
      const pool = level!==128 && observations.get([uv,w,h].join('-'))
      for(const [gain,indices] of passes) indices.forEach((yy,k)=>{
        for(let x=0; x<w; x++){
          const v = get(original,flat((alt?387:sx)+x,(alt?344:sy)+yy))
          const values = pool && pool[yy*w+x]
          let intensity = level===112 ? v[2] : bright(v)
          if(values){
            const mid = Math.floor(values.length/2)
            intensity = (values[mid]+values[values.length-1-mid])/2
          }
          if(intensity<(values?88:cut)) continue
          const lum = Math.round(intensity*gain/(values?128:level))
          mask[(ty+k)*512+tx+x]=lum
          next.set([lum,lum,lum],flat(tx+x,ty+k))
        }
      })
    }
  }
  spacing(name,rows,mask)
  const originalPanel = sharp(input,raw(width,height))
  const targetPanel = sharp(next,raw(512,lines))
  pages[name] = [await originalPanel.png().toBuffer(), await targetPanel.png().toBuffer()]
  await targetPanel.resize(640,480,{fit:'fill',kernel:'nearest'}).png().toFile(file(name+'-check.png'))
}

async function prepare(){
  for(const name of ['field','battle','custom','items']) await page(name,true)
  for(const pool of observations.values()) for(const p of pool) p.sort((a,b)=>a-b)
  for(const name of ['field','battle','custom','items','equipment','party']) await page(name)
  fs.writeFileSync(file('ink.csv'),audit.join('\n')+'\n')
}
// Rectangles are in the registered 512-wide source grid before field pairing.
// A strip wider than the viewport pans at the same rate on the two sides.
const length = n => String(n).padStart(2,'0')
const shot = (name,x,y,w,h,top,dh,dw=panel,label='') =>
  ({name,x,y,w,h,top,dh,dw,label})
const full = name => shot(name,0,0,512,432,208,660)
const scenes = [
  [4, 'Controller', 'Field screen',
    'The Field title starts in the same place.',
    'R7 uses the full title between the arrows. Only the lettering is projected over the archived menu.',
    [full('field')]],
  [5, 'Controller', 'Field commands',
    'The capital M in “Menu” keeps its original width.',
    'The lower controls show the longer right-stick instruction and the repeated Cancel command.',
    [shot('field',104,114,240,78,208,236),
     shot('field',151,168,96,22,499,170,880,'Menu Screen   /   capital M'),
     shot('field',40,346,302,72,688,180)]],
  [4, 'Controller', 'Battle screen',
    'The Battle title ends 12 display pixels before the right arrow.',
    'Character selection and target selection share the same left edge.',
    [full('battle')]],
  [6, 'Controller', 'Title spacing',
    'One column separates the two t’s in “Battle.”',
    'The camera follows the same portion of the title on both sides.',
    [shot('field',26,18,332,60,208,142),
     shot('battle',26,18,332,60,374,142),
     shot('battle',57,32,278,34,601,256,2320,'Battle title   /   moving detail')]],
  [5, 'Customize', 'Labels and values',
    'All eight rows keep the original option columns.',
    '“Memorized” leaves nine columns to the right of the text when selected.',
    [shot('custom',32,30,440,234,208,416),
     shot('custom',266,102,196,52,681,188,880,'Cursor Position and Accuracy Selection')]],
  [4, 'Items', 'Heckran Bone',
    'The description keeps its original three lines.',
    'The projection covers the description. The item and list are from the reference frame.',
    [full('items')]],
  [6, 'Items', 'Reading the description',
    'The lines start together and sit 12 active rows apart.',
    'The close-up follows the lowercase t in “Perfect,” “stock” and “to.”',
    [shot('items',230,306,274,112,208,320),
     shot('items',239,350,226,34,608,252,1860,'Second line   /   moving detail')]],
  [5, 'Equipment', 'Weapon and armor',
    'R7 lifts equipped names by two active rows.',
    'The extra space gives the tail of the y in “Mythril Mail” room above the line.',
    [shot('equipment',39,192,186,100,208,390),
     shot('equipment',76,256,94,28,655,212,880,'Mythril Mail')]],
  [5, 'Equipment', 'Description spacing',
    'R7 separates the u and t in “out” by one column.',
    'The name adjustment stays local to equipped gear. The description keeps its own baseline.',
    [shot('equipment',250,328,246,80,208,256),
     shot('equipment',282,338,123,28,548,308,1460,'First line   /   moving detail')]],
  [5, 'Main', 'Party names',
    'Kid and Miki keep their original starting positions.',
    'These names use the original letter samples. Live R7 footage is still needed to confirm the result.',
    [shot('party',262,126,90,34,208,300),
     shot('party',278,210,90,34,562,300)]]
]
const fg='#f4f5f2', sub='#b3c2cc', teal='#80e6cd', gold='#f0c889', border='#354655'
const origins=[56,984], fps=30
function label(x,y,s,fill,size,weight=500,anchor='start',tracking=0){
  return '<text x="'+x+'" y="'+y+'" font-family="Inter, DejaVu Sans" font-weight="'+weight+
      '" font-size="'+size+'" fill="'+fill+'" text-anchor="'+anchor+'" letter-spacing="'+tracking+'">'+s+'</text>'
}
function heading(index){
  const [,category,title,cap,description,panels] = scenes[index]
  let svg = rect(0,0,W,H,'#0b131c')
  svg+=label(56,48,'CHRONO CROSS',fg,23,750,'start',3)+label(295,48,'/   ANOTHER RESOLUTION',sub,23,500,'start',2)
  svg+=label(1864,48,'PS1 LAYOUT     /     '+length(index+1)+'   OF   '+length(scenes.length),sub,22,600,'end',1)
  svg+=label(54,116,category+'   /   '+title,fg,52,680)
  for(const [i,left] of origins.entries()){
    const accent=i?teal:gold
    svg+=rect(left,156,6,30,accent)
    svg+=label(left+21,180,i?'R7':'Original',accent,32,700)
    svg+=label(left+panel,180,i?'240p   /   R7 text projection':'480i   /   Archived reference',sub,25,500,'end')
    for(const p of panels) {
      svg+=rect(left-2,p.top-2,panel+4,p.dh+4,border)
      if(p.label) svg+=label(left,p.top-17,p.label,sub,22,540)
    }
  }
  svg+=rect(56,899,1808,1,border)
  svg+=label(56,951,cap,fg,35,650)
  svg+=label(56,999,description,sub,27)
  svg+=rect(56,1040,1808,5,border)
  return wrap(W,H,svg)
}
function paste(dst,src,x,y,width,h,stride=width,skip=0){
  if(x<0 || y<0 || x+width>W || y+h>H || skip<0 || skip+width>stride) throw Error('Invalid crop')
  for(let j=0;j<h;j++){
    const a = flat(skip,j,stride)
    src.copy(dst,flat(x,y+j,W),a,a+3*width)
  }
}
async function strip(p,i) {
  const {name,x,y,w,h,dw,dh} = p
  const image = sharp(pages[name][i])
  const meta = await image.metadata()
  const sy = meta.height / (['party','equipment'].includes(name)?448:432), sx=meta.width/512
  const left=Math.round(sx*x), top=Math.round(sy*y)
  const crop={left,top,width:Math.round((x+w)*sx)-left,height:Math.round((y+h)*sy)-top}
  const pixels = await image.extract(crop).resize(dw,dh,{fit:'fill',kernel:'nearest'}).removeAlpha().raw().toBuffer()
  if(pixels.length!==dw*dh*3) throw Error('Invalid layer')
  return pixels
}
async function build(index){
  const [seconds,,,,,panels]=scenes[index]
  const canvas = await sharp(heading(index)).removeAlpha().raw().toBuffer()
  const moving=[]
  for(const p of panels) for(const [side,left] of origins.entries()){
    const pixels = await strip(p,side)
    if(p.dw!==panel) moving.push([p,pixels,left])
    else paste(canvas,pixels,left,p.top,panel,p.dh)
  }
  const total = scenes.reduce((a,b)=>a+b[0],0)
  const start = scenes.slice(0,index).reduce((a,b)=>a+b[0],0)
  const progress = Buffer.alloc(panel*3*3)
  for(let x=0;x<panel*3;x++) progress.set([128,230,205],3*x)
  return num=>{
    const time = num/fps
    const t = Math.min(1,Math.max(0,(time-.85)/(seconds-1.7)))
    const slide = t<.1 ? t*t/.18 : t>.9 ? 1-(1-t)*(1-t)/.18 : (t-.05)/.9
    for(const [p,pixels,left] of moving){
      paste(canvas,pixels,left,p.top,panel,p.dh,p.dw,Math.round((p.dw-panel)*slide))
    }
    const width = Math.round(1808*(start+time+1/fps)/total)
    for(let i=0;i<5;i++) progress.copy(canvas,flat(56,1040+i,W),0,3*width)
    return canvas
  }
}
async function main(){
  await prepare()
  const output = process.argv[3]
  const {spawn} = require('child_process')
  const {once} = require('events')
  let meta = ';FFMETADATA1\n', tick=0
  for(const [s,category,title] of scenes){
    meta+='[CHAPTER]\nTIMEBASE=1/1000\nSTART='+tick+'\nEND='+(tick+=s*1000)+'\ntitle='+category+' / '+title+'\n'
  }
  fs.writeFileSync(file('film.ffmeta'),meta)
  const cmd = ['-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',W+'x'+H,'-r',String(fps),
    '-i','pipe:0','-f','ffmetadata','-i',file('film.ffmeta'),'-map','0:v','-map_chapters','1','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264',
    '-threads','6','-preset','veryfast','-crf','14','-g','60','-movflags','+faststart',
    '-metadata','title=Chrono Cross | Original 480i vs R7 240p text projection',
    '-metadata','comment=Archived stock images and host-projected lettering. No R7 gameplay.',output]
  const proc = output && spawn('ffmpeg',cmd,{stdio:['pipe','inherit','inherit']})
  const done = proc && once(proc,'close')
  for(const [index,scene] of scenes.entries()){
    const render = await build(index)
    if(!proc){
      await sharp(render(Math.floor(fps*scene[0]*.4)),raw(W,H)).png().toFile(file('chapter'+length(index+1)+'.png'))
      continue
    }
    for(let n=0;n<fps*scene[0];n++){
      // Await the write so the reused canvas cannot mutate a pending frame.
      await new Promise((resolve,reject)=>proc.stdin.write(render(n),err=>err?reject(err):resolve()))
    }
    console.log(index+1, scene[2], scene[0]*fps, 'frames')
  }
  if(proc){
    proc.stdin.end()
    const [exit] = await done
    if(exit) throw Error('Encoder returned '+exit)
  }
}
main().catch(e=>{console.error(e);process.exit(1)})
