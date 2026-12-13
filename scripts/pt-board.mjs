// Run after pt-geometry.py and render-regions.py. Draw once at build time.
// Only the shared dancheong frame is taken from the original Chungnam board.
import fs from 'node:fs';
import {chromium} from 'playwright';
import map from '../src/living/pt/map.json' with {type:'json'};
import icons from '../src/packs/pyeongtaek/models.json' with {type:'json'};
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium'});
const p=await browser.newPage();
const dest='public/img/pt/';
for(const dir of ['tiles','t'])fs.mkdirSync(dest+dir,{recursive:true});
const url=f=>'data:image/webp;base64,'+fs.readFileSync(f).toString('base64');
const save=(path,data)=>fs.writeFileSync(dest+path+'.webp',Buffer.from(data.split(',')[1],'base64'));
await p.addScriptTag({path:'src/living/geo.js'});
await p.addScriptTag({path:'src/living/cn/art.js'});
const mini=Object.fromEntries([5,7,10,12,13,14,19,22,25,28,32,35].map((id,n)=>[id,url(dest+'r/'+Object.values(icons)[n]+'.webp')]));
const corners=await p.evaluate(async({map,mini,frame})=>{
 const image=async src=>{const a=new Image();a.src=src;await a.decode();return a};
 const canvas=window.board=document.createElement('canvas');
 canvas.width=canvas.height=2048;
 const c=canvas.getContext('2d');
 c.drawImage(await image(frame),0,0);
 c.lineJoin='round';c.lineCap='round';
 let seed=3024;
 const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 const path=(d,k,b,w=1)=>{const p=new Path2D(d);if(k){c.fillStyle=k;c.fill(p,'evenodd')}if(b){c.strokeStyle=b;c.lineWidth=w;c.stroke(p)}};
 const dot=(x,y,w,h,k,b,l=1)=>{c.beginPath();c.ellipse(x,y,w,h,0,0,7);c.fillStyle=k;c.fill();if(b){c.strokeStyle=b;c.lineWidth=l;c.stroke()}};
 const rect=(x,y,w,h,k,r=0)=>{c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=k;c.fill()};
 const paper='#fcf2d8',lake='#75b7c9',dark='#544733',tile='#394c52';
 const grad=(y1,y2,a,b)=>{let g=c.createLinearGradient(0,y1,0,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g};
 const point=(x,y)=>[x-.2*(y-1000),y+.2*(x-1024)];
 const at=(x,y,fn,s=1)=>{c.save();c.translate(x,y);c.scale(s,s);fn();c.restore()};
 function tree(x,y,s){
   at(x,y,()=>{
    dot(3,0,10,3,'#565c4344');rect(-1.5,-13,3,14,'#825934');
    const k=rand()>.85?'#cb8947':rand()>.5?'#678947':'#477753';
    dot(0,-14,8,11,k,'#47573e',1.35);dot(-2,-17,5,6,'#dce78880');
    path('M0 -3L0 -15M0 -8L-4 -13M0 -10L4 -15',null,'#424f3699',1.1);
   },s);
 }
 function house(x,y,s,tall=false){
   at(x,y,()=>{
    dot(2,0,18,6,'#574a3666');
    const h=tall?35:16;
    rect(-12,-h,23,h,'#fff1cb');rect(5,-h,7,h,'#ba9269');
    path('M-16 '+(-h)+'l9 -9h16l7 9z',tall?tile:rand()>.5?'#a85b40':'#41606b',dark,1.4);
    for(let j=0;j<(tall?4:1);j++)for(let t=0;t<3;t++)rect(-10+t*5,-h+3+j*8,3,5,'#507584');
    rect(-4,-7,5,7,dark);
   },s);
 }
 function station(){
   rect(-46,-28,93,49,'#e7dcc3',5);rect(-40,-23,82,39,lake,4);
   for(let j=-3;j<=3;j++)rect(j*11,-24,3,37,paper);
   for(let j=0;j<3;j++)rect(-49,-28+j*14,99,4,tile);
   path('M-55 -29Q-22 -62 54 -32L45 -25H-49Z','#405a64',dark,2);
   rect(-16,3,32,19,'#405961');rect(-21,-2,42,6,paper);
   dot(0,-20,9,9,paper,tile,2);path('M0 -26V-20L4 -17',null,tile,2);
   for(const x of [-47,45])tree(x,25,1.35);
 }
 function drum(){
   for(let j of [-1,1])at(j*23,-24,()=>{c.rotate(.75*j);rect(-3,-22,6,67,'#773c28');dot(0,-23,7,10,'#c79240',dark,2)});
   rect(-35,-5,70,35,'#ae492f',10);
   dot(0,19,35,18,'#96392b',dark,2);rect(-35,-3,70,24,'#b85038');
   dot(0,-6,36,24,'#ffe5aa',dark,3);
   for(let j=-3;j<=3;j++)dot(j*10,26-j*j,2.4,2.4,'#ffcd68');
   dot(0,-6,15,12,'#b84137');path('M-15 -6Q-10 -15 0 -6T15 -6Q13 6 0 6T-15 -6','#2a546c');
 }
 function island(){
   dot(0,10,51,31,lake);dot(0,10,39,24,paper);
   dot(-4,7,29,17,'#a7b671');tree(-13,1,1.54);tree(0,-5,1.84);
   path('M5 4L10 -30H24L30 4Z',paper,dark,2);rect(7,-22,19,9,'#a54531');rect(7,-40,20,12,'#ffcd67');
   path('M1 -40L17 -53L33 -40Z','#b54a35',dark,2);
 }
 function train(){
   for(let i=-3;i<=3;i++)rect(i*14-5,9,9,25,'#8a5738');
   for(let i of [12,24])rect(-51,i,102,5,tile);
   path('M-48 -23H13Q29 -23 50 6Q48 18 36 18H-48Z','#fffbe8',dark,2);
   rect(-47,3,84,7,'#326791');rect(-47,10,77,3,'#b54631');
   for(let i=-4;i<=0;i++)rect(10*i-4,-15,8,11,tile,1);
   path('M10 -17H22L37 0H23Z',tile);
   for(let x of [-34,-20,21,33])dot(x,19,5,5,tile);
 }
 const symbols={0:station,9:island,17:drum,26:train};
 c.save();c.transform(1,.2,-.2,1,200,-204.8);
 // Extend just beneath all four rows, including the original painted sockets.
 // Remove every pre-illustrated Chungnam socket up to the trim.
 path('M412 319L1730 307L1760 1662L304 1643Z','#efd4a6');
 const inner='M521 420L1607 411L1625 1522L447 1503Z';
 c.clip(new Path2D(inner));
 path(inner,grad(391,1550,'#fffaeb','#f6e8c4'));
 for(let j=0;j<140;j++){
   const x=400+rand()*1300,y=435+rand()*1100;
   dot(x,y,14+rand()*75,10+rand()*24,'#bd95590b');
 }
 const bay='M375 966Q565 1018 701 1099Q840 1210 1030 1589L350 1600Z';
 path(bay,grad(970,1500,'#9dd4d1','#67aac5'),'#dfcca6',6);
 c.save();c.clip(new Path2D(bay));
 for(let j=0;j<440;j++){
   const x=400+rand()*650,y=980+rand()*580;
   path('M'+x+' '+y+'q7 3 15 -1t13 0',null,'#f4ffef75',rand()*2.2);
 }
 c.restore();
 for(let j=0;j<25;j++){
   let x=575+rand()*435,y=510+rand()*237;
   at(x,y,()=>path('M-73 0Q-45 -12 -20 -39Q-8 -50 9 -33Q24 -24 46 -13L71 0Z',grad(-39,0,'#b6b78688','#c4c28e00')),rand()+.53);
 }
 for(let j=0;j<30;j++)tree(663+rand()*290,705+rand()*60,.54+rand()*.56);
 // compass rose
 at(650,570,()=>{
   for(let r of [43,48])dot(0,0,r,r,'#fff6df38','#937447',1.6);
   for(let i=0;i<8;i++){c.rotate(Math.PI/4);const y=i%2?-61:-36;
     path('M-8 0L0 '+y+'L8 0Z',i===7?'#b74c31':'#385f68',dark);
     path('M0 0V'+y+'L8 0Z','#efd49c',dark)}
   dot(0,0,6,6,'#e5b661',dark);c.font='bold 22px serif';c.fillStyle=dark;c.fillText('N',-9,-66);
 });
 c.restore();
 const shore=map.outline;
 c.save();c.translate(0,6);path(shore,'#ae8851','#785d3e',5);c.restore();
 path(shore,'#c2ce84','#fff1cb',10);
 c.save();c.clip(new Path2D(shore),'evenodd');
 const colors=['#c1d794','#d7ce85','#accc96','#bcc88c','#cbda9d'];
 const land=[1,3,4,6,8,11,16,17,20,21,24,26,29,31,34];
 for(let i of land)path(map.regions[i].zone,colors[i%5],'#7b8759',2);
 for(let j=0;j<280;j++){
   const x=435+rand()*1200,y=504+rand()*940;
   at(x,y,()=>{
     c.rotate(rand()*.75-.31);rect(0,0,55,31,rand()>.43?'#e0ce7f77':'#7fa66070',5);
     for(let r=0;r<4;r++)rect(2,4+r*7,48,2,'#fffaac66');
   });
 }
 for(let j=0;j<490;j++) tree(470+rand()*1160,507+rand()*940,.46+rand()*.64);
 for(let i of land)path(map.regions[i].zone,null,'#616143af',1.7);
 c.save();c.transform(1,.2,-.2,1,200,-204.8);
 for(const d of ['M1422 583Q1310 648 1207 737T1129 946Q1142 1088 1076 1138','M1558 1150Q1422 1223 1330 1150T1080 1140Q992 1196 979 1320L916 1440']){
   path(d,null,paper,22);path(d,null,'#70b5c7',16);path(d,null,'#afdacc',4);
 }
 for(const d of ['M663 1194Q796 1092 922 1121T1141 1070T1445 1136L1649 1145','M822 1451Q999 1230 884 1035L1041 754','M1215 1489Q1430 1195 1328 1040T1329 827L1420 553','M628 1151Q802 871 1040 900T1480 765','M1087 669L1193 858L1147 1070L1220 1244']){
   path(d,null,'#a59469',11);path(d,null,paper,7);
 }
 const rail='M1509 1224Q1258 1080 1322 932T1254 701L1386 477';
 path(rail,null,tile,7);c.setLineDash([9,6]);path(rail,null,paper,4);c.setLineDash([]);
 c.restore();c.restore();
 path(shore,null,'#84774b',2);
 for(const i of land){
   const [x,y]=map.regions[i].c;
   for(let j=-1;j<=1;j++)house(x+j*19,y+Math.abs(j)*6,.8+rand()*.35,i>=21);
   tree(x+31,y+7,.93);tree(x-29,y+7,.76);
 }
 for(const [i,draw] of Object.entries({0:station,9:island,18:drum,27:train})){
   const [x,y]=map.regions[i].c;at(x,y,draw,.65);
 }
 for(const [i,img] of Object.entries(mini)){
   const [x,y]=map.regions[i].c;
   dot(x,y+12,43,19,'#f3dbab','#88704a',1.3);
   const m=await image(img),w=Math.min(97,81*m.width/m.height),h=w*m.height/m.width;
   c.drawImage(m,x-w/2,y-h/2-4,w,h);
 }
 for(const [x,y] of [[499,1118],[544,1327],[620,1367]]){
   at(x,y,()=>{path('M-18 0L20 0L13 10H-12Z','#8b4934',dark);path('M-10 -4L0 -30L13 -4Z',paper,dark)});
 }
 const corners={};
 for(const [id,draw] of Object.entries(symbols)){
   const [x,y,w,h]=window.PACKART.chungnam.ART.corners[id];
   const [a,b]=window.GEO.tiles[id].c;
   const sprite=document.createElement('canvas');sprite.width=w;sprite.height=h;
   const ctx=sprite.getContext('2d');
   c.save();c.translate(a,b);c.rotate(.19);
   for(const [dy,k] of [[12,'#693c26'],[6,'#a55f34'],[0,'#e3ad65'],[-3,paper]])rect(-71,dy-61,142,122,k,15);
   c.restore();
   const back=c.getImageData(x,y,w,h);
   c.clearRect(x,y,w,h);at(a,b,draw,1.16);ctx.drawImage(canvas,x,y,w,h,0,0,w,h);
   c.putImageData(back,x,y);corners[id]=sprite.toDataURL('image/webp',.95);
 }
 // Non-property actions are permanent parts of the frame.
 for(const i of [2,22,29,32]){
   const [x,y]=window.GEO.tiles[i].c;
   at(x,y,()=>{c.rotate(.2);for(const [dy,k] of [[8,'#885131'],[2,'#e8b366'],[0,paper]])rect(-57,dy-49,114,98,k,12);
     c.textAlign='center';c.fillStyle='#9b512a';c.font='bold 64px serif';c.fillText(i===29?'₩':'?',0,21)});
 }
 return corners;
},{map,mini,frame:url('public/img/cn/base.webp')});
for(const [id,data] of Object.entries(corners))save('t/corner-'+id,data);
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
const home=await p.evaluate(async ({models,land,corners})=>{
 const c=board.getContext('2d');
 const im=async src=>{const i=new Image();i.src=src;await i.decode();return i};
 const houses=await Promise.all(land.map(im));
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
     c.font='bold 58px serif';c.fillStyle='#864321';c.fillText('?',-14,19);c.restore();
     continue;
   }
   const w=i>9&&i<18?148:157;
   c.drawImage(models[i]?await im(models[i]):houses[i%3],x-w/2,y-w*.73,w,w*16/13);
 }
 return board.toDataURL('image/webp',.9);
},{models:Object.fromEntries(Object.keys(mini).map((id,n)=>[id,url('public/img/city/pyeongtaek/'+Object.values(icons)[n]+'-2.webp')])),
  land:[1,2,3].map(i=>url('public/img/city/land-'+i+'.webp')),corners});
save('home',home);
await browser.close();
