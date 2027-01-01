const assets={},pi=Math.PI,rep=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join(''),q=x=>+x.toFixed(3),esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
function add(folder,id,w,h,body,mm=w/4){assets[folder+'/'+id]=[w,h,body,mm]}
function svg([w,h,b,mm=w/4],ink='#201c17'){return '<svg xmlns="http://www.w3.org/2000/svg" width="'+q(mm)+'mm" height="'+q(mm*h/w)+'mm" viewBox="0 0 '+w+' '+h+'" color="'+ink+'" fill="'+ink+'">'+b+'</svg>'}
const group=(t,b)=>'<g transform="'+t+'">'+b+'</g>',at=(x,y,b,s=1,sy=s)=>group('translate('+q(x)+' '+q(y)+') scale('+q6(s)+' '+q6(sy)+')',b),q6=x=>+x.toFixed(7),rot=(a,b)=>group('rotate('+q(a)+')',b)
function fit([w,h,b],x,y,W,H){let k=Math.min(W/w,H/h);return at(x+(W-w*k)/2,y+(H-h*k)/2,b,k)}
const path=(d,r=0)=>'<path d="'+d+'" '+(r?'fill="none" stroke="currentColor" stroke-width="'+r+'"':'')+'/>',line=(x,y,X,Y,r=1)=>path('M'+[x,y]+'L'+[X,Y],r),box=(x,y,w,h,r=1,c=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+c+'" '+(r?'fill="none" stroke="currentColor" stroke-width="'+r+'"':'')+'/>',dot=(x,y,r)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'"/>'
let live=false
function type(s,x,y,size,width,face='Book',track=0,align=0){
 const fancy=face==='Circus',f=fonts[fancy?'Display':face],letters=Array.from(s,c=>f[c]||f['?'])
 if(!letters.length)return ''
 let n=letters.reduce((a,e)=>a+e[0]+track,0)-track,k=Math.min(size/1000,width/n),X=x-(align===0?n*k/2:align===1?n*k:0)
 if(live&&!fancy)return '<text x="'+q(X)+'" y="'+y+'" font-size="'+q(k*1000)+'" letter-spacing="'+q(track*k)+'" font-family="'+(face==='Display'?'Bodoni Moda':'Cormorant Garamond')+',serif" font-weight="'+(face==='Book'?400:700)+'" font-style="'+(face==='Italic'?'italic':'normal')+'" textLength="'+q(n*k)+'" lengthAdjust="spacingAndGlyphs">'+esc(s)+'</text>'
 let a=0,b=letters.map(([advance,d])=>{let g=d?at(a,0,path(d)):'';a+=advance+track;return g}).join('')
 if(fancy)b='<g fill="none" stroke="currentColor" stroke-width="15" stroke-linejoin="round">'+at(48,57,b)+b+'</g>'+b
 return at(X,y,b,k)
}
for(const [id,a] of Object.entries(plates))add(['cart','showman','rolls','pipes','wreath','songbird'].includes(id)?'engravings':'silhouettes',id,...a,98)
const leaf=path('M0 0C7 -27 28 -24 37 -34C34 -17 25 -4 8 -4Q16 -15 27 -24Q9 -14 0 0Z')
function flower(n=8){return rep(n,i=>rot(360*i/n,path('M0 -8Q-18 -29 0 -43Q18 -29 0 -8M0 -16Q5 -26 0 -36Q-5 -26 0 -16','').replace('<path','<path fill-rule="evenodd"')))+dot(0,0,6)}
const curl=path('M0 0C56 18 92 -16 77 -42C66 -61 40 -47 47 -31C53 -19 69 -28 61 -36C59 -39 65 -40 67 -35C71 -21 48 -15 42 -30C32 -55 68 -69 82 -44C104 -10 55 25 0 0Z')
function branch(v){
 return curl+at(15,5,leaf,.85)+at(40,4,leaf,.7,-.7)+at(82,-23,leaf,.85)+at(82,-19,rot(35,leaf),.6)+at(4,2,leaf,.62,-.62)+at(118,-54,v%2?flower(6):rot(15,leaf),.36)+at(96,-46,dot(0,0,3))
}
function sprig(i){
 let right=[branch(0),branch(1),curl+at(87,-19,curl,.62,-.62),rep(5,j=>at(22+j*22,0,leaf,.64)+at(22+j*22,0,leaf,.64,-.64))+line(10,0,153,0,3),rep(4,j=>at(24+j*34,0,flower(6),.36))+line(12,0,150,0,1),at(22,0,curl,1.4,.66)+at(22,0,curl,1.4,-.66)][i]
 return at(180,88,at(11,0,right)+at(-11,0,right,-1,1)+at(0,0,flower(8),.38))
}
const styles=['briar','dogwood','scroll','laurel','daisy','moustache']
styles.forEach((id,i)=>{
 add('flourishes',id,360,134,sprig(i),105)
 add('rules',id,560,58,line(4,28,195,28,2)+line(365,28,556,28,2)+line(24,33,176,33)+line(384,33,536,33)+fit([360,134,sprig(i)],198,0,164,53),128)
 add('rosettes',id,100,100,at(50,50,flower(i+5)),30)
})
function corner(i){
 const b=[branch(1),curl,leaf,flower(6)][i]
 return at(7,7,at(9,10,b,.72,-.72)+group('matrix(0 .72 -.72 0 10 9)',b)+at(9,9,flower(8),.28))
}
function frame(i,w=600,h=840){
 let b=box(5,5,w-10,h-10,i===2?6:2)+box(12,12,w-24,h-24,1)+box(21,21,w-42,h-42,2)
 if(i===1||i===3)for(let j=32;j<w-24;j+=12)b+=dot(j,16,2.3)+dot(j,h-16,2.3)
 if(i===1||i===3)for(let j=32;j<h-24;j+=12)b+=dot(16,j,2.3)+dot(w-16,j,2.3)
 for(let x of [1,-1])for(let y of [1,-1])b+=at(x===1?22:w-22,y===1?22:h-22,corner(i),x,y)
 return b
}
;['acanthus','beaded','chapbook','posy'].forEach((id,i)=>{
 add('borders',id,600,840,frame(i),152.4)
 add('corners',id,145,145,at(20,20,corner(i)),44)
})
function initial(c){
 let b=box(3,3,114,114,3)+box(9,9,102,102)+type(c,60,86,74,75,'Display')
 return b+at(60,60,rep(4,i=>rot(i*90,at(-43,-43,flower(6),.19)+at(-29,-43,leaf,.25,-.25)+at(29,-43,leaf,-.25,-.25)+at(0,-43,rot(90,loz()),.62))))
}
function loz(){return path('M0 -23L5 0 0 23 -5 0Z')}
for(let c of 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')add('initials',c,120,120,initial(c),25)
for(let f of ['Display','Book','Italic','Circus']){
 let body=''
 ;['ABCDEFGHI','JKLMNOPQR','STUVWXYZ','abcdefghi','jklmnopqr','stuvwxyz','0123456789','& ? ! $ £ # %'].forEach((s,j)=>body+=type(s,300,62+j*86,62,568,f,50))
 add('alphabets',f,600,700,body,155)
}
const parts=['lid','cheek','apron','pipe','crank']
const scenes=['lyre','horse','swallows','songbird','facade','engine']
for(let [i,id] of styles.entries()){
 let motif=plates[scenes[i]],a=assets['flourishes/'+id],r=assets['rosettes/'+id]
 const side=box(4,4,112,312,2,48)+box(10,10,100,300,1,42)+fit(r,28,17,64,64)+fit(motif,12,108,96,106)+fit(r,28,239,64,64)+rep(2,j=>at(60,92+j*136,rot(45,box(-6,-6,12,12,0))))
 add('case/cheek',id,120,320,side,60)
 add('case/lid',id,540,250,frame(i%4,540,250)+fit(motif,154,33,232,184)+at(61,132,branch(1),.63)+at(479,132,branch(1),-.63,.63)+at(61,136,branch(1),.63,-.63)+at(479,136,branch(1),-.63,-.63),270)
 add('case/apron',id,640,110,fit(a,4,0,255,106)+fit(motif,250,6,140,98)+fit(a,381,0,255,106),320)
 add('case/pipe',id,68,170,fit(r,6,6,56,56)+line(34,63,34,155,1.8)+rep(3,j=>at(34,88+j*27,leaf,.65)+at(34,88+j*27,leaf,-.65,.65))+dot(34,160,4),17)
 add('case/crank',id,140,140,at(70,70,rep(i+6,j=>rot(j*360/(i+6),at(0,-21,rot(-34,leaf),.83)))+box(-18,-18,36,36,2,18)+box(-65,-65,130,130,2,65)),70)
}
function grille(id){
 let b='',area=0
 function disk(x,y,r){b+=dot(q(x),q(y),r);area+=pi*r*r}
 function slot(x,y,w,h){b+=box(q(x-w/2),q(y-h/2),w,h,0,w/2);area+=w*(h-w)+pi*w*w/4}
 function rose(x,y,n,inner,outer){
 disk(x,y,inner-4)
 for(let i=0;i<n;i++){
 const p=(r,a)=>[q(x+r*Math.cos(a)),q(y+r*Math.sin(a))]
 const a=i*2*pi/n,t=.70*pi/n
 const v=[p(inner,a-t),p(outer,a-t),p(outer,a+t),p(inner,a+t)]
 b+=path('M'+v[0]+'L'+v[1]+'A'+outer+' '+outer+' 0 0 1 '+v[2]+'L'+v[3]+'A'+inner+' '+inner+' 0 0 0 '+v[0]+'Z')
 area+=t*(outer*outer-inner*inner)
 }}
 if(id==='rose-window')for(let x of [41,120,199])rose(x,50,10,19,35)
 if(id==='panpipes')for(let j=-8;j<=8;j++)slot(120+j*13,50,8,78-Math.abs(j)*6)
 if(id==='fanlight')for(let x of [36,204])rose(x,50,8,16,27)
 if(id==='fanlight')for(let j=-4;j<=4;j++)slot(120+j*11,50,6,74-8*Math.abs(j))
 if(id==='honeycomb')for(let j=0;j<7;j++)for(let i=0;i<16-j%2;i++)disk(15+14*i+j%2*7,14+j*12,4.5)
 if(id==='trellis')for(let j=0;j<5;j++)for(let i=0;i<12-j%2;i++){let x=15+i*19+j%2*9.5,y=16+j*17;b+=path('M'+x+' '+(y-10)+'l6 10-6 10-6 -10Z');area+=120}
 if(id==='sunburst'){rose(120,50,12,23,42);for(let s of [-1,1])for(let i=0;i<5;i++)slot(120+s*(54+i*12),50,7,32+i*10)}
 return {a:[240,100,b,240],area}
}
const grids=['rose-window','panpipes','fanlight','honeycomb','trellis','sunburst']
for(let id of grids)assets['openings/'+id]=grille(id).a
const label=(i,n,code,bottom)=>bottom?box(.35,.35,13.3,11.3,.18,1)+type(n,7,5.8,6,11,'Display')+type(code+' / '+i,7,9.8,2.8,11,'Display'):box(.4,.4,17.2,39.2,.2,1)+box(1.2,1.2,15.6,37.6,.12,1)+type(code,9,6,3.7,14,'Display')+fit(assets['rules/laurel'],2,7,14,2)+type(n,9,18,9,14,'Display')+line(3,21,15,21,.2)+type('CHANNEL',9,25,2.4,13,'Display',45)+type(i,9,32,6.2,13,'Display')+fit(assets['flourishes/daisy'],2,33,14,5)
function marks(notes,code,bottom){
 const w=bottom?14:18,h=bottom?12:40,cols=Math.min(5,notes.length)
 return [(w+3)*cols,(h+3)*Math.ceil(notes.length/cols),notes.map((note,j)=>at(1.5+j%cols*(w+3),1.5+Math.floor(j/cols)*(h+3),label(String(j+1).padStart(2,'0'),note,code,bottom))).join(''),(w+3)*cols]
}
for(let side of ['bottom','back']){
 let b=side==='bottom'
 assets['pipe-marks/'+side+'-blank']=marks(Array(20).fill(''),'A20',b)
 assets['pipe-marks/'+side+'-sample']=marks(['C3','D3','F#3','Bb3','G4'],'DEMO',b)
}
function page(id,maker='THE LARK & SHUTTLE WORKS',place='Front Royal, Virginia',edition='No.  1   •   Workshop Edition'){
 const cat=id.startsWith('catalog'),which=id.split('/')[1]
 let b='',t=(s,y,size,w=445,f='Book',track=0,x=300,align=0)=>b+=type(s,x,y,size,w,f,track,align),left=(s,y,z=20,x=65,w=468,f='Book')=>t(s,y,z,w,f,0,x,-1),rule=(y,i=1)=>b+=fit(assets['rules/'+styles[i]],85,y,430,40)
 if(which==='01-title'){
 b+=frame(cat?1:0)
 t(maker,107,19,298,'Display',105)
 t(cat?'An Illustrated':'The Practical',151,35,357,'Italic')
 t(cat?'CATALOGUE':'BARREL ORGAN',224,72,477,'Circus',16)
 t(cat?'OF MUSIC ROLLS & FITTINGS':'A HANDBOOK FOR THE OWNER',268,17,450,'Display',130)
 b+=fit(cat?plates.showman:plates.cart,80,286,440,323)
 rule(616,cat?3:0)
 t(edition,696,24,400,'Italic')
 t(place,754,21,350,'Display',62)
 return [600,840,b,152.4]
 }
 t(cat?'ILLUSTRATED CATALOGUE':'THE BARREL ORGAN',53,15,432,'Display',162)
 b+=line(53,68,547,68,2)+line(53,72,547,72)+line(53,769,547,769)
 t(maker,798,14,362,'Display',66)
 t(String(+which.slice(0,2)),798,18,30,'Book',0,529)
 const titles={'manual/06-procedure':'Order of Work','catalog/06-roll-card':'Record of a Roll','manual/02-chapter':'The Pipe Work','manual/03-plate':'The Music Roll','manual/04-register':'Register of Pipes','manual/05-notes':'Workshop Notes','catalog/02-feature':'The Hand Organ','catalog/03-list':'Rolls by Number','catalog/04-parts':'Sundries & Fittings','catalog/05-order':'Order Form'}
 t(titles[id],140,51,465,'Display')
 rule(150,2)
 if(which==='06-procedure'){
 left('Operation   ____________________    Plate No.  _______',222)
 for(let j=0;j<4;j++){
  let y=252+j*118
  b+=at(66,y,box(0,0,53,53,1.5)+box(4,4,45,45)+type(['I','II','III','IV'][j],26,37,29,37,'Display'))
  b+=rep(3,n=>line(137,y+17+n*30,534,y+17+n*30,.7))
 }
 t('Examined by  _____________________     Date  __________',742,20,470,'Italic')
 }else if(which==='06-roll-card'){
 b+=fit(plates.rolls,63,193,181,145)
 left('Roll No.   __________________',226,19,257,270)
 left('For organ   _________________',269,19,257,270)
 left('Scale   ____________________',312,19,257,270)
 t('Selections in playing order',388,28,454,'Italic')
 for(let j=0;j<5;j++){
 left(['I.','II.','III.','IV.','V.'][j],443+j*48,20,76,44,'Display')
 b+=line(132,445+j*48,528,445+j*48)
 }
 left('Class   ____________________     Price   ____________',697)
 t('Quote the roll number with your order.',746,18,452,'Italic')
 }else if(which==='02-chapter'){
 b+=fit(plates.pipes,90,198,420,232)
 t('Fig. 1.   Stopped wooden pipes.',462,21,401,'Italic')
 b+=at(62,493,initial('E'),.62)
 ;['ach pipe has a place in the scale. Before removing','a pipe, enter its mark in the register and note the','channel to which it belongs.'].forEach((s,i)=>left(s,508+i*27,22,149,382))
 left('I.    The mark upon the back.',617,25,65,450,'Italic')
 left('Write the note with its octave and the scale reference.',650,22)
 left('II.   The mark beneath.',696,25,65,450,'Italic')
 left('Leave the wind inlet clear. Use the back if space is short.',729,22)
 }else if(which==='03-plate'||which==='02-feature'){
 b+=fit(cat?plates.cart:plates.rolls,72,193,456,338)
 t(cat?'No. 101    •    The Lark':'Plate II.   Supply roll & take-up spool.',565,26,460,'Italic')
 let rows=cat?['Scale & compass','Case finish','Terms of supply','Price complete']:['Roll reference','Tracker scale','Direction of travel','Remarks']
 rows.forEach((v,i)=>{left(v,612+i*41,20);b+=line(248,614+i*41,530,614+i*41)})
 }else if(which==='04-parts'){
 ;[[plates.rolls,'Spare rolls'],[plates.pipes,'Stopped pipes'],[plates.lyre,'Case ornaments']].forEach(([img,v],i)=>{
 let y=192+186*i;b+=fit(img,62,y,182,145)+line(62,y+165,538,y+165)
 left(v,y+39,28,260,273,'Display');left('Item No.   ______      Size   ______',y+83,19,260,273);left('Finish   _________     Price  _____',y+123,19,260,273)})
 }else if(which==='05-notes'){
 left('Instrument    ____________________     Date   __________',220)
 b+=rep(13,i=>line(66,260+i*34,534,260+i*34,.65))+fit(plates.swallows,212,674,176,80)
 }else{
 let register=!cat,order=which==='05-order'
 left(register?'Scale   ____________     Tracker viewed from   ___________':order?'Name   _______________________     Date   __________':'For instrument   ________________     Scale   _________',214)
 if(order)left('Address   _________________________________________',254)
 const xs=register?[56,126,213,308,540]:order?[56,147,222,428,540]:[56,130,347,455,540],headers=register?['Channel','Pitch','Rank','Position & remarks']:order?['Item','Qty.','Description','Amount']:['No.','Title & selections','Class','Price']
 const n=register?20:order?8:10,y=order?282:239,h=register?22:43
 b+=box(56,y,484,34+h*n)+line(56,y+34,540,y+34,2)
 headers.forEach((v,j)=>{t(v,y+23,17,xs[j+1]-xs[j]-10,'Display',0,(xs[j]+xs[j+1])/2);if(j)b+=line(xs[j],y,xs[j],y+34+h*n)})
 b+=rep(n,i=>(i?line(56,y+34+h*i,540,y+34+h*i,.65):'')+(register?type(('0'+(i+1)).slice(-2),91,y+50+i*h,16,40):''))
 if(order){left('Delivery   ____________________      Total   __________',704);left('Signed     _____________________________________',746)}
 if(cat&&!order)t('Quote the roll number and instrument scale when ordering.',745,18,473,'Italic')
 }
 return [600,840,b,152.4]
}
const pages=['manual/01-title','manual/02-chapter','manual/03-plate','manual/04-register','manual/05-notes','manual/06-procedure','catalog/01-title','catalog/02-feature','catalog/03-list','catalog/04-parts','catalog/05-order','catalog/06-roll-card']
for(let id of pages)assets[id]=page(id)
// Narrow designs are confined to the face above the speaking mouth.
const stem=line(34,55,34,156,2)+rep(3,j=>at(34,88+j*27,leaf,.65)+at(34,88+j*27,leaf,-.65,.65))+dot(34,160,4)
const lozenge=path('M0 -15L8 0 0 15 -8 0ZM0 -8L-4 0 0 8 4 0Z')
styles.forEach((id,i)=>{
 const motifs=[
 fit(assets['rosettes/briar'],6,6,56,56)+stem,
 fit(plates.lyre,3,7,62,54)+at(34,80,lozenge)+at(34,114,lozenge)+at(34,148,lozenge),
 rep(3,j=>at(j%2?60:8,37+j*49,curl,j%2?-.6:.6,.6)),
 rep(6,j=>at(34,36+j*24,leaf,.78)+at(34,36+j*24,leaf,-.78,.78))+line(34,14,34,161,3),
 rep(3,j=>at(34,32+j*53,flower(7),.57)),
 at(34,86,lozenge,2.9,4.9)+line(6,17,6,154,2)+line(62,17,62,154,2)+dot(34,86,6)]
 assets['case/pipe/'+id][2]=motifs[i]
 const fields=[at(0,-21,rot(-34,leaf),.83),at(0,-43,flower(6),.41),at(-12,-35,curl,.39,.39),at(0,-42,lozenge,1.7,1.3),at(0,-43,rot(45,box(-9,-9,18,18,3)))+dot(0,-43,5),path('M-3 -25Q-21 -43 0 -60Q21 -43 3 -25Q11 -46 0 -51Q-10 -43 -3 -25Z')]
 const n=[6,7,8,8,10,9][i]
 assets['case/crank/'+id][2]=at(70,70,rep(n,j=>rot(j*360/n,fields[i]))+box(-18,-18,36,36,2,18)+box(-65,-65,130,130,2,65))
})
function cabinet(selected){
 const chosen=(p,x,y,w,h)=>fit(assets['case/'+p+'/'+selected[p]],x,y,w,h)
 let b=box(30,39,660,398,4,5)+box(23,24,674,15,3,3)+box(17,16,686,7,2,3)+box(20,438,680,14,3,3)+box(11,453,698,9,2,2)
 b+=chosen('cheek',38,47,110,285)+chosen('cheek',572,47,110,285)+chosen('apron',65,338,590,95)
 b+=box(150,53,420,272,3,8)+box(158,61,404,256,1,5)
 b+=rep(13,j=>{
  let h=223-Math.abs(6-j)*17,x=168+j*29.7,y=310-h
  return box(x,y,26,h,1.6)+box(x+9,y-10,8,10,1)+box(x+2,276,22,7,0)+line(x+3,290,x+23,290)+chosen('pipe',x+4,y+6,18,264-y)
 })
 b+=line(40,333,680,333,2)+line(690,205,731,205,8)+line(731,205,731,279,7)+box(726,268,62,20,2,9)
 return [810,480,b,290]
}
