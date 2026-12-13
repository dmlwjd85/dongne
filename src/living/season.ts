import { tablet } from '../gfx';
/* 사계절: 5턴마다 한 계절 (1~5턴 봄 · 6~10 여름 · 11~15 가을 · 16~20 겨울, 그 뒤 다시 봄)
 * 규칙은 그대로이고 화면만 바뀐다: 판 색감(body[data-season]) + 날씨 알갱이(캔버스) + 바뀔 때 알림 카드. */

export const SEASON_TURNS = 5;

export interface Season {
  key: 'spring' | 'summer' | 'autumn' | 'winter';
  name: string;
  han: string;
  note: string;
}

export const SEASONS: Season[] = [
  { key: 'spring', name: '봄', han: '春', note: '바람을 타고 벚꽃잎이 흩날려요' },
  { key: 'summer', name: '여름', han: '夏', note: '한여름 소나기가 시원하게 쏟아져요' },
  { key: 'autumn', name: '가을', han: '秋', note: '들판은 황금빛, 산은 단풍으로 물들어요' },
  { key: 'winter', name: '겨울', han: '冬', note: '마을 지붕 위로 눈송이가 내려와요' },
];

/** 몇 번째 턴(1부터)이 어느 계절인가 */
export function seasonOf(round: number): number {
  return Math.floor((Math.max(1, round) - 1) / SEASON_TURNS) % SEASONS.length;
}

/** 그 계절이 이번 판에서 몇 턴부터 몇 턴까지인가 */
export function seasonSpan(round: number): [number, number] {
  const a = Math.floor((Math.max(1, round) - 1) / SEASON_TURNS) * SEASON_TURNS + 1;
  return [a, a + SEASON_TURNS - 1];
}

// ---------------------------------------------------------------- 날씨 알갱이
// Each variant is drawn once. Only transform and opacity animate, outside #world.
const COUNT = { spring: 26, summer: 36, autumn: 21, winter: 42 };
const TABLET_COUNT = { spring: 14, summer: 18, autumn: 12, winter: 20 };
const rnd = (a:number,b:number) => a+Math.random()*(b-a);
const isLite = () => document.documentElement.classList.contains('lite');
const sprites=new Map<string,string>();

function sprite(kind:Season['key'],variant:number):string {
  const key=kind+variant;
  if(sprites.has(key))return sprites.get(key)!;
  const el=document.createElement('canvas');
  el.width=el.height=kind==='summer'?192:96;
  const c=el.getContext('2d')!;
  c.scale(el.width/96,el.height/96);
  c.lineJoin='round';c.lineCap='round';
  function stroke(path:string,ink:string,width:number){
    c.strokeStyle=ink;c.lineWidth=width;c.stroke(new Path2D(path));
  }
  function gradient(top:string,middle:string,bottom:string){
    const g=c.createLinearGradient(28,8,61,86);
    g.addColorStop(0,top);g.addColorStop(.55,middle);g.addColorStop(1,bottom);
    return g;
  }
  if(kind==='spring'){
    // A split tip, a translucent fold and branching pink veins.
    const outline='M49 87 C39 77 6 51 17 23 Q24 5 43 9 L49 22 Q59 3 71 13 C92 33 67 76 49 87Z';
    c.fillStyle=gradient('#fffaf7',['#ffcddd','#ffddea','#f9b3c9'][variant],'#d97092');
    c.fill(new Path2D(outline));stroke(outline,'#cf628281',1.8);
    c.fillStyle='#ffffff75';c.fill(new Path2D('M49 22Q20 29 49 84Q36 38 49 22Z'));
    stroke('M50 82 Q46 57 62 32 M47 73Q43 46 29 35 M49 78Q61 68 67 50','#c551774a',1.7);
    stroke('M22 32Q22 19 34 16','#ffffffe0',4);
  }else if(kind==='autumn'){
    // Seven lobes, raised midrib, amber edge and a curved stem.
    const leaf='M49 74L19 78L23 69L5 56L17 54L4 28L21 34L22 25L36 44L32 16L40 21L49 3L57 22L66 17L60 43L76 25L76 36L93 31L80 54L91 58L73 68L76 78Z';
    stroke('M48 72Q50 85 42 92','#803518',3.6);
    c.fillStyle=gradient('#ffd881',['#d8421f','#ec7b1c','#bc2b20'][variant],'#913321');
    c.fill(new Path2D(leaf));stroke(leaf,'#95351f',1.55);
    c.fillStyle='#ffce6344';c.fill(new Path2D('M49 74L49 3L57 22L66 17L60 43Z'));
    stroke('M49 74V14 M49 69L14 37 M49 67L85 38 M48 72L16 60 M48 72L79 63 M49 58L38 32 M49 58L60 32','#ffe09bb0',2);
  }else if(kind==='winter'){
    const glow=c.createRadialGradient(48,48,0,48,48,47);
    glow.addColorStop(0,'#fff');glow.addColorStop(.43,variant===2?'#ffffffea':'#b6def784');glow.addColorStop(1,'#ecfbff00');
    c.fillStyle=glow;c.fillRect(0,0,96,96);
    if(variant!==2){
      c.translate(48,48);
      for(let j=0;j<6;j++){
        c.rotate(Math.PI/3);
        const branch='M0 0V-39 M-10 -32L0 -22L10 -32 M0 -13L11 -7L11 0';
        stroke(branch,'#68a3c86e',6.2);stroke(branch,'white',3.9);
        if(variant===1)stroke('M-6 -38L0 -33L6 -38','#f1fbff',3.3);
      }
    }
  }else{
    // Several long and short drops travel in one small texture.
    for(let j=0;j<6;j++){
      const x=6+j*16,y=5+(j*29+variant*17)%58,h=12+(j*7+variant*11)%21;
      const g=c.createLinearGradient(x,y,x,y+h);
      g.addColorStop(0,'#abdafb00');g.addColorStop(.75,'#ccecffbd');g.addColorStop(1,'#ffffffef');
      c.fillStyle=g;c.beginPath();c.roundRect(x,y,1.1+(j%2)*.55,h,1);c.fill();
      stroke(`M${x+.5} ${y+h-2}v2`,'#e5fbff',1.7);
    }
  }
  const data=el.toDataURL();sprites.set(key,data);return data;
}

export class Weather {
  private box: HTMLDivElement;
  private kind: Season['key'] | null = null;
  private w = 0;
  private h = 0;
  private held = false;
  private built = '';
  private resizeT = 0;

  constructor(host: HTMLElement) {
    this.box = document.createElement('div');
    this.box.id = 'weather';
    this.box.setAttribute('aria-hidden', 'true');
    host.appendChild(this.box);
    new ResizeObserver(() => {
      clearTimeout(this.resizeT);
      this.resizeT = window.setTimeout(() => this.build(), 250);
    }).observe(host);
    // 화면 연출을 바꾸면 바로 켜고 끈다
    new MutationObserver(() => this.build()).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
  }

  set(kind: Season['key']): void {
    if (kind === this.kind) return;
    this.kind = kind;
    this.build(true);
  }

  /** 잠시 멈춤 동안 날씨도 멈춘다 */
  hold(on: boolean): void {
    this.held = on;
    for (const a of this.box.getAnimations({ subtree: true })) {
      if (on) a.pause();
      else a.play();
    }
  }

  private clear(): void {
    this.box.replaceChildren();
    this.built = '';
  }

  private build(force = false): void {
    const off = !this.kind || isLite() || matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (off) {
      if (this.built) this.clear();
      return;
    }
    const r = this.box.parentElement!.getBoundingClientRect();
    const key = `${this.kind}`;
    // 크기가 조금 바뀐 것(주소창 접힘 등)으로는 다시 만들지 않는다
    if (!force && this.built === key && Math.abs(r.width - this.w) < 60 && Math.abs(r.height - this.h) < 60) return;
    this.w = r.width;
    this.h = r.height;
    this.clear();
    this.built = key;
    const k = this.kind!;
    const n=tablet ? TABLET_COUNT[k] : Math.round(COUNT[k]*Math.min(1.3,Math.max(.5,this.w*this.h/1105000)));
    const frag=document.createDocumentFragment();
    for(let i=0;i<n;i++)frag.appendChild(this.bit(k,i,n));
    this.box.appendChild(frag);
    if(this.held)this.hold(true);
  }

  private bit(k:Season['key'],i:number,n:number):HTMLElement {
    const fall=document.createElement('i');
    fall.className='wb '+k;
    const rain=k==='summer', snow=k==='winter';
    const depth=(i%3)*.33+rnd(.16,.32);
    const scale=Math.min(1.7,Math.max(.68,this.h/850));
    const size=scale*(rain?85+depth*46:snow?8+depth*17:k==='spring'?13+depth*16:15+depth*20);
    const variant=snow ? (i%3===2 ? i%2 : 2) : i%3;
    fall.style.cssText=`width:${size}px;height:${size}px;background:center/contain no-repeat url(${sprite(k,variant)})`;
    const distance=this.h+size*2;
    const seconds=rain?rnd(.87,1.4):distance/(scale*(snow?29+depth*42:39+depth*52));
    const wind=rain?-distance*.21:(k==='autumn'?-1:1)*rnd(.07,.19)*distance;
    const start=(i+Math.random())/n*this.w - wind*.5;
    const phase=rnd(0,Math.PI*2), twist=rnd(.44,1.03)*(i%2?-1:1);
    const steps=rain?1:Math.min(64,Math.ceil(seconds*3.5));
    const frames:Keyframe[]=[];
    for(let j=0;j<=steps;j++){
      const u=j/steps,t=seconds*u, sway=Math.sin(phase+t*1.34);
      const x=start+wind*u+(rain?0:sway*(snow?18:37)*scale);
      const y=-size+distance*u+(rain||snow?0:Math.sin(phase+t*2.68)*6);
      const angle=rain ? .207 : phase+t*twist+(snow?0:sway*.67);
      const tilt=rain||snow?1:.36+.64*Math.abs(Math.sin(phase+t*1.68));
      frames.push({transform:`translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) rotate(${angle.toFixed(3)}rad) scaleY(${tilt.toFixed(2)})`});
    }
    fall.style.opacity=String((rain ? .28 : .48)+depth*.46);
    fall.animate(frames,{duration:seconds*1000,delay:-seconds*1000*((i*.618+Math.random()*.11)%1),iterations:Infinity});
    return fall;
  }
}
