// node scripts/render-miniatures.mjs path/to/three.min.js [--all | --pack=land | --pack=seosan ...]
// The default is Daejeon. Rebuild the corresponding pt-board.mjs maps afterwards.
import {chromium} from 'playwright';
import {mkdirSync, readdirSync, readFileSync, writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';

const regions={land:null,gyeongju:'gj',cheonan:'ca',seoul:'sl',daejeon:'dj',dangjin:null,chungnam:null,pyeongtaek:'pt',suncheon:'sc',seosan:'ss'};
const packs=process.argv.includes('--all')?Object.keys(regions):
  [process.argv.find(arg=>arg.startsWith('--pack='))?.slice(7)||'daejeon'];
const selected=process.argv.find(arg=>arg.startsWith('--only='))?.slice(7).split(',');
const sources={};
for(const dir of ['scripts/seosan-art/','scripts/daejeon-art/','scripts/places/','scripts/seoul-art/','scripts/cheonan-art/','scripts/gyeongju-art/']){
  for(const file of readdirSync(dir)){
    if(file==='gjexpo.webp')continue; // Rebuilt below with the board's camera.
    if(file.endsWith('.webp'))sources[file.split('.')[0]]='data:image/webp;base64,'+readFileSync(dir+file).toString('base64');
  }
}
sources.smile=sources.triad;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',
  args:['--enable-unsafe-swiftshader']});
try{
  const p=await browser.newPage();
  const printsOnly=process.argv.includes('--prints-only');
  const tilesOnly=printsOnly||process.argv.includes('--tiles-only');
  const cornersOnly=process.argv.includes('--corners');
  for(const path of [process.argv[2],'scripts/dangjin/models.js','scripts/inlay.js','scripts/printed-face.js','scripts/seosan.js',
    'scripts/daejeon-relief.js','scripts/daejeon.js','scripts/places.js','scripts/seoul.js','scripts/cheonan.js','scripts/gyeongju-tower.js','scripts/gyeongju.js','src/living/geo.js','src/living/cn/art.js'])await p.addScriptTag({path});
  await p.evaluate(async art=>{
    await loadSeosan(art);
    gyeongjuTower();
    djRelief=daejeonProjector();
  },sources);
  for(const pack of packs){
    if(!(pack in regions))throw Error('Unknown pack '+pack);
    const keys=pack==='land'?['land','land-north','foundation']:
      Object.values(JSON.parse(readFileSync('src/packs/'+pack+'/models.json')));
    const dest=regions[pack]?'public/img/'+regions[pack]:null;
    const models='public/img/city'+(pack==='land'?'':'/'+pack);
    mkdirSync(models,{recursive:true});
    if(dest)mkdirSync(dest+'/r',{recursive:true});
    for(const [index,key] of keys.entries()){
      if(cornersOnly)break;
      if(selected&&!selected.includes(key))continue;
      const north=pack==='land'?key==='land-north':
        pack==='dangjin'?['spot-4','steel','spot-5','spot-6'].includes(key):
        pack==='chungnam'?['jeongnim','muryeong','seohae','gongsan'].includes(key):index>=2&&index<=5;
      if(dest && !tilesOnly){
        const icon=await p.evaluate(({key,pack})=>{
          const [w,h]=(pack==='gyeongju'?gjLayout:pack==='cheonan'?caLayout:pack==='seoul'?seoulLayout:pack==='daejeon'?djLayout:placeLayout)[key];
          return djRelief(key==='bakery'?'bakery3':key,w,h,425,false).toDataURL();
        },{key,pack});
        execFileSync('convert',['png:-','-trim','+repage','-resize','252x208','-quality','92',dest+'/r/'+key+'.webp'],
          {input:Buffer.from(icon.split(',')[1],'base64')});
      }
      if(printsOnly && ['foundation','land-north'].includes(key))continue;
      const levels=printsOnly?[-1]:key==='foundation'?[0]:key==='land-north'?[1,2,3]:[-1,0,1,2,3];
      for(const level of levels){
        const data=await p.evaluate(({key,level,pack,north})=>pack==='gyeongju'?gyeongjuTile(key,level):pack==='cheonan'?cheonanTile(key,level):pack==='seoul'?seoulTile(key,level):pack==='daejeon'?daejeonTile(key,level):
          placeTile(key,level,north),{key,level,pack,north});
        const file=key==='foundation'?key:key+'-'+level;
        writeFileSync(models+'/'+file+'.webp',Buffer.from(data.split(',')[1],'base64'));
      }
      console.log(pack,key);
    }
    if(tilesOnly||!['seoul','daejeon','cheonan','gyeongju'].includes(pack)||selected)continue;
    mkdirSync(dest+'/t',{recursive:true});
    // Project corners onto the same four quadrilaterals as render-corners.py.
    const corners=pack==='gyeongju'?['gjhall','bomun','sillafest','gjrail']:pack==='cheonan'?['cach','cheonho','danceca','railca']:pack==='seoul'?['cityhall','bam','fireworks','rail']:['hall','lake','midnight','station'];
    for(const [index,key] of corners.entries()){
      const id=[0,9,17,26][index];
      const data=await p.evaluate(async([key,i,pack])=>{
        const [x,y,w,h]=window.PACKART.chungnam.ART.corners[i],{c,q}=window.GEO.tiles[i];
        const image=new Image();image.src=pack==='gyeongju'?gyeongjuTile(key,2):pack==='cheonan'?cheonanTile(key,2):pack==='seoul'?seoulTile(key,2):daejeonTile(key,2);await image.decode();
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
      },[key,id,pack]);
      writeFileSync(dest+'/t/corner-'+id+'.webp',Buffer.from(data.split(',')[1],'base64'));
    }
  }
}finally{await browser.close()}
