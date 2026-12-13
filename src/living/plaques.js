// Cache only the rim while the camera moves. The original DOM remains the
// source for typography, colours, player borders, projection and accessibility.
export function plaqueCache(host,models) {
  let pending=false;
  let fontRevision=0;
  document.fonts.addEventListener('loadingdone',()=>{
    fontRevision++;
    schedule();
  });
  const px=parseFloat;
  function paint(el) {
    const key=fontRevision+':'+el._owner;
    if(el._plaque?.key===key)return el._plaque;
    const canvas=document.createElement('canvas');
    canvas.lang=document.documentElement.lang;
    const c=canvas.getContext('2d',{willReadFrequently:true});
    if(!c)return;
    const cs=getComputedStyle(el), span=el.querySelector('span');
    const w=px(cs.width),h=px(cs.height),size=px(cs.fontSize);
    const top=px(cs.borderTopWidth),bottom=px(cs.borderBottomWidth);
    const left=px(cs.borderLeftWidth),rad=px(cs.borderTopLeftRadius);
    const x=px(cs.left),y=px(cs.top);
    const rot=new DOMMatrix(cs.transform);
    const box=new Path2D();
    box.roundRect(0,0,w,h,rad);
    const extX=Math.abs(rot.a)*w+Math.abs(rot.b)*h;
    const extY=Math.abs(rot.b)*w+Math.abs(rot.a)*h;
    canvas.width=Math.ceil(extX)+18;
    canvas.height=Math.ceil(extY)+18;
    const l=Math.floor(x-canvas.width/2),t=Math.floor(y-canvas.height/2);
    c.save();
    c.translate(x-l,y-t);
    c.rotate(Math.atan2(rot.b,rot.a));
    c.translate(-w/2,-h/2);
    c.fillStyle=cs.borderLeftColor;
    c.shadowColor='rgba(0,0,0,.38)';
    c.shadowOffsetY=size*.07;
    c.shadowBlur=size*.14;
    c.fill(box);
    c.shadowColor='transparent';
    c.clip(box);
    c.fillStyle=cs.borderTopColor;
    c.fillRect(0,0,w,top);
    c.fillStyle=cs.borderBottomColor;
    c.fillRect(0,h-bottom,w,bottom);
    const bg=c.createLinearGradient(0,top,0,h-bottom);
    const colours=cs.backgroundImage.match(/(?:rgba?|color)\([^)]+\)|#[0-9a-f]+/gi);
    if(!colours || colours.length!==2){c.restore();return false}
    bg.addColorStop(0,colours[0]);
    bg.addColorStop(1,colours[1]);
    c.fillStyle=bg;
    c.beginPath();
    c.roundRect(left,top,w-2*left,h-top-bottom,Math.max(0,rad-left));
    c.fill();
    c.fillStyle='rgba(255,255,255,.6)';
    c.fillRect(left,top,w-left*2,1);
    c.fillStyle='rgba(0,0,0,.12)';
    c.fillRect(left,h-bottom-1,w-left*2,1);
    if(el.matches('.tp.own')){
      const stripe=px(getComputedStyle(el,'::before').height);
      c.fillStyle=cs.borderBottomColor;
      c.fillRect(left,h-bottom-stripe,w-left*2,stripe);
    }
    c.save();
    const textTransform=new DOMMatrix(getComputedStyle(span).transform);
    c.translate(w/2+textTransform.e,(h+top-bottom)/2);
    c.scale(textTransform.a,1);
    const star=span.querySelector('i');
    const label=span.lastChild.textContent;
    // Detached canvases can select a different CJK font for generic serif.
    const family=cs.fontFamily.replace(/\bserif$/, '"Noto Serif CJK KR", serif');
    c.font=cs.fontWeight+' '+cs.fontSize+' '+family;
    c.letterSpacing=getComputedStyle(span).letterSpacing;
    c.textBaseline='alphabetic';
    c.textAlign='center';
    const gap=star ? star.offsetWidth+px(getComputedStyle(star).marginRight) : 0;
    const metrics=c.measureText(label);
    const baseline=Number.isFinite(metrics.fontBoundingBoxAscent)
      ? (metrics.fontBoundingBoxAscent-metrics.fontBoundingBoxDescent)/2 : size*.36;
    c.fillStyle=cs.color;
    c.shadowColor=star?'#070b16':'rgba(255,255,255,.45)';
    c.shadowOffsetY=1;
    c.fillText(label,gap/2,baseline);
    if(star){
      const st=getComputedStyle(star);
      c.font=st.fontWeight+' '+st.fontSize+' '+family;
      c.fillStyle=st.color;
      c.fillText('★',-metrics.width/2,baseline-size*.11);
    }
    c.restore();
    // Match the fading lower rim beneath the north row of roofs.
    if(el.matches('.tp.built')){
      const fade=c.createLinearGradient(0,0,0,h);
      fade.addColorStop(.70,'black');
      fade.addColorStop(.81,'rgba(0,0,0,.85)');
      fade.addColorStop(1,'transparent');
      c.globalCompositeOperation='destination-in';
      c.fillStyle=fade;
      c.fillRect(0,0,w,h);
    }
    c.restore();
    return el._plaque={canvas,l,t,key};
  }
  function schedule() {
    if(pending)return;
    pending=true;
    requestAnimationFrame(()=>{
      pending=false;
      const cache=models();
      if(!cache)return;
      const items=[...host.querySelectorAll('.bp')];
      // Keep live lettering if the browser can't rasterize a plaque.
      try {
        const rendered=items.map(paint);
        cache.setRim(rendered.every(Boolean)?rendered:[]);
      } catch {
        cache.setRim([]);
      }
    });
  }
  return schedule;
}
