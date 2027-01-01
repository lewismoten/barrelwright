const fs=require('fs'),read=f=>fs.readFileSync(f,'utf8'),write=(f,s)=>{fs.mkdirSync(require('path').dirname(f),{recursive:true});fs.writeFileSync(f,s)}
const core=['letters','plates','shop'].map(f=>read('src/'+f+'.js')).join('\n')
eval(core+`
styles.forEach(id=>write('examples/'+id+'.svg',svg(cabinet(Object.fromEntries(parts.map(p=>[p,id]))))))
for(let [key,a] of Object.entries(assets))write('svg/'+key+'.svg',svg(a,'#000000'))
live=true
for(let key of pages)write('editable/'+key+'.svg',svg(page(key),'#000000'))
live=false
for(let face of ['Book','Display','Italic','Circus'])for(let c of 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'){
 const kind=/[0-9]/.test(c)?'numbers':c===c.toUpperCase()?'upper':'lower'
 write('glyphs/'+face+'/'+kind+'/'+c+'.svg',svg([120,145,type(c,60,105,100,108,face),30],'#000000'))
}
write('index.json',JSON.stringify(Object.keys(assets),null,2))
`)
if(fs.existsSync('src/app.js'))write('Organ-Print-Room.html',read('index.html').replace(/<script src="([^"]+)"><\/script>/g,(_,f)=>'<script>'+read(f)+'</script>'))
