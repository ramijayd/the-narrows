const fs=require('fs')
const script=require('esbuild').buildSync({
  entryPoints:['player.js'],bundle:true,format:'iife',minify:true,write:false
}).outputFiles[0].text
const asset=(name,kind)=>'data:'+kind+';base64,'+fs.readFileSync(name).toString('base64')
const html=name=>fs.readFileSync(name,'utf8').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
let out=fs.readFileSync('player.html','utf8');
const data={
  CREDITS:html('credits.txt').replace(/https:\/\/[^\s]+/g,link=>'<a target="_blank" rel="noopener" href="'+link+'">'+link+'</a>'),
  PROMPT:html('bg-prompt.txt'),
  LICENSE:html('node_modules/three/LICENSE'),
  IMAGES:JSON.stringify(['noise.png','inlet.png','bolts.png'].map(file=>asset(file,'image/png'))),
  SOUND:JSON.stringify(asset('storm.mp3','audio/mpeg')),
  SCRIPT:script.replace(/<\/script/gi,'<\\/script')
}
for(const [key,value] of Object.entries(data))out=out.replace('__'+key+'__',()=>value)
fs.writeFileSync(process.argv[2]||'The Narrows.html',out)
