// 판 위에 겹쳐 놓인 글자와 표식(귀퉁이 그림, 지도 구역선, 지명, 칸 이름표, 소유 표식)을 굳힌 판 그림(tablet.js)에 함께 굽는다.
//
// 이것들은 DOM이라 판 전체만 한 투명한 층이 되고, 확대가 시작되면 브라우저가 다가간 크기(화면의 대여섯 배 넓이)로 다시 그린다.
// 약한 태블릿은 그 순간 멈칫한다. 그래서 판 전체를 볼 때와 화면이 움직이는 동안에는 구워 둔 한 장만 보이고,
// 다가가서 멈추면 화면에 보이는 원래 글자가 나온다.
// 글꼴, 색, 테두리는 원래 요소의 계산된 스타일을 그대로 읽는다. 모양을 바꾸려면 app.css만 고치면 된다.
import {overlaps} from './box-map.js';
const px=v=>parseFloat(v) || 0;
/** 쉼표로 나눈 CSS 목록. 괄호 안의 쉼표는 나누지 않는다 */
const list=text=>!text || text==='none' ? [] : text.split(/,\s*(?![^()]*\))/);
const INK=/^(?:rgba?|color|hsla?|oklch|oklab)\([^)]*\)|^#[0-9a-f]+/i;

/** 계산된 그림자 하나: 색 x y 번짐 [퍼짐] [inset] */
function shade(text) {
  const [ink]=text.match(INK) ?? ['#000'];
  const [x=0,y=0,blur=0,spread=0]=(text.slice(ink.length).match(/-?[\d.]+px/g) ?? []).map(px);
  return {ink,x,y,blur,spread,inset:text.includes('inset')};
}
/** 계산된 linear-gradient(...)를 w×h 상자(가운데가 0,0)에 맞춘다 */
function gradient(c,text,w,h) {
  const parts=list(text.slice(text.indexOf('(')+1,-1).replace(/\((?:[^()]*)\)/g,s=>s.replace(/,/g,'\u0001'))).map(s=>s.replace(/\u0001/g,','));
  const turn=/^-?[\d.]+deg$/.test(parts[0]) ? px(parts.shift())*Math.PI/180 : Math.PI;
  const reach=(Math.abs(w*Math.sin(turn))+Math.abs(h*Math.cos(turn)))/2,x=Math.sin(turn)*reach,y=-Math.cos(turn)*reach;
  const g=c.createLinearGradient(-x,-y,x,y);
  parts.forEach((part,i)=>{
    const [ink]=part.match(INK) ?? ['#000'],at=part.slice(ink.length).match(/([\d.]+)%/);
    g.addColorStop(at ? px(at[1])/100 : i/(parts.length-1),ink);
  });
  return g;
}

/** 가운데가 0,0인 w×h 상자를 그 요소의 바탕·테두리·그림자 모양대로 그린다. cast는 그림자의 방향과 번짐을 종이의 화소로 바꾼다 */
function paintBox(c,cs,w,h,cast) {
  const corner=(v,size)=>v.endsWith('%') ? px(v)*size/100 : px(v);
  const [rx,ry=rx]=cs.borderTopLeftRadius.split(' ');
  const r={x:Math.min(w/2,corner(rx,w)),y:Math.min(h/2,corner(ry,h))};
  const shape=(c,grow=0,cut=[0,0,0,0])=>{
    const [t,right,b,l]=cut;
    c.roundRect(-w/2-grow+l,-h/2-grow+t,w+2*grow-l-right,h+2*grow-t-b,{x:Math.max(0,r.x+grow-l),y:Math.max(0,r.y+grow-t)});
  };
  // 비치는 바탕 아래로는 바깥 그림자가 보이지 않는다 (CSS와 같다)
  const clear=/rgba\(|transparent|\/\s*0?\.\d/.test(cs.backgroundImage==='none' ? cs.backgroundColor : cs.backgroundImage);
  for(const s of list(cs.boxShadow).map(shade).reverse()){
    if(s.inset)continue;
    c.save();
    if(clear){c.beginPath();c.rect(-w-400,-h-400,2*w+800,2*h+800);shape(c);c.clip('evenodd')}
    c.fillStyle=s.ink;
    if(s.blur){
      // 상자는 화면 밖에 그리고 그림자만 제자리에 떨어뜨린다
      const away=4096,[x,y,blur]=cast(s),m=c.getTransform();
      c.shadowColor=s.ink;c.shadowBlur=blur;c.shadowOffsetX=x+away;c.shadowOffsetY=y;
      c.setTransform(m.a,m.b,m.c,m.d,m.e-away,m.f);
      c.fillStyle='#000';
    }else c.translate(s.x,s.y);
    c.beginPath();shape(c,s.spread);c.fill();
    c.restore();
  }
  if(cs.outlineStyle==='solid'){
    c.beginPath();shape(c,px(cs.outlineWidth));shape(c);
    c.fillStyle=cs.outlineColor;c.fill('evenodd');
  }
  const edge=[cs.borderTopWidth,cs.borderRightWidth,cs.borderBottomWidth,cs.borderLeftWidth].map(px);
  const back=cs.backgroundImage.startsWith('linear-gradient') ? gradient(c,cs.backgroundImage,w,h-edge[0]-edge[2]) : cs.backgroundColor;
  c.save();
  c.beginPath();shape(c,0,edge);
  c.translate(0,(edge[0]-edge[2])/2); // 색 변화는 테두리 안쪽의 가운데를 기준으로 한다
  c.fillStyle=back;c.fill();
  c.restore();
  if(edge.some(Boolean)){
    // 네 변의 색이 다를 수 있다 (이름표의 주인 색 줄)
    c.save();
    c.beginPath();shape(c);shape(c,0,edge);c.clip('evenodd');
    const [t,right,b,l]=edge;
    c.fillStyle=cs.borderLeftColor;c.fillRect(-w/2,-h/2,w,h);
    if(t){c.fillStyle=cs.borderTopColor;c.fillRect(-w/2,-h/2,w,t)}
    if(b){c.fillStyle=cs.borderBottomColor;c.fillRect(-w/2,h/2-b,w,b)}
    c.restore();
  }
  for(const s of list(cs.boxShadow).map(shade)){
    if(!s.inset)continue;
    c.save();
    c.beginPath();shape(c,0,edge);c.clip();
    c.beginPath();shape(c,0,edge);c.translate(s.x,s.y);shape(c,-s.spread,edge);
    c.fillStyle=s.ink;c.fill('evenodd');
    c.restore();
  }
  return edge;
}

/** 분리된 캔버스는 serif만으로는 다른 한글 글꼴을 고를 수 있다 */
const family=cs=>cs.fontFamily.replace(/(^|, )serif$/,'$1"Noto Serif CJK KR", serif');
function setFont(c,cs) {
  c.font=cs.fontWeight+' '+cs.fontSize+' '+family(cs);
  c.letterSpacing=cs.letterSpacing==='normal' ? '0px' : cs.letterSpacing;
  c.textBaseline='alphabetic';
  c.textAlign='center';
}
/** 줄 가운데(y)에서 글자 밑선까지 */
function baseline(c,text,size) {
  const m=c.measureText(text);
  return Number.isFinite(m.fontBoundingBoxAscent) ? (m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2 : size*.36;
}
/** 가운데가 x,y인 한 줄. 그림자 → 글자 둘레 → 글자 순서로 그린다 */
function paintText(c,cs,text,x,y,cast) {
  setFont(c,cs);
  const base=y+baseline(c,text,px(cs.fontSize)),line=px(cs.webkitTextStrokeWidth);
  const draw=()=>{
    if(line){
      c.lineWidth=line;c.lineJoin='miter';c.miterLimit=4;
      c.strokeStyle=cs.webkitTextStrokeColor;c.strokeText(text,x,base);
    }
    c.fillStyle=cs.color;c.fillText(text,x,base);
  };
  for(const s of list(cs.textShadow).map(shade).reverse()){
    // 글자는 종이 밖에 그리고 그림자만 떨어뜨린다. 제자리에 그리면 글자가 겹쳐 두꺼워진다
    const away=4096,[dx,dy,blur]=cast(s),m=c.getTransform();
    c.save();
    c.setTransform(m.a,m.b,m.c,m.d,m.e-away,m.f);
    c.shadowOffsetX=dx+away;c.shadowOffsetY=dy;c.shadowBlur=blur;c.shadowColor=s.ink;
    draw();
    c.restore();
  }
  draw();
}

/** 이름표(.bp): 가운데 한 줄, 명소는 앞에 작은 별 */
function paintPlaque(c,el,cs,edge,h,cast) {
  const span=el.querySelector('span'),look=getComputedStyle(span),fit=new DOMMatrix(look.transform==='none' ? undefined : look.transform);
  if(el.matches('.tp.own')){ // 윗줄 이름표의 주인 색 줄은 안쪽에 있다 (app.css ::before)
    const stripe=px(getComputedStyle(el,'::before').height),w=px(cs.width);
    c.fillStyle=getComputedStyle(el,'::before').backgroundColor;
    c.fillRect(-w/2+edge[3],h/2-edge[2]-stripe,w-edge[1]-edge[3],stripe);
  }
  const star=span.querySelector('i'),label=span.lastChild.textContent;
  c.save();
  c.translate(fit.e,(edge[0]-edge[2])/2);
  c.scale(fit.a,1);
  setFont(c,look);
  const width=c.measureText(label).width,gap=star ? star.offsetWidth+px(getComputedStyle(star).marginRight) : 0;
  paintText(c,look,label,gap/2,0,cast);
  if(star){
    const st=getComputedStyle(star),size=px(look.fontSize);
    setFont(c,look);
    const base=baseline(c,label,size)-px(st.verticalAlign);
    setFont(c,st);
    c.fillStyle=st.color;
    c.fillText('★',-width/2,base);
  }
  c.restore();
}

/**
 * 요소 하나를 작은 그림으로. grid는 굳힌 판의 촘촘함(한 눈금에 kx×ky 화소)이다.
 * 판의 화소에 맞춰 뜨므로 옮겨 찍을 때 흐려지지 않는다
 */
function stamp(el,{kx,ky},paint) {
  const cs=getComputedStyle(el),w=px(cs.width),h=px(cs.height);
  const m=new DOMMatrix(cs.transform==='none' ? undefined : cs.transform);
  const x=px(cs.left)+w/2+m.e,y=px(cs.top)+h/2+m.f;
  const inner=el.matches('.lot-seal') ? getComputedStyle(el.firstElementChild) : cs;
  const reach=list(inner.boxShadow).map(shade).reduce((a,s)=>s.inset ? a : Math.max(a,s.spread+s.blur*1.5+Math.max(Math.abs(s.x),Math.abs(s.y))),
    Math.max(inner.outlineStyle==='solid' ? px(inner.outlineWidth) : 0,px(cs.webkitTextStrokeWidth)/2+4))+4;
  const halfW=(Math.abs(m.a)*w+Math.abs(m.c)*h)/2+reach,halfH=(Math.abs(m.b)*w+Math.abs(m.d)*h)/2+reach;
  const l=Math.floor((x-halfW)*kx),t=Math.floor((y-halfH)*ky),canvas=document.createElement('canvas');
  canvas.width=Math.ceil((x+halfW)*kx)-l;canvas.height=Math.ceil((y+halfH)*ky)-t;
  canvas.lang=document.documentElement.lang;
  const c=canvas.getContext('2d',{willReadFrequently:true}),k=Math.sqrt(kx*ky);
  if(!c)throw Error('canvas');
  c.setTransform(kx*m.a,ky*m.b,kx*m.c,ky*m.d,x*kx-l,y*ky-t);
  paint(c,cs,w,h,s=>[kx*(m.a*s.x+m.c*s.y),ky*(m.b*s.x+m.d*s.y),s.blur*k]);
  return {l:l/kx,t:t/ky,r:(l+canvas.width)/kx,b:(t+canvas.height)/ky,draw(pen){
    const {e,f}=pen.getTransform(); // 판의 왼쪽 위 끝이 종이의 어느 화소인가
    pen.save();
    pen.setTransform(1,0,0,1,Math.round(e),Math.round(f));
    pen.drawImage(canvas,l,t);
    pen.restore();
  }};
}
const text=el=>[...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.data);
function sign(el,grid) {
  return stamp(el,grid,(c,cs,w,h,cast)=>{
    const edge=paintBox(c,cs,w,h,cast);
    if(el.matches('.bp')){paintPlaque(c,el,cs,edge,h,cast);return}
    const lines=text(el),step=px(cs.lineHeight),mid=(edge[0]+px(cs.paddingTop)-edge[2]-px(cs.paddingBottom))/2;
    lines.forEach((line,i)=>paintText(c,cs,line,0,mid+(i-(lines.length-1)/2)*step,cast));
  });
}
const seal=(el,grid)=>stamp(el,grid,(c,_,w,h,cast)=>{
  const cs=getComputedStyle(el.firstElementChild);
  paintBox(c,cs,px(cs.width),px(cs.height),cast);
  paintText(c,cs,el.firstElementChild.textContent,0,0,cast);
});

/** 귀퉁이 그림과 앞줄 지붕. 그림이 아직 없으면 null */
function corner(img) {
  if(!img.complete || !img.naturalWidth)return null;
  const s=img.style,[x,y,w,h]=[s.left,s.top,s.width,s.height].map(px),[ox,oy]=s.transformOrigin.split(' ').map(px);
  const k=px(s.transform.slice(6)) || 1,l=x+ox-ox*k,t=y+oy-oy*k;
  const cut=s.clipPath.match(/-?[\d.]+(?=px)|\b0\b/g)?.map(Number);
  return {l,t,r:l+w*k,b:t+h*k,draw(pen){
    pen.save();
    if(cut){
      pen.beginPath();
      for(let i=0;i<cut.length;i+=2)pen[i ? 'lineTo' : 'moveTo'](l+cut[i]*k,t+cut[i+1]*k);
      pen.clip();
    }
    pen.imageSmoothingQuality='high';
    pen.drawImage(img,l,t,w*k,h*k);
    pen.restore();
  }};
}

/** 지도 구역선과 내 땅 테두리(#marks의 path·polygon) */
function mark(el) {
  const cs=getComputedStyle(el),line=px(cs.strokeWidth),d=el.getAttribute('d') ?? 'M'+el.getAttribute('points').trim().split(/\s+/).join('L')+'Z';
  let l=Infinity,t=Infinity,r=-Infinity,b=-Infinity;
  for(const [,x,y] of d.matchAll(/(-?[\d.]+),(-?[\d.]+)/g)){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}
  const path=new Path2D(d),rule=el.getAttribute('fill-rule') ?? 'nonzero';
  const fill=cs.fill==='none' ? null : cs.fill,faint=px(cs.fillOpacity),alpha=px(cs.opacity),ink=cs.stroke,join=cs.strokeLinejoin;
  const dash=cs.strokeDasharray==='none' ? [] : cs.strokeDasharray.split(',').map(px);
  const land=el.closest('[clip-path]') && [...document.querySelectorAll('#mapland polygon')].map(p=>'M'+p.getAttribute('points').trim().split(/\s+/).join('L')+'Z').join('');
  const draw=pen=>{
    pen.save();
    if(land)pen.clip(new Path2D(land));
    if(fill){pen.globalAlpha=alpha*faint;pen.fillStyle=fill;pen.fill(path,rule)}
    pen.globalAlpha=alpha;pen.strokeStyle=ink;pen.lineWidth=line;pen.lineJoin=join;pen.setLineDash(dash);
    pen.stroke(path);
    pen.restore();
  };
  return {l:l-line,t:t-line,r:r+line,b:b+line,draw};
}

const later=(fn,wait)=>globalThis.requestIdleCallback ? requestIdleCallback(fn,{timeout:wait}) : setTimeout(fn,60);
/** 이만큼까지는 바로 굽는다. 땅 하나를 사면 이름표, 지명, 구역선, 표식 네댓 개가 바뀐다 */
const FEW=10;
/**
 * 구운 글자를 늘 지금 판에 맞춰 둔다.
 * models()는 태블릿의 판(tablet.js), pawns()는 말이 서 있는 네모들,
 * spot()은 다가가 멈출(멈춘) 자리 {l,t,r,b,kx,ky}다. 판 전체를 볼 때는 null
 *   update()       이름, 구역선, 표식이 바뀌었을 때. 몇 개면 바로, 처음처럼 많으면 한가할 때 나눠 굽는다
 *   settle()       말이나 화면의 자리만 바뀌었을 때
 *   foresee(자리)  곧 다가갈 자리의 글자를 한가할 때 미리 굽는다. 한 번 구운 것은 그 배율로 다시 다가갈 때 그대로 쓴다
 *   hurry(켬)      화면이 가려져 있는 동안에는 나누지 않고 바로 굽는다
 */
export function labelCache(models,pawns,spot) {
  const $=id=>document.getElementById(id);
  const kept=new Map(); // 촘촘함 → (요소나 그 모습을 적은 글 → {key, item})
  let round=0,font=0,shown=null,limit=FEW;
  document.fonts?.addEventListener('loadingdone',()=>{font++;update()});
  const meshOf=at=>at.kx.toFixed(4)+'/'+at.ky.toFixed(4);
  const shelf=at=>{
    const mesh=meshOf(at),found=kept.get(mesh) ?? new Map();
    kept.delete(mesh);kept.set(mesh,found);
    for(const old of kept.keys())if(kept.size>4)kept.delete(old);
    return found;
  };
  /** 지금 판에 있는 것을 겹치는 순서대로 적는다. 아직 준비되지 않은 그림이 있으면 null */
  function look(){
    const rows=[];
    const add=(el,key,make,part,id=el)=>rows.push({el,id,key,make,part});
    const picture=(img,part)=>{
      if(img.complete && img.naturalWidth){add(img,img.src,corner,part);return true}
      img.addEventListener('load',update,{once:true});
      return false;
    };
    if($('corners').querySelector('.corner:not(.art)'))return null; // 그림이 없는 귀퉁이는 굽지 않는다
    for(const img of $('corners').children)if(!picture(img,'under'))return null;
    // 구역선과 표식은 살 때마다 새 요소로 바뀐다. 요소 대신 모습을 적은 글로 찾아야 그대로인 것을 다시 굽지 않는다
    for(const el of document.querySelectorAll('#marks :is(path,polygon)'+(window.GFX?.phone ? '' : ',#pulse.on polygon')))add(el,'',mark,'under',el._look??=el.outerHTML);
    const titles=[...$('nms').children].sort((a,b)=>(+a.style.zIndex || 0)-(+b.style.zIndex || 0));
    for(const el of [...titles,...$('signs').children])add(el,font+el.className+el.style.cssText,sign,'under');
    for(const img of document.querySelectorAll('#ents>.corner-top'))if(!picture(img,'over'))return null;
    const {style}=$('world'),aspect=style.getPropertyValue('--seal-aspect')+style.getPropertyValue('--marker-scale');
    for(const el of $('lotSeals').children)add(el,aspect,seal,'seal',el._look??=el.outerHTML);
    return rows;
  }
  const missing=(rows,at)=>{const have=shelf(at);return rows.filter(({id,key})=>have.get(id)?.key!==key)};
  const bake=(row,at)=>shelf(at).set(row.id,{key:row.key,item:row.make(row.el,at)});
  const itemOf=(row,at)=>shelf(at).get(row.id).item;
  /** 하나씩 굽되 한 번에 0.01초를 넘기지 않는다. still()이 false가 되면 그만둔다 */
  function slowly(rows,at,still,done=()=>{}){
    const left=missing(rows,at);
    later(function step(idle){
      if(!still())return;
      try{
        const end=performance.now()+Math.max(8,(idle?.timeRemaining?.() ?? 0)-3);
        while(left.length){
          bake(left.shift(),at);
          if(left.length && performance.now()>=end){later(step,90);return}
        }
        done();
      }catch(error){console.warn('글자를 굽지 못했습니다',error)}
    },500);
  }
  function update(){
    const mine=++round,at=models()?.grid,rows=at && look();
    if(!rows)return;
    const finish=()=>{
      // 이제 없는 글자는 버린다
      for(const have of kept.values()){
        const ids=new Set(rows.map(row=>row.id));
        for(const id of have.keys())if(!ids.has(id))have.delete(id);
      }
      shown=rows;
      settle(true);
    };
    const left=missing(rows,at);
    if(left.length<=limit){left.forEach(row=>bake(row,at));finish()}
    else slowly(rows,at,()=>mine===round,finish);
  }
  let around='';
  const box=(row,at)=>itemOf(row,at);
  function settle(all=false){
    const board=models(),at=board?.grid;
    // 창 크기가 바뀌어 새 배율로 아직 다 굽지 못했으면 update()가 끝나면서 다시 부른다
    if(!shown || !at || shown.some(row=>!shelf(at).has(row.id)))return;
    // 소유 표식은 말보다 앞에 보여야 한다. 말이 겹치는 표식만 굽지 않고 원래 것을 말 위에 둔다
    const standing=pawns(),live=new Set(shown.filter(row=>row.part==='seal' && standing.some(spot=>overlaps(spot,box(row,at)))));
    const now=[...live].map(row=>row.el.dataset.i).join();
    if(now!==around)all=true;
    around=now;
    const hand=(rows,at,close)=>board.setLabels(rows.filter(row=>row.part==='under').map(row=>itemOf(row,at)),
      rows.filter(row=>row.part!=='under' && !live.has(row)).map(row=>itemOf(row,at)),close);
    if(all){
      for(const row of shown)if(row.part==='seal')row.el.classList.toggle('live',live.has(row));
      hand(shown,at,false);
    }
    const near=spot();
    if(!near)return;
    const rows=shown.filter(row=>overlaps(box(row,at),near)),left=missing(rows,near),want=board.near;
    if(!want)return;
    if(left.length<=limit){left.forEach(row=>bake(row,near));if(all || !want.ready)hand(rows,near,true)}
    else slowly(rows,near,()=>board.near===want && spot()===near && shown?.includes(rows[0]),()=>settle(true));
  }
  function foresee(near){
    const at=models()?.grid,rows=shown;
    if(rows && at && !missing(rows,at).length)slowly(rows.filter(row=>overlaps(box(row,at),near)),near,()=>rows===shown);
  }
  return {update,settle:()=>settle(),foresee,hurry(on){limit=on ? Infinity : FEW}};
}
