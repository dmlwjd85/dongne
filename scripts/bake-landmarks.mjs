// Offline WebGL pass for the playable landmark sprites only.
// node scripts/bake-landmarks.mjs path/to/three.min.js [pack] [model ...]
import {chromium} from 'playwright';
import {readFileSync,readdirSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const [three,pack,...keys]=process.argv.slice(2);
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--enable-unsafe-swiftshader']});
try{
  for(const city of pack?[pack]:['dangjin','chungnam','pyeongtaek','suncheon','seosan']){
    const names=Object.values(JSON.parse(readFileSync('src/packs/'+city+'/models.json','utf8')));
    const p=await browser.newPage();
    for(const path of [three,'scripts/dangjin/models.js','scripts/regions.js','scripts/seosan.js'])await p.addScriptTag({path});
    await p.evaluate(()=>landmarkLighting());
    if(city==='seosan'){
      const dir='scripts/seosan-art/';
      const art=Object.fromEntries(readdirSync(dir).filter(x=>x.endsWith('.webp')).map(x=>[x.slice(0,-5),'data:image/webp;base64,'+readFileSync(dir+x).toString('base64')]));
      await p.evaluate(sources=>loadSeosan(sources),art);
    }
    for(const key of keys.length?keys:names){
      if(!names.includes(key))throw Error(key);
      for(const level of [-1,0,1,2,3]){
        const data=await p.evaluate(([city,key,level])=>city==='dangjin'?bake(key==='steel'?12:Number(key.slice(5))-1,level):regionBake(key,level),[city,key,level]);
        if(!data.startsWith('data:image/'))throw Error('Render failed '+key);
        execFileSync('convert',['-','-resize','468x576','-quality','94','public/img/city/'+city+'/'+key+'-'+level+'.webp'],{input:Buffer.from(data.split(',')[1],'base64')});
      }
      console.log(city,key);
    }
    await p.close();
  }
}finally{await browser.close()}
