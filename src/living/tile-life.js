import {NATION} from '../packs/nationList.ts';

// Detail coordinates in a 117 × 144 copy of the final miniature. Keep all
// motion in the projected frame, with the same transform and depth as its owner.
export const places = {
  // dangjin
  'spot-1':['motes',61,43],'spot-2':['door',51,78],'spot-3':['window',59,76],'spot-4':['door',58,72],
  'spot-5':['beacon',91,62],'spot-6':['wave',60,88],'spot-7':['window',62,71],'spot-8':['motes',54,68],
  'spot-9':['wheel',55,41],'spot-10':['wave',66,74],'spot-11':['window',49,73],'spot-12':['leaf',52,59],
  steel:['smoke',77,24],
  // chungnam
  gwanchok:['motes',60,42],ecorium:['glint',51,60],jeongnim:['motes',59,52],muryeong:['door',57,79],
  gongsan:['door',54,74],sudeok:['window',58,68],kkotji:['wave',63,72],daecheon:['wave',43,89],
  triad:['motes',58,54],hyeonchung:['window',59,64],independence:['window',58,66],seohae:['wave',60,86],
  // pyeongtaek
  port:['wave',50,94],marina:['wave',66,88],soriteo:['window',54,66],gallery:['glint',62,50],
  farm:['windmill',76,58],picnic:['leaf',36,46],utdari:['window',68,62],jinwi:['leaf',54,42],
  school:['window',62,74],sinjang:['window',57,74],market:['window',58,59],baedari:['wave',50,86],
  // seosan
  birdland:['glint',52,38],bowon:['motes',51,50],daffodil:['window',58,80],dongbu:['window',60,62],
  elephant:['wave',57,96],gaesim:['leaf',36,42],ganwol:['wave',54,95],haemi:['door',58,70],
  palbong:['leaf',59,62],pasture:['motes',58,72],samgilpo:['beacon',55,31],smile:['motes',58,54],
  // suncheon
  songgwang:['leaf',43,36],juam:['wave',60,88],nagan:['smoke',60,46],dolmen:['motes',54,58],
  seonam:['leaf',36,33],wetland:['leaf',28,56],hyanggyo:['window',66,56],drama:['window',37,77],
  jukdo:['leaf',58,50],waon:['wave',50,68],fort:['leaf',57,28],garden:['motes',62,62],
  // gyeongju
  yangnam:['wave',60,98],munmu:['wave',59,96],gampo:['beacon',80,39],yangdong:['leaf',49,28],
  gjexpo:['glint',62,37],grotto:['motes',59,58],cheom:['motes',58,45],bellgj:['glint',58,66],
  wolji:['wave',57,90],hwangri:['window',70,69],daereung:['leaf',62,60],bulguk:['motes',55,56],
  // busan
  eulsuk:['wave',55,84],gamcheon:['window',46,62],taejong:['beacon',85,31],jagalchi:['wave',50,97],
  yongdu:['beacon',50,12],imsi:['smoke',77,27],harbor:['beacon',83,34],beomeo:['leaf',56,80],
  dongnae:['leaf',36,72],yonggung:['wave',50,94],gwangan:['beacon',43,24],haeundae:['wave',50,94],
  // asan
  yeongin:['motes',45,60],gongseri:['leaf',20,48],bonggok:['leaf',28,50],hyeonchungsa:['leaf',87,57],
  gokgyo:['leaf',50,40],flowerhouse:['motes',50,62],onyangjang:['smoke',60,74],folkmuseum:['leaf',28,32],
  onyangspa:['smoke',38,84],maengssi:['leaf',24,46],jijunghae:['motes',50,62],oeam:['wave',36,104],
  // gyeryong
  ipam:['smoke',54,80],hyangjeok:['leaf',40,46],musangsa:['leaf',101,58],amyong:['wave',60,92],
  juchoseok:['motes',50,62],cheonhwang:['motes',40,56],goemok:['leaf',34,46],byeongyeong:['motes',50,70],
  dugye:['wave',62,72],cheonma:['leaf',24,40],haneulsori:['motes',40,60],sagye:['leaf',24,38],
  // gongju
  gapsa:['leaf',28,32],gyeryongsan:['motes',60,40],jeongan:['wave',45,88],suguk:['motes',45,72],
  magoksa:['leaf',27,48],goma:['wave',45,96],gongsan2:['leaf',30,72],gjmuseum:['glint',60,66],
  sanseong:['window',31,64],ugeumchi:['motes',58,60],seokjang:['smoke',55,78],muryeong2:['motes',60,66],
  // nonsan
  myeongjae:['leaf',20,50],ssanggye:['leaf',92,56],daedun:['wave',64,90],gaetae:['smoke',80,84],
  donam:['leaf',24,48],oknyeo:['wave',45,105],gangjeot:['window',50,58],geundae:['lantern',60,58],
  gunsa:['motes',50,70],sunshine:['lantern',40,56],hwaji:['smoke',92,66],eunjin:['motes',60,68],
  // boryeong
  muchangpo:['wave',70,78],sanghwa:['wave',44,105],coal:['glint',28,72],seongju:['leaf',96,60],
  boryeongho:['wave',36,95],oseosan:['motes',55,62],suyeong:['lantern',60,56],gulgol:['smoke',38,66],
  daechonhang:['wave',84,78],tunnel:['wave',50,88],hannae:['wave',30,70],daecheonbeach:['wave',60,55],
  // samcheok
  hwanseon:['mist',62,72],miin:['foam',62,66],gongyang:['leaf',29,28],cablesk:['wave',58,92],
  jangho:['wave',40,104],suro:['leaf',25,42],marketsk:['window',31,64],donghaebi:['wave',58,102],
  skywalk:['wave',58,84],isabu:['wave',40,99],hyanggyosk:['leaf',26,66],jukseoru:['wave',70,92],
  // cheonan
  gwangdeok:['leaf',68,42],taehak:['window',46,64],kyore:['glint',39,20],sundae:['mist',59,74],
  yugwan:['motes',57,66],hongdae:['glint',67,46],gakwon:['motes',60,50],seongseong:['wave',55,88],
  casport:['flood',59,60],oven:['smoke',70,32],samgeori:['leaf',36,38],walnut:['window',58,62],
  // seoul
  lotte:['glint',62,24],forest:['leaf',62,62],ddp:['glint',62,50],bukchon:['window',46,82],
  palace:['window',58,71],bukhansan:['leaf',58,68],sangam:['flood',61,53],botanic:['glint',60,48],
  assembly:['window',62,73],banpo:['rainbow',55,74],museum:['window',62,62],namsan:['beacon',62,5],
  // daejeon
  dam:['foam',57,78],trail:['leaf',48,40],dongchun:['window',68,72],stadium:['flood',61,58],
  bridge:['wave',62,94],spa:['mist',62,80],science:['beacon',37,36],hanbit:['beacon',62,24],
  arboretum:['glint',62,40],safari:['motes',59,70],office:['window',60,60],bakery:['window',61,60],
};

const tau = Math.PI*2;
function paint(c,key,level,north,time,home) {
  c.clearRect(0,0,117,144);
  c.save();
  const dot = (x,y,r,fill,alpha=1)=>{
    c.fillStyle = fill;
    c.globalAlpha = Math.min(1,Math.max(0,alpha));
    c.beginPath();c.arc(x,y,r,0,tau);c.fill();
  };
  const glow = (x,y,f,color='#ffc054',r=3)=>{
    dot(x,y,r*2.7,color,f*.13);
    dot(x,y,r*1.65,color,f*.32);
    dot(x,y,r,color,f*.8);
    dot(x,y,r*.56,'#fff8c5',f);
  };
  const pulse = (dt=0)=>Math.max(0,Math.sin(time*1.55+dt))**2;
  function pane(x,y,phase){
    const f=(1+Math.tanh(4*Math.sin(time*.89+phase)))*.47;
    glow(x,y,f);
    c.fillStyle='#fff0a3';c.globalAlpha=f*.88;
    c.fillRect(x-2.3,y-2,4.6,4);
  }
  if(key==='land' && home){
    // 고장만의 동네 그림: 창문과 옥상 불빛의 자리를 city-skin.js의 lights에 적는다
    if(level===0){
      const x=54+Math.sin(time*.75)*15,y=79+(x-54)*.21;
      dot(x,y,2.2,'#183a4b');dot(x,y-3,1.9,'#ffd85e');
    }else if(level===3){
      home.tops.forEach(([x,y],i)=>glow(x,y,pulse(i*1.7),i%2?'#8aeaff':'#ff8b69',2.6));
    }else{
      c.translate(...(level===1 ? home.door : home.flat));c.rotate(.21);
      for(let j=0;j<(level===1?3:6);j++)
        level===1?pane((j-1)*12,0,j*2):pane(((j*3)%7-3)*5.4,((j*5)%7-3)*5,j*2.4);
    }
    c.restore();return;
  }
  if(key==='land'){
    if(level===1){
      c.translate(50,76);c.rotate(.21);
      for(let j=-1;j<2;j++)pane(j*13,0,j*2);
    }else if(level===2){
      c.translate(north?62:56,north?65:61);c.rotate(.21);
      for(let j=0;j<7;j++)pane(((j*3)%7-3)*(north?5:6.8),((j*5)%7-3)*(north?4:6),j*2.4);
    }else if(level===3){
      glow(north?76:79,north?39:23,pulse(1),'#8aeaff');
      glow(north?60:61,north?42:24,pulse(),'#ff8b69',2.2);
      glow(north?40:37,north?56:44,pulse(-1),'#fff4a2');
    }else{
      // Surveyor walking between the two front posts of an empty purchased lot.
      const x=54+Math.sin(time*.75)*17,y=101+(x-54)*.21;
      dot(x,y,2.2,'#183a4b');dot(x,y-3,1.9,'#ffd85e');
    }
    c.restore();return;
  }

  const [kind,x,y] = places[key] || NATION[key.replace(/\d+$/,'')]?.city.life[key] || ['motes',55,66];
  c.translate(x,y+(3-level)); // 대표 건물의 크기는 단계마다 같고 받침만 한 칸씩 높아진다
  switch(kind){
    case 'door': {
      const w=3.4*(1+Math.sin(time*.9));
      c.globalAlpha=.62;c.fillStyle='#ffd587';
      c.fillRect(-w/2,-6,w,12);glow(0,0,w/9);break;
    }
    case 'window':
      c.rotate(.2);
      for(let n=-1;n<2;n++)glow(10*n,0,pulse(n*1.3),'#ffbe55',3.6);
      break;
    case 'beacon': glow(0,0,pulse(),'#ff5e40',3.1);break;
    case 'glint': {
      const f=pulse();
      glow(0,0,f,'#d7f8ff');
      c.globalAlpha=f*.83;c.fillStyle='#fff';
      c.fillRect(-.75,-10*f,1.5,20*f);c.fillRect(-7*f,-.75,14*f,1.5);
      break;
    }
    case 'wheel': case 'windmill':
      // Chase the lamps around the fixed rim, leaving the steel supports still.
      for(let i=0;i<12;i++){
        const a=tau*i/12, r=kind==='wheel'?23:12;
        glow(Math.cos(a)*r*.90,Math.sin(a)*r,Math.max(0,Math.cos(2*a-time*2.4))**3,'#ffad43',2);
      }
      break;
    case 'flood':
      for(let i=-2;i<=2;i++)glow(i*13,-16+i*2.1,.12+pulse(i*.8)*.84,'#d6f7ff',3);
      break;
    case 'rainbow':
      c.rotate(.23);
      for(let i=0;i<6;i++)glow(i*7-18,2*Math.sin(time*1.6+i),pulse(-i*.9),['#ef83be','#b0a3ff','#62caff','#8beeba','#ffd26a','#ff8953'][i],4.2);
      break;
    case 'wave': case 'foam':
      for(let i=0;i<6;i++){
        const u=(time*.47+i*.41)%1;
        const v=(i%3-1)*13+u*9-5;
        c.globalAlpha=Math.sin(u*Math.PI)*.92;c.fillStyle='#f6ffff';
        c.fillRect(v-5,Math.sin(i*4)*6,3+7*u,1.6);
        if(kind==='foam')dot(v,-15+16*u,2,'#cafbff',Math.sin(u*Math.PI));
      }
      break;
    case 'mist': case 'smoke':
      for(let i=0;i<5;i++){
        const u=(time*.32+i*.2)%1;
        dot(9*u*u+Math.sin(i+time)*1.8,-u*22,2+u*5,'#fff6e1',.54*Math.sin(Math.PI*u));
      }
      break;
    default:
      for(let i=0;i<4;i++){
        const u=(time*.23+i*.27)%1;
        const x=19*Math.sin(5*i+time*.9),y=(u-.5)*35;
        if(kind==='leaf')dot(x,y,1.9,i%2?'#ffba5a':'#ffdfac',Math.sin(Math.PI*u));
        else glow(x,y,pulse(i*2),'#fff18b',1.9);
      }
  }
  c.restore();
}

// One clock. Small transparent surfaces share the sprite's transform, so no
// map texture, picking geometry or animation state needs to be rebuilt.
export function tileLife(city,mode) {
  const entries=new Map();
  let timer=0, elapsed=0, last=0, batch=0;
  function tick(){
    timer=0;
    const {off,hold,slow}=mode();
    if(off){
      for(const {c} of entries.values())c.canvas.remove();
      entries.clear();
      last=0;return;
    }
    if(!hold){
      const now=performance.now();
      elapsed+=last?Math.min(180,now-last)/1000:0;
      last=now;
      let index=0;
      for(const [i,{key,level,c,home}] of entries){
        if(!c.canvas.isConnected){entries.delete(i);continue}
        if(index++%3!==batch)continue;
        paint(c,key,level,i>=10&&i<=17,elapsed+i*3.43,home);
      }
      batch=(batch+1)%3;
    }else last=0;
    if(entries.size)timer=setTimeout(tick,hold?200:slow?76:36);
  }
  function sync(s,pieces){
    const {off}=mode();
    if(off){
      clearTimeout(timer);
      tick();
      return;
    }
    city.slots.forEach((slot,i)=>{
      if(!slot || slot.missing)return;
      const piece=pieces.get(i)?.el;
      const img=piece?.querySelector('.city-model');
      const level=s.owners[i]?.level;
      const entry=entries.get(i);
      if(!img || level==null || level<0){
        entry?.c.canvas.remove();
        entries.delete(i);
        return;
      }
      if(entry?.img===img && entry.level===level && entry.c.canvas.isConnected)return;
      entry?.c.canvas.remove();
      const surface=document.createElement('canvas');
      surface.width=117;surface.height=144;surface.className='tile-life';
      surface.dataset.tile=i;
      surface.setAttribute('aria-hidden','true');
      surface.style.cssText=img.style.cssText;
      surface.style.visibility='';
      surface.style.pointerEvents='none';
      const c=surface.getContext('2d');
      if(!c)return;
      piece.append(surface);
      entries.set(i,{c,img,key:slot.key,level,home:slot.lights});
    });
    if(!timer)tick();
  }
  return sync;
}
