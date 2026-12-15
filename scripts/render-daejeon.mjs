// Usage: node scripts/render-daejeon.mjs path/to/three.min.js && node scripts/pt-board.mjs daejeon
import {chromium} from 'playwright';
import {mkdirSync, readdirSync, readFileSync, writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import icons from '../src/packs/daejeon/models.json' with {type:'json'};

const dest='public/img/dj', models='public/img/city/daejeon';
for(const dir of [models,dest+'/r',dest+'/t'])mkdirSync(dir,{recursive:true});
const sources={};
for(const folder of ['seosan','daejeon']){
  const dir='scripts/'+folder+'-art/';
  for(const file of readdirSync(dir)){
    sources[file.split('.')[0]]='data:image/webp;base64,'+readFileSync(dir+file).toString('base64');
  }
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',
  args:['--enable-unsafe-swiftshader']});
try{
  const p=await browser.newPage();
  const cornersOnly=process.argv.includes('--corners');
  for(const path of [process.argv[2],'scripts/dangjin/models.js','scripts/seosan.js','scripts/daejeon-relief.js','scripts/daejeon.js',
    'src/living/geo.js','src/living/cn/art.js'])await p.addScriptTag({path});
  await p.evaluate(async art=>{
    await loadSeosan(art);
    djRelief=daejeonProjector();
  },sources);
  for(const key of Object.values(icons)){
    if(cornersOnly)break;
    const name=key==='bakery'?'bakery3':key;
    // The center map and travel view use the same perspective as the raised buttons.
    const icon=await p.evaluate(({key,name})=>{
      const [w,h]=djLayout[key];
      return djRelief(name,w,h,425,false).toDataURL();
    },{key,name});
    execFileSync('convert',['png:-','-trim','+repage','-resize','252x208','-quality','92',dest+'/r/'+key+'.webp'],
      {input:Buffer.from(icon.split(',')[1],'base64')});
    for(const level of [-1,0,1,2,3]){
      const data=await p.evaluate(([key,level])=>daejeonTile(key,level),[key,level]);
      execFileSync('convert',['png:-','-resize','468x576','-quality','92',models+'/'+key+'-'+level+'.webp'],
        {input:Buffer.from(data.split(',')[1],'base64')});
    }
    console.log(key);
  }
  // Project corners onto the same four quadrilaterals as render-corners.py.
  for(const [key,id] of [['hall',0],['lake',9],['midnight',17],['station',26]]){
    const data=await p.evaluate(async([key,i])=>{
      const [x,y,w,h]=window.PACKART.chungnam.ART.corners[i],{c,q}=window.GEO.tiles[i];
      const image=new Image();image.src=daejeonTile(key,2);await image.decode();
      const canvas=document.createElement('canvas');canvas.width=w*3;canvas.height=h*3;
      const ctx=canvas.getContext('2d');
      const [a,b,,d]=q;
      ctx.scale(3,3);ctx.translate(c[0]-x,c[1]-y);
      // The southern cells are deeper and their bounds leave less headroom.
      if(i===0||i===26)ctx.scale(.955,i===0?.91:.872);
      ctx.transform(...b.map((x,k)=>x-a[k]),...d.map((x,k)=>x-a[k]),0,0);
      const m=new DOMMatrix([9.25,1.94,-1.74,7.55,0,0]).inverse();
      ctx.transform(m.a,m.b,m.c,m.d,0,0);
      ctx.drawImage(image,-6.5,-9.528,13,16);
      return canvas.toDataURL('image/webp',.94);
    },[key,id]);
    writeFileSync(dest+'/t/corner-'+id+'.webp',Buffer.from(data.split(',')[1],'base64'));
  }
}finally{await browser.close()}
