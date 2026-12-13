// Run after pt-geometry.py and render-regions.py. Draw once at build time.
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
const ss=process.argv[2]==='seosan';
const sc=process.argv[2]==='suncheon';
const map=ss?seosan:sc?suncheon:pt, icons=ss?ssIcons:sc?scIcons:ptIcons;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium'});
const p=await browser.newPage();
await p.addScriptTag({content:actionEmblem.toString()});
const dest=ss?'public/img/ss/':sc?'public/img/sc/':'public/img/pt/';
for(const dir of ['tiles','t'])fs.mkdirSync(dest+dir,{recursive:true});
const url=f=>'data:image/webp;base64,'+fs.readFileSync(f).toString('base64');
const save=(path,data)=>fs.writeFileSync(dest+path+'.webp',Buffer.from(data.split(',')[1],'base64'));
await p.addScriptTag({path:'src/living/geo.js'});
await p.addScriptTag({path:'src/living/cn/art.js'});
const mini=Object.fromEntries([5,7,10,12,13,14,19,22,25,28,32,35].map((id,n)=>[id,url(dest+'r/'+Object.values(icons)[n]+'.webp')]));
// Use the same transparent, gold-edged artwork on the board, map and home.
// The files retain their 35-tile IDs. Only game positions are renumbered.
const symbols={0:0,9:9,17:18,26:27};
const corners=Object.fromEntries(Object.keys(symbols).map(id=>[id,url(dest+'t/corner-'+id+'.webp')]));
await p.evaluate(async({sc,ss,map,mini,frame,symbols,corners})=>{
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
 const paper='#fcf2d8',dark='#544733',tile='#394c52';
 const grad=(y1,y2,a,b)=>{let g=c.createLinearGradient(0,y1,0,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g};
 const at=(x,y,fn,s=1)=>{c.save();c.translate(x,y);c.scale(s,s);fn();c.restore()};
 function tree(x,y,s){
   at(x,y,()=>{
    dot(4,1,12,4,'#53412c44');
    path('M-2 0L0 -11L-3 -18',null,'#734a2c',3.4);
    const light=rand()>.83?'#ebb55d':rand()>.52?'#b3bd4f':'#87ae61';
    for(const [x,y,r] of [[-4,-11,6],[5,-12,7],[0,-18,8]]){
      dot(x,y,r,r,grad(y-r,y+r,light,'#38583e'),'#455337',1.3);
      dot(x-2,y-3,3,2,'#fff4a96b');
    }
   },s);
 }
 function house(x,y,s,tall=false){
   at(x,y,()=>{
    dot(3,0,18,6,'#53423066');
    c.transform(1,.19,0,1,0,0);
    const h=tall?33:14;
    path('M-12 0H6L13 -7V-'+(h+7)+'H-6L-12 -'+h+'Z','#b49267',dark,1.4);
    rect(-11,-h,17,h,'#ffe9be');
    for(let j=0;j<(tall?4:1);j++){
      rect(-10,-h+3+j*7,14,4,'#38566a');
      rect(-4,-h+3+j*7,2,4,paper);
      path('M8 '+(-h+1+j*7)+'l4 -4v4l-4 4Z','#4b5350');
    }
    rect(-6,-6,4,6,'#75432c');
    at(0,-h,()=>{
      path('M-15 1L-5 -9H15L6 1Z',tall?'#c5b899':rand()>.5?'#a9553b':'#40616f',dark,1.6);
      path('M-11 -1H5L11 -7',null,'#ffecbf77',1.4);
    });
   },s);
 }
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
 const bay=ss?'M412 397H1138Q1087 505 1097 628L970 804 646 856 640 1082 Q735 1120 761 1258L930 1273 1141 1419 1282 1531H385Z':sc?'M950 1540Q1040 1380 1150 1350T1240 1235L1350 1240Q1400 1370 1650 1470L1650 1600Z':'M375 966Q512 1018 648 1099Q787 1210 977 1589L350 1600Z';
 path(bay,grad(970,1500,'#9dd4d1','#67aac5'),'#dfcca6',6);
 c.save();c.clip(new Path2D(bay));
 for(let j=0;j<440;j++){
   const x=(sc?930:400)+rand()*650,y=ss?420+rand()*1100:980+rand()*580;
   path('M'+x+' '+y+'q7 3 15 -1t13 0',null,'#f4ffef75',rand()*2.2);
 }
 c.restore();
 // Overlapping ridges recede into the paper. Keep the rose clear of the tree line.
 for(let row=0;row<3;row++){
   for(let j=0;j<5;j++){
     const x=(ss?1130:774)+j*69+rand()*26-row*37, y=546+row*72+rand()*47;
     at(x,y,()=>{
       const ridge='M-93 6Q-59 -7 -40 -32L-31 -36Q-12 -67 1 -64L22 -39L29 -38Q49 -10 84 1Z';
       path(ridge,grad(-66,0,['#b7b8a66b','#96a58297','#798f69b0'][row],'#e7dcb100'));
       path('M0 -63L-6 -32L-21 -29L-15 -21L-47 0L-5 -14L6 -8L58 0L28 -37L22 -38Z',grad(-64,0,'#63797467','#b6c88c0a'));
       path('M-57 -14L-40 -31L-32 -34Q-9 -64 0 -63L22 -39',null,'#62716155',1.4);
     },rand()*.62+.74);
   }
 }
 for(let j=0;j<13;j++){
   const x=(ss?1075:610)+rand()*397,y=676+rand()*77;
   for(let n=0;n<5;n++)tree(x+rand()*44,y+rand()*27,.42+rand()*.6);
 }
 for(const [x,y] of [[858,507],[921,477],[974,490],[655,800]]){
   at(x,y,()=>path('M-13 -3Q-6 -5 0 2Q5 -5 13 -3',null,'#684c3899',2.3));
 }
 // compass rose
 at(ss?1491:sc?1460:650,570,()=>{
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
 // Grove clusters leave quiet space around settlements and text.
 for(let j=0;j<175;j++){
   const x=470+rand()*1160,y=507+rand()*940;
   if(Object.values(map.regions).some(r=>Math.abs(x-r.c[0])<68 && Math.abs(y-r.c[1])<53))continue;
   for(let n=0;n<5;n++)tree(x+rand()*38-19,y+rand()*18,.4+rand()*.45);
 }
 for(let i of land)path(map.regions[i].zone,null,'#616143af',1.7);
 c.save();c.transform(1,.2,-.2,1,200,-204.8);
 if(!sc&&!ss)c.translate(-53,0);
 for(const d of ss?['M1068 813Q1009 877 1030 947T995 1150L911 1320','M1467 1042Q1365 1010 1301 921T1203 847','M825 1227Q914 1224 941 1329']:sc?['M1296 635Q1144 782 1239 974T1252 1330','M731 617Q651 677 709 746T693 888','M987 921Q937 1100 1120 1152T1250 1180']:['M1422 583Q1310 648 1207 737T1129 946Q1142 1088 1076 1138','M1558 1150Q1422 1223 1330 1150T1080 1140Q992 1196 979 1320L916 1440']){
   path(d,null,paper,22);path(d,null,'#70b5c7',16);path(d,null,'#afdacc',4);
 }
 for(const d of ss?['M718 551Q853 636 842 716T948 979Q935 1087 851 1130L680 1234','M643 821Q754 969 972 973T1451 938','M926 937Q1163 1138 1281 1183T1239 1392','M821 1338Q1035 1283 1335 1140']:sc?['M633 708Q825 834 1048 798T1360 976L1520 1214','M648 878Q871 839 865 1179T1100 1324','M750 1264Q902 1088 1132 1032T1443 973','M1092 563Q1030 743 1140 918T1203 1299']:['M663 1194Q796 1092 922 1121T1141 1070T1445 1136L1649 1145','M822 1451Q999 1230 884 1035L1041 754','M1215 1489Q1430 1195 1328 1040T1329 827L1420 553','M628 1151Q802 871 1040 900T1480 765','M1087 669L1193 858L1147 1070L1220 1244']){
   path(d,null,'#a59469',11);path(d,null,paper,7);
 }
 const rail=ss?'M1332 1411Q1193 1201 1249 1123T1352 938L1411 761':sc?'M1110 530Q1050 650 1214 811T1323 1047Q1344 1180 1500 1260':'M1509 1224Q1258 1080 1322 932T1254 701L1386 477';
 if(ss){
   // West Coast Expressway passes through the east of Seosan.
   path(rail,null,'#a78249',14);path(rail,null,'#f9df96',10);path(rail,null,'#bb854c',2);
 }else{path(rail,null,tile,7);c.setLineDash([9,6]);path(rail,null,paper,4);c.setLineDash([]);}
 c.restore();c.restore();
 path(shore,null,'#84774b',2);
 for(const i of land){
   const [x,y]=map.regions[i].c;
   dot(x,y+1,39,10,'#e9cd94','#80694c',1.35);
   for(const j of [-1,1,0])house(x+j*20,y+(j===0?6:0),.75+rand()*.35,i>=21);
   tree(x+31,y+7,.93);tree(x-29,y+7,.76);
 }
 for(const [id,i] of Object.entries(symbols)){
   const [x,y]=map.regions[i].c;
   const [left,top,w,h]=window.PACKART.chungnam.ART.corners[id];
   const [u,v]=window.GEO.tiles[id].c;
   const sprite=await image(corners[id]);
   at(x,y-2,()=>c.drawImage(sprite,left-u,top-v,w,h),.49);
 }
 for(const [i,img] of Object.entries(mini)){
   const [x,y]=map.regions[i].c;
   dot(x,y+12,43,19,'#f3dbab','#88704a',1.3);
   const m=await image(img),w=Math.min(97,81*m.width/m.height),h=w*m.height/m.width;
   c.drawImage(m,x-w/2,y-h/2-4,w,h);
 }
 for(const [x,y] of ss?[[1072,487],[510,1234]]:sc?[[1175,1447],[1545,1480]]:[[491,1140],[506,1206],[595,1374]]){
   at(x,y,()=>{
     path('M-28 13q13 3 29 1t29 -1M-16 19q12 3 28 0',null,'#eefff7b0',2);
     path('M-19 0Q-2 5 20 0L11 10H-12Z','#8b4934',dark,1.6);
     path('M-14 -3L0 -30V-3ZM3 -26Q13 -14 14 -4L3 -3Z',paper,dark);
     path('M0 -30V3',null,dark,1.5);
     path('M0 -30L-11 -28L0 -25Z','#be4530',dark);
   },.8);
 }
 // The four corner sprites include their own plinths. Leave bare wood below.
 // Non-property actions are permanent parts of the frame.
 for(const i of [2,22,29,32]){
   const [x,y]=window.GEO.tiles[i].c;
   at(x,y,()=>{c.rotate(.2);for(const [dy,k] of [[8,'#885131'],[2,'#e8b366'],[0,paper]])rect(-57,dy-49,114,98,k,12);
     actionEmblem(c,i===29)});
 }
},{sc,ss,map,mini,frame:url('public/img/cn/base.webp'),symbols,corners});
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
     actionEmblem(c,false);c.restore();
     continue;
   }
   const w=i>9&&i<18?148:157;
   c.drawImage(models[i]?await im(models[i]):houses[i%3],x-w/2,y-w*.73,w,w*16/13);
 }
 return board.toDataURL('image/webp',.9);
},{models:Object.fromEntries(Object.keys(mini).map((id,n)=>[id,url('public/img/city/'+(ss?'seosan':sc?'suncheon':'pyeongtaek')+'/'+Object.values(icons)[n]+'-2.webp')])),
  land:[1,2,3].map(i=>url('public/img/city/land-'+i+'.webp')),corners});
save('home',home);
await browser.close();
