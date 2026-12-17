const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const html=fs.readFileSync(path.resolve(__dirname,'../../00_Podglad_D01.html'),'utf8')
const script=html.split('<script>')[1].split('</script>')[0]
class Elem{
 constructor(){this.value='';this.content='';this.children=[]}
 set innerHTML(t){this.content=t;this.children=Array.from(t.matchAll(/<button/g),()=>new Elem())}
 get innerHTML(){return this.content}
 setAttribute(){}
 getBoundingClientRect(){return {bottom:0,width:400,height:400,left:0,top:0}}
 getContext(){return {drawImage(){},beginPath(){},arc(){},fill(){},stroke(){}}}
}
const el={},document={getElementById:id=>el[id]??=new Elem()}
class Image{set src(s){assert.ok(s.startsWith('data:image/png;base64,'));this.onload()}}
eval(script+`
assert.equal(rows[selected][0],'KL25')
for(let mode of modes){
 active=mode;reset()
 for(let n=0;n<rows.length;n++){
  show(n);assert.ok($('detail').innerHTML.includes(rows[n][0]))
  if(modes.indexOf(active)<2){let z=xy(all.find(p=>p[0]==rows[n][0]));assert.ok(z.every(v=>v>=0&&v<=400))}
 }
 console.log(mode,rows.length)
}
active='Punkty';reset();$('search').value='bieznia';list();assert.ok(rows.some(r=>r[0]=='GN43'))
$('search').value='GN43';list();assert.equal(rows[selected][0],'GN43')
$('room').value='1.02';list();assert.equal(rows.length,0);reset();list('GN45')
let [xx,yy]=xy(all.find(r=>r[0]=='GN43'));$('plan').onclick({clientX:xx,clientY:yy});assert.equal(rows[selected][0],'GN43')
console.log('OK')
`)

