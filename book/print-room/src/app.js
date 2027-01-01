const $=id=>document.getElementById(id),V=id=>$(id).value
const tabs=['Manual','Catalog','Pictures','Ornaments','Lettering','Casework','Pipe marks','Sound openings']
const labels=s=>s.split('/').at(-1).replace(/^0\d-/,'').replaceAll('-',' ').replace(/\b\w/g,c=>c.toUpperCase())
const menu=(key,name,values)=>'<label>'+name+'<select id="'+key+'">'+values.map(s=>'<option value="'+s+'">'+labels(s)+'</option>').join('')+'</select></label>'
const input=(id,name,value,len=36)=>'<label>'+name+'<input id="'+id+'" value="'+esc(value)+'" maxlength="'+len+'"></label>'
const chosenParts=Object.fromEntries(parts.map(p=>[p,'briar']))
let assembled=false
let tab=0,items=[],current='',output,filename,settings={},custom=false
$('badge').innerHTML=svg(plates.lyre,'#efce87')
function start(i){
 for(let el of $('fields').querySelectorAll('input,textarea,select'))settings[el.id]=el.value
 tab=i;custom=false;assembled=false
 $('nav').innerHTML=tabs.map((s,j)=>'<button data-i="'+j+'" class="'+(i===j?'active':'')+'">'+s+'</button>').join('')
 $('heading').textContent=tabs[i]
 let prefix=[['manual'],['catalog'],['engravings','silhouettes'],['flourishes','rules','corners','rosettes','borders'],['alphabets','initials'],['case'],['pipe-marks'],['openings']][i]
 items=Object.keys(assets).filter(k=>prefix.includes(k.split('/')[0]))
 let f=i<2?input('maker','Maker or imprint','THE LARK & SHUTTLE WORKS')+input('town','Place of publication','Front Royal, Virginia')+input('edition','Edition line','No.  1   •   Workshop Edition'):i===4?menu('face','Type style',['Display','Book','Italic','Circus'])+input('words','Set a line','The Singing Lark',65)+'<button id=set>Set lettering</button>':i===5?menu('part','Part',['lid','cheek','apron','pipe','crank'])+input('width','Finished width in mm','270',6)+'<button id=assemble>See assembled front</button>':i===6?menu('side','Position',['back','bottom'])+input('code','Scale ID','A20',7)+'<label>Notes in channel order<textarea rows="5" id=notes placeholder="C3 D3 F#3 Bb3 …"></textarea></label><button id=sample>Try five sample notes</button><button id=blank>Blank set of 20</button>':i===7?input('panel','Panel width in mm','240',6):''
 $('fields').innerHTML=f
 for(let el of $('fields').querySelectorAll('input,textarea,select'))if(el.id in settings)el.value=settings[el.id]
 $('edit').hidden=i>1&&i!==4
 if(i===4)$('set').onclick=()=>{custom=true;render()}
 if(i===6){
 $('sample').onclick=()=>{$('notes').value='C3 D3 F#3 Bb3 G4';render()}
 $('blank').onclick=()=>{$('notes').value='';render()}
 items=[]
 }
 if(i===5)items=items.filter(s=>s.startsWith('case/'+V('part')+'/'))
 current=items[0]
 if(i===5){
 current='case/'+V('part')+'/'+chosenParts[V('part')]
 $('assemble').onclick=()=>{assembled=!assembled;render()}
 }
 tiles();render()
}
function tiles(){
 $('tiles').innerHTML=items.map((id,j)=>'<button data-j="'+j+'">'+svg(assets[id])+labels(id)+'</button>').join('')
}
function compute(){
 if(tab<2)return page(current,V('maker'),V('town'),V('edition'))
 if(tab===4&&custom){let text=V('words')||'A',w=Math.max(300,text.length*62);return [w,158,type(text,w/2,108,100,w-40,V('face')),w*.14]}
 if(tab===6){let notes=V('notes').trim().replaceAll('♭','b').replaceAll('♯','#').split(/[\s,;]+/).filter(Boolean)
 return marks(notes.length?notes.slice(0,96):Array(20).fill(''),V('code'),V('side')==='bottom')}
 let a=assets[current].slice()
 if(tab===5||tab===7)a[3]=Math.max(1,Math.min(5000,Number(V(tab===5?'width':'panel'))||a[3]))
 return a
}
function render(){
 const ink=V('ink')
 output=compute()
 let [w,h,b,mm]=output
 let name=tab===6?'Pipe '+V('side')+'s':custom?'Composed lettering':labels(current)
 filename=tab===6?'pipe-'+V('side'):custom?'lettering':current.replaceAll('/','-')
 $('caption').textContent=name+'  ·  '+q(mm)+' × '+q(mm*h/w)+' mm'
 $('art').classList.toggle('wood',tab===5||tab===7)
 if(tab===5){
 chosenParts[V('part')]=labels(current).toLowerCase()
 $('assemble').hidden=['crank','lid'].includes(V('part'))
 $('assemble').textContent=assembled?'View part only':'See assembled front'
 $('save').textContent='Save '+V('part')+' SVG'
 }else $('save').textContent='Save SVG'
 const visual=assembled?cabinet(chosenParts):output
 $('art').innerHTML=svg(visual,ink).replace('<svg ','<svg style="aspect-ratio:'+visual[0]+'/'+visual[1]+';max-width:min(100%, '+(68*visual[0]/visual[1])+'vh)" ')
 Array.from($('tiles').children).forEach((el,j)=>el.classList.toggle('active',!custom&&items[j]===current))
 $('hint').textContent=tab<2?'Select a page below. The outlined copy travels without fonts. Install the included fonts to edit body text.':tab===2?'Original illustration plates for printing. The hatching is decorative.':tab===3?'Use these on pages, music roll wrappers or painted panels.':tab===4?'Choose a specimen or set a custom line. The shadowed Circus face always uses outlines.':tab===5?'Choose an ornament to fit the part. Scale uniformly and check fine details on scrap. Avoid the mouths and moving hardware.':tab===6?'One mark per channel, up to 96. Use a dash for a vacant channel. Include the octave. The blank set has 20 positions. Keep wind inlets clear.':'Remove the filled shapes only. '+(100*grille(labels(current).toLowerCase().replaceAll(' ','-')).area/24000).toFixed(1)+'% open by area. No perimeter cut. Check bridges, tool width and clearances at finished size.'
 if(assembled)$('hint').textContent='Illustrative front with your cheek, pipe and apron selections. Save exports only the selected ornament at the width above.'
 if(tab===6&&V('notes').trim().split(/[\s,;]+/).length>96)$('hint').textContent='Only the first 96 channels are shown. Split this set before exporting.'
 $('edit').hidden=tab>1&&!(tab===4&&custom&&V('face')!=='Circus')
}
$('fields').oninput=e=>{
 if(e.target.id==='part'){$('width').value=assets['case/'+V('part')+'/briar'][3];start(5);return}
 if(tab===4)custom=true
 render()
}
$('ink').oninput=render
$('nav').onclick=e=>{if(e.target.dataset.i!=null)start(+e.target.dataset.i)}
$('tiles').onclick=e=>{let b=e.target.closest('button');if(b){custom=false;current=items[+b.dataset.j];render()}}
$('zoom').onclick=()=>{$('zoom').textContent=$('art').classList.toggle('zoom')?'Fit':'Enlarge'}
function save(edit){
 live=edit
 const data=svg(compute(),V('ink'))
 live=false
 const a=document.createElement('a');a.download=filename+(edit?'-editable':'')+'.svg';a.href=URL.createObjectURL(new Blob([data],{type:'image/svg+xml'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
$('save').onclick=()=>save(false);$('edit').onclick=()=>save(true)
start(0)
