import {NATION_LIFE} from '../packs/nationLife.js';
import {SPOT_LIFE} from '../packs/spotLife.js';
import {drop} from './canvas-care.ts';

// Detail coordinates in a 117 × 144 copy of the final miniature. Keep all
// motion in the projected frame, with the same transform and depth as its owner.
export const places = {
  ...SPOT_LIFE,
  ...NATION_LIFE,
};

// 어느 고장에서나 함께 쓰는 집의 불빛 자리(117×144 좌표). 뒤쪽 줄(10~17번)은 낮은 집이다
//   door 한옥 문살, flat 아파트 두 동의 가운데, tops 신도시 옥상
const HOME={door:[63,79],flat:[[44,69],[77,65]],tops:[[63,36],[43,45],[78,53]],
  north:{door:[63,79],flat:[[48,71],[74,67]],tops:[[62,48],[44,55],[79,63]]}};
const tau = Math.PI*2;
/** 받침도 주인공도 단계마다 자라므로 자리를 단계마다 하나씩 적어 둔다 [움직임, x0,y0, x1,y1, x2,y2, x3,y3] */
function origin(key,level) {
  const spot = places[key] || ['motes',55,66], own = spot.length===9;
  const at = own ? 1+2*Math.max(0,Math.min(3,level)) : 1;
  return [spot[0],spot[at],spot[at+1]+(own?0:3-level)];
}
// 움직임마다 가운데에서 [왼쪽, 위, 오른쪽, 아래]로 닿는 데까지. 여기 없는 것은 아래 paint의 default다
const REACH = {
  door:[9,9,9,9], window:[20,14,20,14], beacon:[9,9,9,9], glint:[11,11,11,11], wheel:[27,29,27,29], windmill:[17,18,17,18],
  flood:[36,30,36,0], rainbow:[31,20,30,19], wave:[25,8,24,9], foam:[25,18,24,9], mist:[7,30,18,6], smoke:[7,30,18,6],
};
/**
 * 그 칸의 움직임이 그려지는 네모 [왼쪽, 위, 오른쪽, 아래] (117×144 좌표).
 * 종이를 칸 그림 크기로 두면 거의 다 빈 종이를 칸마다 한 장씩 겹치게 된다. 불빛이 있는 만큼만 둔다
 */
export function reach(key,level,north,home) {
  let boxes;
  if(key==='land'){
    const at=home||(north?HOME.north:HOME);
    const near=(points,r)=>points.map(([x,y])=>[x-r,y-r,x+r,y+r]);
    boxes=level===0 ? [[36,75,73,91]] : level===1 ? near([at.door],12) : level===2 ? near(at.flat,14) : near(at.tops,5);
  }else{
    const [kind,x,y]=origin(key,level),[l,t,r,b]=REACH[kind] ?? [25,24,25,24];
    boxes=[[x-l,y-t,x+r,y+b]];
  }
  const side=(n,pick,from,to)=>Math.max(from,Math.min(to,pick(...boxes.map(box=>box[n]))));
  return [Math.floor(side(0,Math.min,0,116)),Math.floor(side(1,Math.min,0,143)),Math.ceil(side(2,Math.max,1,117)),Math.ceil(side(3,Math.max,1,144))];
}
export function paint(c,key,level,north,time,home) {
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
  // 보통 집은 명소보다 작다. 불빛도 창 하나 크기로 켠다
  function pane(x,y,phase){
    const f=(1+Math.tanh(4*Math.sin(time*.89+phase)))*.47;
    glow(x,y,f*.8,'#ffc054',1.25);
    c.fillStyle='#fff0a3';c.globalAlpha=f*.9;
    c.fillRect(x-1.1,y-1.1,2.2,2.2);
  }
  if(key==='land'){
    const at=home||(north?HOME.north:HOME);
    if(level===0){
      // 산 땅의 줄 울타리 안을 거니는 측량사
      const x=54+Math.sin(time*.75)*15,y=84+(x-54)*.21;
      dot(x,y,1.8,'#183a4b');dot(x,y-2.6,1.5,'#ffd85e');
    }else if(level===1){
      c.translate(...at.door);c.rotate(.21);
      for(let j=-1;j<2;j++)pane(j*7.4,0,j*2);
    }else if(level===2){
      at.flat.forEach(([x,y],n)=>{
        c.save();c.translate(x,y);c.rotate(.21);
        for(let j=0;j<4;j++)pane(((j*3)%5-2)*3.7,((j*5+n)%5-2)*3.1,j*2.4+n*1.3);
        c.restore();
      });
    }else at.tops.forEach(([x,y],i)=>glow(x,y,pulse(i*1.7),['#ff8b69','#8aeaff','#fff4a2'][i%3],1.5));
    c.restore();return;
  }

  const [kind,x0,y0] = origin(key,level);
  c.translate(x0,y0);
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
// 모든 칸을 한 번에 다시 그린다. 나눠 그리면 같은 움직임에 화면을 세 배 자주 새로 겹쳐야 한다.
const GAP=108;
export function tileLife(city,mode) {
  const entries=new Map();
  let timer=0, elapsed=0, last=0;
  function tick(){
    timer=0;
    const {off,hold}=mode();
    if(off){
      for(const {c} of entries.values())drop(c.canvas);
      entries.clear();
      last=0;return;
    }
    if(!hold){
      const now=performance.now();
      elapsed+=last?Math.min(180,now-last)/1000:0;
      last=now;
      for(const [i,{key,level,c,home,box:[l,t]}] of entries){
        if(!c.canvas.isConnected){entries.delete(i);continue}
        c.setTransform(1,0,0,1,-l,-t);
        c.clearRect(0,0,117,144);
        paint(c,key,level,i>=10&&i<=17,elapsed+i*3.43,home);
      }
    }else last=0;
    if(entries.size)timer=setTimeout(tick,hold?200:GAP);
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
        drop(entry?.c.canvas);
        entries.delete(i);
        return;
      }
      if(entry?.img===img && entry.level===level && entry.c.canvas.isConnected)return;
      drop(entry?.c.canvas);
      const box=reach(slot.key,level,i>=10&&i<=17,slot.lights),[l,t,r,b]=box;
      const surface=document.createElement('canvas');
      surface.width=r-l;surface.height=b-t;surface.className='tile-life';
      surface.dataset.tile=i;
      surface.setAttribute('aria-hidden','true');
      surface.style.cssText=img.style.cssText;
      surface.style.visibility='';
      surface.style.pointerEvents='none';
      // 칸 그림(364×448)과 같은 기울기로, 그 안의 제자리에 놓는다
      const k=364/117;
      surface.style.width=(r-l)*k+'px';surface.style.height=(b-t)*448/144+'px';
      surface.style.transform+=' translate('+l*k+'px, '+t*448/144+'px)';
      const c=surface.getContext('2d');
      if(!c)return;
      piece.append(surface);
      entries.set(i,{c,img,key:slot.key,level,home:slot.lights,box});
    });
    if(!timer)tick();
  }
  return sync;
}
