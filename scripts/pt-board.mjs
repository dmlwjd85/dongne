// Run after pt-geometry.py and render-miniatures.mjs. Draw once at build time.
// Only the shared dancheong frame is taken from the original Chungnam board.
import fs from 'node:fs';
import {actionEmblem} from '../src/living/dangjin36.js';
import {chromium} from 'playwright';
import pt from '../src/living/pt/map.json' with {type:'json'};
import ptIcons from '../src/packs/pyeongtaek/models.json' with {type:'json'};
import suncheon from '../src/living/sc/map.json' with {type:'json'};
import scIcons from '../src/packs/suncheon/models.json' with {type:'json'};
import seosan from '../src/living/ss/map.json' with {type:'json'};
import ssIcons from '../src/packs/seosan/models.json' with {type:'json'};
import daejeon from '../src/living/dj/map.json' with {type:'json'};
import djIcons from '../src/packs/daejeon/models.json' with {type:'json'};
import gyeongju from '../src/living/gj/map.json' with {type:'json'};
import gjIcons from '../src/packs/gyeongju/models.json' with {type:'json'};
import cheonan from '../src/living/ca/map.json' with {type:'json'};
import caIcons from '../src/packs/cheonan/models.json' with {type:'json'};
import seoul from '../src/living/sl/map.json' with {type:'json'};
import slIcons from '../src/packs/seoul/models.json' with {type:'json'};
// An unknown id used to fall through to the Pyeongtaek output directory.
const city=process.argv[2] ?? 'pyeongtaek';
const boards={
  gyeongju:['gj',gyeongju,gjIcons],
  cheonan:['ca',cheonan,caIcons],
  pyeongtaek:['pt',pt,ptIcons], suncheon:['sc',suncheon,scIcons],
  seosan:['ss',seosan,ssIcons], daejeon:['dj',daejeon,djIcons], seoul:['sl',seoul,slIcons],
};
if(!Object.hasOwn(boards,city))throw Error('지도 생성 설정이 없는 도시 '+city);
const [region,map,icons]=boards[city];
const ss=city==='seosan';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium'});
const p=await browser.newPage();
await p.addScriptTag({content:actionEmblem.toString()});
const dest='public/img/'+region+'/';
for(const dir of ['tiles','t'])fs.mkdirSync(dest+dir,{recursive:true});
const url=f=>'data:image/webp;base64,'+fs.readFileSync(f).toString('base64');
const save=(path,data)=>fs.writeFileSync(dest+path+'.webp',Buffer.from(data.split(',')[1],'base64'));
await p.addScriptTag({path:'src/living/geo.js'});
await p.addScriptTag({path:'src/living/cn/art.js'});
// The gameplay masks, coast, town anchors and camera coordinates stay in map.json.
// The paintings have an unrotated, 1170-unit square registration on the board.
const atlas=f=>url('scripts/atlas/'+f+'.webp');
const spotIds=[5,7,10,12,13,14,19,22,25,28,32,35];
const landIds=[1,3,4,6,8,11,16,17,20,21,24,26,29,31,34];
// Art direction by district, e.g. Daesan and Poseung are working ports,
// Godeok is a new town, Nagan has thatched cottages. Order follows landIds.
const seoulTowns={
  서초구:9,강남구:10,송파구:8,성동구:4,성북구:1,노원구:6,은평구:2,서대문구:5,
  마포구:11,강서구:0,구로구:3,영등포구:9,용산구:4,중구:10,종로구:7,
};
const settlements={
  gj:[2,5,7,0,3,6,7,2,5,3,0,8,11,9,10],
  ca:[2,0,8,7,5,2,6,3,0,9,10,8,11,7,5],
  sl:landIds.map(id=>seoulTowns[seoul.regions[id].district]),
  dj:[0,8,5,6,2,7,3,9,8,9,10,11,2,8,10],
  pt:[3,4,5,1,0,7,3,2,9,5,8,10,11,8,9],
  sc:[4,2,0,0,3,5,2,1,3,7,10,8,1,5,9],
  ss:[4,3,4,0,3,1,2,7,5,8,10,3,5,11,8]
};
const cornerArt={
  gj:['gjhall','bomun','sillafest','gjrail'],
  ca:['cach','cheonho','danceca','railca'],
  sl:['cityhall','bam','fireworks','rail'],
  dj:['hall','lake','midnight','station']
}[region];
const sources={
  terrain:atlas(region),towns:atlas('towns'),
  individual:Object.values(icons).map(k=>url(dest+'r/'+k+'.webp')),
  special:(cornerArt??[]).map(name=>url('scripts/'+city+'-art/'+name+'.webp')),
  rock:url('scripts/seosan-art/cliff.webp'),
  festival:cornerArt?null:ss?url('scripts/seosan-art/flowers.webp'):url(dest+'t/corner-17.webp'),
  harbor:ss?atlas('pt-sites'):null
};
const symbols={0:0,9:9,17:18,26:27};
const corners=Object.fromEntries(Object.keys(symbols).map(id=>[id,url(dest+'t/corner-'+id+'.webp')]));
await p.evaluate(async({region,map,frame,sources,landIds,spotIds,settlements})=>{
 const image=async src=>{const a=new Image();a.src=src;await a.decode();return a};
 const canvas=window.board=document.createElement('canvas');
 canvas.width=canvas.height=2048;
 const c=canvas.getContext('2d');
 c.drawImage(await image(frame),0,0);
 c.lineJoin='round';c.lineCap='round';c.imageSmoothingQuality='high';
 c.save();c.transform(1,.2,-.2,1,200,-204.8);
 c.fillStyle='#efd4a6';
 c.fill(new Path2D('M412 319L1730 307L1760 1662L304 1643Z'));
 c.clip(new Path2D('M521 420L1607 411L1625 1522L447 1503Z'));
 // West-coast alignment correction in the Pyeongtaek illustration.
 const left=region==='pt'?461:448;
 c.drawImage(await image(sources.terrain),left,393,1170,1170);
 c.fillStyle='#fff2cf28';c.fillRect(440,390,1190,1180);
 c.restore();
 // Subtle administrative seams follow the same paths the game uses for deeds.
 c.save();
 c.clip(new Path2D(map.outline),'evenodd');
 c.strokeStyle='#68522a60';c.lineWidth=1.55;
 for(const id of landIds)c.stroke(new Path2D(map.regions[id].zone));
 c.restore();

 // Cut the 4 × 3 source sheets in the offline compositor only. Feather the
 // cutout edges so the scenery joins the surrounding fields without a plaque.
 function cell(sheet,index){
   const s=document.createElement('canvas');s.width=s.height=320;
   const ctx=s.getContext('2d'),w=sheet.width/4,h=sheet.height/3;
   ctx.drawImage(sheet,w*(index%4),h*Math.floor(index/4),w,h,0,0,320,320);
   const pixels=ctx.getImageData(0,0,320,320);
   for(let y=0;y<320;y++)for(let x=0;x<320;x++){
     const a=(320*y+x)*4+3;
     pixels.data[a]=Math.max(0,pixels.data[a]-48)*255/207*Math.min(1,x/23,(319-x)/23,y/14,(319-y)/17);
   }
   ctx.putImageData(pixels,0,0);
   return s;
 }
 const townSheet=await image(sources.towns);
 const towns=Array.from({length:12},(_,i)=>cell(townSheet,i));
 const drawings=new Map();
 function place(id,art,width,height,offset){
   const [x,y]=map.regions[id].c;
   drawings.set(id,{art,x,y:y+offset,width,height});
 }
 for(const [n,id] of landIds.entries()){
   const type=settlements[n];
   place(id,towns[type],type===9?76:82,68,-14);
 }
 for(const [n,id] of spotIds.entries()){
   const art=await image(sources.individual[n]);
   // Keep the tower narrow, and put the bakery on the west bank of Daejeoncheon.
   const width=region==='gj'?[13,19].includes(id)?69:100:region==='sl'?[5,35].includes(id)?65:91:region==='dj'&&id===22?74:100;
   place(id,art,width,Math.min(92,width*art.height/art.width),-7);
   if(region==='dj'&&id===35)drawings.get(id).x-=7;
 }
 // The four actual corner buttons belong on the rim. Inside the map use
 // town hall, island, festival and transport illustrations without a base.
 if(sources.special.length){
   for(const [j,id] of [0,9,18,27].entries())place(id,await image(sources.special[j]),92,84,-7);
 }else{
   place(0,towns[11],95,81,-6);
   place(9,await image(sources.rock),85,72,-5);
   // Reuse the actual nongak performer and hooded crane from the city's festival.
   // Paths trace the figures in a normalized 320 × 320 view of the corner.
   const festival=await image(sources.festival);
   if(region==='ss')place(18,festival,98,84,-5);
   else{
     const detail=document.createElement('canvas'),pt=region==='pt';
     detail.width=pt?153:219;detail.height=pt?183:158;
     const ctx=detail.getContext('2d');
     ctx.translate(pt?-88:-34,pt?0:-42);
     ctx.clip(new Path2D(pt
       ?'M91 0L110 0Q111 18 137 35L162 39Q214 48 226 33Q233 18 195 0L211 0Q246 23 231 41Q220 55 181 55L184 70L173 94L196 105L198 139Q221 174 192 177L169 155L140 149Q113 175 114 149L108 147L114 101L132 106L116 72L101 96L96 94L118 64L139 82L126 55L130 43Q98 26 91 0Z'
       :'M36 61L80 69L125 113L159 108L157 87L174 67L187 69L190 77L205 79L208 67L247 54L222 80L196 113L178 144L162 138L153 154L162 174L214 157L180 189L103 191L66 169L95 144L40 166L56 113Z'));
     ctx.drawImage(festival,0,0,320,320);
     place(18,detail,pt?65:90,pt?78:65,-11);
   }
   place(27,region==='ss'?cell(await image(sources.harbor),0):towns[6],97,83,-5);
 }
 for(const {art,x,y,width:w,height:h} of [...drawings.values()].sort((a,b)=>a.y-b.y)){
   c.save();
   c.translate(x,y);c.rotate(.13);
   c.shadowBlur=5;c.shadowColor='#fff5c9';
   c.drawImage(art,-w/2,-h/2,w,h);
   c.shadowBlur=3;c.shadowOffsetY=2;c.shadowColor='#41230b90';
   c.drawImage(art,-w/2,-h/2,w,h);
   c.restore();
 }
 const at=(x,y,fn)=>{c.save();c.translate(x,y);fn();c.restore()};
 const rect=(x,y,w,h,k,r)=>{c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=k;c.fill()};
 const paper='#fcf2d8';
 // The four corner sprites include their own plinths. Leave bare wood below.
 // Non-property actions are permanent parts of the frame.
 for(const i of [2,22,29,32]){
   const [x,y]=window.GEO.tiles[i].c;
   at(x,y,()=>{c.rotate(.2);for(const [dy,k] of [[8,'#885131'],[2,'#e8b366'],[0,paper]])rect(-57,dy-49,114,98,k,12);
     actionEmblem(c,i===29)});
 }
},{region,map,frame:url('public/img/cn/base.webp'),sources,landIds,spotIds,settlements:settlements[region]});
for(const [season,filter] of Object.entries({base:'none',gray:'grayscale(.95) brightness(.98)',
 'base-spring':'saturate(1.1) brightness(1.05) hue-rotate(-8deg)',
 'base-summer':'saturate(1.3) contrast(1.06) brightness(1.02)',
 'base-autumn':'sepia(.32) saturate(1.35) hue-rotate(-16deg)',
 'base-winter':'saturate(.55) brightness(1.12) contrast(.93) hue-rotate(6deg)'})){
 const tiles=await p.evaluate(({filter,season})=>{
   const temp=document.createElement('canvas');temp.width=temp.height=2048;
   const c=temp.getContext('2d');c.filter=filter;c.drawImage(board,0,0);
   const images={};
   const exportPart=(key,w,h,x,y,size)=>{
     const part=document.createElement('canvas');part.width=w;part.height=h;
     part.getContext('2d').drawImage(temp,x,y,size||w,size||h,0,0,w,h);
     images[key]=part.toDataURL('image/webp',.91);
   };
   if(season==='base'){exportPart('base',2048,2048,0,0);exportPart('base-s',1024,1024,0,0,2048)}
   for(let i=0;i<4;i++)for(let j=0;j<4;j++){
     const x=Math.max(0,j*512-2),y=Math.max(0,i*512-2);
     exportPart('tiles/'+season+'-'+i+j,Math.min(2048,(j+1)*512+2)-x,Math.min(2048,(i+1)*512+2)-y,x,y);
   }
   return images;
 },{filter,season});
 for(const [key,data] of Object.entries(tiles))save(key,data);
}
// The home panel shows a furnished board, while the playable board starts empty.
const home=await p.evaluate(async ({models,land,northLand,corners})=>{
 const c=board.getContext('2d');
 const im=async src=>{const i=new Image();i.src=src;await i.decode();return i};
 const houses=await Promise.all(land.map(im));
 const northHouses=await Promise.all(northLand.map(im));
 const geo=window.GEO.tiles.slice();geo.splice(13,0,geo[13]);
 for(let i=10;i<=17;i++){
   const d=(13.5-i)*126, a=Math.atan2(161.9,849.2);
   geo[i]={c:[1198.3+Math.cos(a)*d,374.9+Math.sin(a)*d]};
 }
 for(const [i,data] of Object.entries(corners)){
   c.drawImage(await im(data),...window.PACKART.chungnam.ART.corners[i]);
 }
 for(let i=1;i<36;i++){
   if([9,18,27,2,23,30,33].includes(i))continue;
   const [x,y]=geo[i].c;
   if(i===15){
     c.save();c.translate(x,y);c.rotate(.19);c.fillStyle='#feeccd';c.fillRect(-52,-40,104,82);
     actionEmblem(c,false);c.restore();
     continue;
   }
   const north=i>9&&i<18,w=north?148:157;
   c.drawImage(models[i]?await im(models[i]):(north?northHouses:houses)[i%3],x-w/2,y-w*.73,w,w*16/13);
 }
 return board.toDataURL('image/webp',.9);
},{models:Object.fromEntries(spotIds.map((id,n)=>[id,url('public/img/city/'+city+'/'+Object.values(icons)[n]+'-2.webp')])),
  northLand:[1,2,3].map(i=>url('public/img/city/land-north-'+i+'.webp')),
  land:[1,2,3].map(i=>url('public/img/city/land-'+i+'.webp')),corners});
save('home',home);
await browser.close();
