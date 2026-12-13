// Draw a measurement figure directly from the CPU rectangle and pixel ledgers.
const fs = require('fs'), sharp = require('sharp')
const [pixelFile, boxFile, output] = process.argv.slice(2)
const data = JSON.parse(fs.readFileSync(pixelFile))
const title = JSON.parse(fs.readFileSync(boxFile))['51']
const W=1380, H=806
const bg='#111b27', text='#f1f1e9', faint='#afbfcd', red='#ff9c7d', green='#78e1c3'
const svg=[`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">`]
function rect(x,y,w,h,c,r=0) {
  svg.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" rx="${r}"/>`)
}
function label(x,y,str,size,c=text,weight=400,anchor='start') {
  svg.push(`<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="DejaVu Sans" font-size="${size}" font-weight="${weight}" fill="${c}">${str}</text>`)
}
rect(0,0,W,H,bg)
label(48,46,'ANOTHER RESOLUTION     /     ITEMS     /     PS1 LAYOUT',18,green,700)
label(48,106,'The final period in “power.”',43,text,700)
label(48,144,'Masamune description, line 3. The right border stays fixed while all three lines move four columns left.',22,faint)
for (const [i,key] of ['R5','R6'].entries()) {
  const {text:ink,wall}=data[key], accent=i?green:red
  const x=48+i*662, y=224, dx=14, dy=24
  label(x,199,key,26,accent,700)
  label(x+60,199,i?'2 clear columns':'2 columns overlap',25,text,700)
  rect(x-6,y-6,614,204,'#273342',5)
  rect(x,y,602,192,'#141219')
  for(let row=0;row<8;++row) for(let col=0;col<43;++col) {
    const a=ink[row][col], b=wall[row][col]
    const v=Math.max(a,b)
    if(v) rect(x+dx*col,y+dy*row,dx,dy,a>=88&&b>=88?red:`rgb(${v},${v},${v})`)
  }
  const s=x+dx*(i?38:40)
  rect(s,432,2*dx,5,accent)
  rect(s,426,2,7,accent)
  rect(s+2*dx-2,426,2,7,accent)
  label(x,464,i?'The dot clears the wall at all five cutoffs.':'Peach marks shared pixels at cutoff 88.',20,faint)
}
rect(48,493,1284,1,'#3c4a5a')
label(48,543,'Cray’s Anatomy heading',30,text,700)
label(1330,541,'Outer margins in native columns',19,faint,400,'end')
for(const [i,key] of ['R5','R6'].entries()) {
  const row=title[key][0], l=row[0][0], r=row.at(-1)[2]
  const y=570+i*63,x=130,d=4
  label(48,y+27,key,22,i?green:faint,700)
  rect(x,y,256*d,36,'#2c3b4c',3)
  rect(x+(l-238)*d,y,(r-l)*d,36,i?green:'#abbaca',3)
  label(x+(l-238+(r-l)/2)*d,y+25,'Heading',19,bg,700,'middle')
  rect(x+128*d-1,y-8,2,8,'#f3d89b')
  rect(x+128*d-1,y+36,2,8,'#f3d89b')
  label(1328,y+26,`${l-238}  /  ${494-r}`,22,i?green:faint,700,'end')
}
label(48,721,'Only the heading moves. Both body lines keep their original left edge.',21,text)
label(48,770,'Host projection using registered 480i Equipment pixels and Items draw commands. Live capture pending.',19,faint)
svg.push('</svg>')
sharp(Buffer.from(svg.join(''))).png().toFile(output).catch(e=>{ console.error(e);process.exitCode=1 })
