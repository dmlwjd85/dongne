// Run after npm run build && npm run preview. This checks Chromium rendering,
// not RK3576 GPU timing. Use the same host for both sides of a comparison.
import assert from 'node:assert/strict';
import { chromium } from 'playwright';

const url = new URL(process.argv[2] || 'http://localhost:4181/dongne/');
const pack = process.argv[3] ?? 'dangjin';
url.search = '?pack='+pack+'&mode=direct&seed=7&quality=full';
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
try {
  const page = await browser.newPage({
    viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2,
    userAgent: 'Mozilla/5.0 (Linux; Android 16; RK3576D) AppleWebKit/537.36 Chrome/137.0.0.0 Safari/537.36',
    isMobile: true, hasTouch: true, serviceWorkers: 'block',
  });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(url.href);
  await page.waitForSelector('#world.ready');
  assert.equal(await page.evaluate(()=>window.__dn.state().pack),pack);
  assert.equal(await page.evaluate(()=>window.__dn.TILES.length),36);
  assert.equal(await page.getAttribute('#stage','data-renderer'), 'tablet');
  await page.evaluate(()=>{
    // 사기 전에는 흑백으로 인쇄한 면, 찬스와 세금은 처음부터 색이 있는 면이다
    DN.pack.tiles.forEach(({kind,name},i)=>{
      const cap=document.querySelector('.city-model[data-cap="'+i+'"]');
      if(!!cap?.src.endsWith('--1.webp')!==(kind==='land'||kind==='spot'))throw Error('시작 시 색상 오류 '+name);
    });
    {
      const labels=[...document.querySelectorAll('#nms .pt-map-name')];
      if(labels.length!==31)throw Error('지도 지명 누락');
      const boxes=labels.map(el=>el.getBoundingClientRect());
      for(const [i,a] of boxes.entries()){
        if(boxes.slice(i+1).some(b=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top))
          throw Error('지도 지명 겹침 '+labels[i].textContent);
      }
    }
  });
  const perspective=await page.evaluate(()=>{
    const matrix=new DOMMatrix(getComputedStyle(document.querySelector('#world')).transform);
    const {TILES}=window.__dn;
    return {width:matrix.a/matrix.d,near:TILES[32].depth,far:TILES[13].depth};
  });
  assert.ok(perspective.width>1 && perspective.width<=1.29);
  assert.ok(perspective.near>perspective.far*1.04 && perspective.near<1.08);
  // Check the panel itself as well as the text baseline within it.
  const north = () => page.locator('#signs .bp.tp').evaluateAll(els => els.map(el => {
    const rect=el.getBoundingClientRect();
    const label=el.querySelector('span');
    const {q}=__dn.TILES[Number(el.dataset.i)];
    const [a,b]=q.slice(2), angle=Math.atan2(a[1]-b[1],a[0]-b[0]);
    const rot=new DOMMatrix(getComputedStyle(el).transform);
    const dx=parseFloat(el.style.left)-(a[0]+b[0])/2;
    const dy=parseFloat(el.style.top)-(a[1]+b[1])/2;
    const inset=dy*Math.cos(angle)-dx*Math.sin(angle)-el.offsetHeight/2;
    if(Math.abs(rot.b-Math.sin(angle))>.008 || inset<16 || inset>22 ||
       Math.abs(dx*Math.cos(angle)+dy*Math.sin(angle))>2) throw Error('윗줄 지명 각도·간격 '+label.textContent);
    return [el.dataset.i, rect.x, rect.y, label.offsetTop, getComputedStyle(label).transform];
  }));
  const unowned=await north();
  assert.equal(unowned.length,8);
  await page.evaluate(async () => {
    window.__dn.stop();
    await window.__dn.ownAll(3);
  });
  await page.waitForTimeout(1700);
  assert.deepEqual(await north(),unowned);
  const check = await page.evaluate(async () => {
    const times = [];
    const dn = window.__dn;
    const animations = document.getAnimations().length;
    let running = true;
    function sample(now) {
      if (running) {
        times.push(now);
        requestAnimationFrame(sample);
      }
    }
    requestAnimationFrame(sample);
    const offsets = [];
    for (const i of [13,8,24,35]) {
      await dn.zoomTo(i,true);
      const matrix = new DOMMatrix(getComputedStyle(document.querySelector('#world')).transform);
      const [x,y] = dn.TILES[i].c;
      const pt = matrix.transformPoint({x,y});
      const stage = document.querySelector('#stage');
      offsets.push(Math.hypot(pt.x-stage.clientWidth/2,pt.y-stage.clientHeight/2));
      await dn.zoomOut();
    }
    running = false;
    const frameTimes = times.slice(1).map((t,i) => t-times[i]).sort((a,b)=>a-b);
    return {
      animations, fps: 1000*frameTimes.length/(times.at(-1)-times[0]),
      p95: frameTimes[Math.floor(frameTimes.length*.95)], worst: frameTimes.at(-1),
      cached: document.querySelectorAll('.city-piece img[style*="visibility: hidden"]').length,
      caps: document.querySelectorAll('.city-caps img[hidden]').length,
      maxOffset:Math.max(...offsets),
      rows:document.querySelectorAll('.raised-row').length,
      errors:dn.errors
    };
  });
  console.log(check);
  assert.ok(check.maxOffset<1, '도착 칸이 확대 화면 중앙에서 벗어남');
  assert.equal(check.rows,4);
  assert.equal(check.cached,27);
  await page.evaluate(() => {
    for (const reg of Object.values(window.REGIONS)) {
      if (!reg.img) continue;
      const [x,y,w,h] = reg.box;
      if (reg.c[0]!==x+w/2 || reg.c[1]!==y+h/2) throw Error(reg.name);
    }
    const z = selector => Number(getComputedStyle(document.querySelector(selector)).zIndex);
    if (!(z('#tfxl') < z('.raised-row') && z('#pulse') < z('.raised-row') &&
          z('#signs') < z('.raised-row') && z('#tfxl') < z('#ents'))) throw Error('판 겹침 순서');
    // 출발과 여행 칸에 선 집은 뒤 칸 그림보다 앞, 그 칸에 선 말보다 뒤에 선다.
    const tops = [...document.querySelectorAll('#ents>.corner-top')];
    if (tops.length !== 2) throw Error('앞줄 귀퉁이 지붕');
    [1,26].forEach((tile,k) => {
      const piece = document.querySelector('#ents>.piece[data-tile="'+tile+'"]');
      if (!(Number(piece.style.zIndex) < Number(tops[k].style.zIndex))) throw Error('귀퉁이 지붕 겹침 '+tile);
    });
    const pawns = [...document.querySelectorAll('#ents>.pawn')].map(el=>Number(getComputedStyle(el).zIndex));
    if (pawns.length !== 4 || Math.min(...pawns) <= Number(tops[0].style.zIndex)) throw Error('출발 칸 지붕이 말을 가림');
    for (const i of [9,18]) {
      const name = document.querySelector('.cor[data-i="'+i+'"]');
      const rect = name.getBoundingClientRect();
      const corner = document.querySelector('.corner[data-tile="'+i+'"]').getBoundingClientRect();
      const stage = document.querySelector('#stage').getBoundingClientRect();
      // The two plaques are rotated. Measure their lower edge at the
      // midpoint above the lighthouse / rope, not a far bounding-box corner.
      const scale = new DOMMatrix(getComputedStyle(document.querySelector('#world')).transform).d;
      const centerBottom = rect.top + rect.height/2 + name.offsetHeight*scale/2;
      if (rect.top<stage.top || centerBottom>corner.top) throw Error(name.textContent);
    }
  });
  // 판은 늘 한 장으로 보인다(tablet.js). 그 한 장이 원래 층들(DOM 글자, 구역선, 건물 띠)을 겹친 모습과 같은지,
  // 멀리서·움직이는 동안·다가가서 저마다 맞는 한 장이 보이는지 본다.
  await page.addStyleTag({content:'#weather,.tile-life,#amb,.pawn{visibility:hidden!important}'});
  const shows=()=>page.evaluate(()=>{
    const visible=q=>[...document.querySelectorAll(q)].some(el=>getComputedStyle(el).visibility==='visible');
    return {far:visible('.zoom-board'),near:visible('.near-board'),live:visible('.live-board,.raised-row,#signs .bp,#nms>*,#marks>*')};
  });
  async function sameAsLayers(where){
    const flat=await page.screenshot();
    await page.evaluate(()=>document.querySelector('#world').classList.remove('flat','near'));
    const layers=await page.screenshot();
    await page.evaluate(()=>document.querySelector('#world').classList.add('flat'));
    // 글자 가장자리의 화소는 조금씩 다르다. 24화소 네모의 평균끼리 견주면 칸이나 글자가 하나라도 빠졌을 때 크게 달라진다
    const gap=await page.evaluate(async pics=>{
      const [one,two]=await Promise.all(pics.map(async data=>{
        const image=await createImageBitmap(await (await fetch('data:image/png;base64,'+data)).blob());
        const canvas=document.createElement('canvas'),k=24;
        canvas.width=Math.floor(image.width/k);canvas.height=Math.floor(image.height/k);
        const c=canvas.getContext('2d',{willReadFrequently:true});
        const full=document.createElement('canvas');full.width=image.width;full.height=image.height;
        const f=full.getContext('2d',{willReadFrequently:true});f.drawImage(image,0,0);
        const {data:px,width}=f.getImageData(0,0,image.width,image.height),sum=new Float64Array(canvas.width*canvas.height*3);
        for(let y=0;y<canvas.height*k;y++)for(let x=0;x<canvas.width*k;x++)for(let n=0;n<3;n++)
          sum[(Math.floor(y/k)*canvas.width+Math.floor(x/k))*3+n]+=px[(y*width+x)*4+n]/(k*k);
        return {sum,w:canvas.width};
      }));
      let worst=0,at='';
      one.sum.forEach((v,i)=>{const d=Math.abs(v-two.sum[i]);if(d>worst){worst=d;at=Math.floor(i/3)%one.w*24+','+Math.floor(i/3/one.w)*24}});
      return {worst,at};
    },[flat.toString('base64'),layers.toString('base64')]);
    if(process.env.SHOT){const {writeFileSync}=await import('node:fs');writeFileSync(process.env.SHOT+'-flat.png',flat);writeFileSync(process.env.SHOT+'-layers.png',layers)}
    assert.ok(gap.worst<16,where+' 한 장과 원래 층이 다름 '+gap.worst.toFixed(1)+' 자리 '+gap.at);
    return gap.worst;
  }
  const settled=cls=>page.waitForFunction(c=>document.querySelector('#world').matches(c),cls,{timeout:8000});
  await settled('.flat:not(.near,.zooming)');
  assert.deepEqual(await shows(),{far:true,near:false,live:false});
  const gaps=[await sameAsLayers('다 산 판')];
  for(const [move,end] of [['zoomTo(12,true)','.near'],['zoomOut()',':not(.near,.zooming)']]){
    await page.evaluate(m=>{window.moving=eval('__dn.'+m)},move);
    await page.evaluate(()=>new Promise(requestAnimationFrame));
    assert.deepEqual(await shows(),{far:true,near:false,live:false},'움직이는 동안에는 구운 한 장만 보인다');
    await page.evaluate(()=>window.moving);
    await settled(end);
    assert.deepEqual(await shows(),{far:true,near:end==='.near',live:false});
  }
  await page.evaluate(async()=>{__dn.setSpeed(4);await __dn.ownAll(1,2);await __dn.ownAll(2,12);__dn.setSpeed(1)});
  await page.waitForTimeout(700);
  gaps.push(await sameAsLayers('몇 칸을 고친 판'));
  console.log('한 장과 원래 층의 차이',gaps.map(n=>n.toFixed(1)).join(' · '));
  assert.deepEqual(await north(),unowned);
  assert.equal(check.caps,27);
  assert.deepEqual(check.errors,[]);
  await page.evaluate(() => { window.__dn.newGame(); window.__dn.stop(); });
  assert.equal(await page.locator('.city-caps img[hidden]').count(),0);
  assert.equal(await page.locator('.city-piece,.raised-row').count(),0);
  await page.waitForSelector('#world.flat',{state:'attached'});
  assert.equal(await page.locator('#signs .bp.own').count(),0);
  url.searchParams.set('scene','arrival');
  await page.goto(url.href);
  // The arrival and payday scenes use fixed tile numbers, including on new boards.
  const sceneTiles=pack==='dangjin'?[12,13,8]:[11,13,35];
  await page.waitForFunction(()=>window.DN?.pack); // load 이벤트가 판 자료보다 먼저 올 수 있다
  const names=await page.evaluate(ids=>ids.map(i=>DN.pack.tiles[i].name),sceneTiles);
  for (const name of names) {
    const zone=page.locator('.arrival-zone').filter({hasText:name});
    await zone.waitFor();
    const result=await zone.evaluate(el=>{
      const canvas=el.querySelector('.arrival-edge');
      const copy=document.createElement('canvas');copy.width=canvas.width;copy.height=canvas.height;
      const pen=copy.getContext('2d');pen.drawImage(canvas,0,0);
      const data=pen.getImageData(0,0,canvas.width,canvas.height).data;
      let gold=0;
      for(let i=0;i<data.length;i+=4)
        if(data[i+3]>220 && data[i]>215 && data[i+1]>140 && data[i]-data[i+2]>40)gold++;
      return {
        settled:!document.querySelector('#world.zooming'),
        outline:gold>100,
        layers:[...el.children].map(child=>child.className)
      };
    });
    assert.deepEqual(result,{settled:true,outline:true,layers:['arrival-edge','mlabel']},name);
    await zone.waitFor({state:'detached'});
  }
  await page.waitForFunction(()=>window.__dn.sceneDone==='arrival');
  assert.equal(await page.locator('.arrival-zone,.bp.own').count(),0);

  // A real double crosses Start, then the active player upgrades a house.
  await page.mouse.click(16,130);
  await page.evaluate(()=>{
    window.calls=[];
    const audio=window.DN.audio;
    for(const fn of ['fx','say']){
      const original=audio[fn].bind(audio);
      audio[fn]=(name,...args)=>{window.calls.push(fn+'/'+name);return original(name,...args)};
    }
    void window.__dn.runScene('salary');
  });
  await page.locator('#dicefx .dban').waitFor();
  assert.deepEqual(await page.evaluate(()=>{
    const dt=document.querySelector('#dicefx .dt');
    return {
      banner:dt.querySelector('.dban').textContent,
      bursts:dt.querySelectorAll('canvas.dburst').length,
      shaking:document.querySelector('#stage').getAnimations().length,
      faceAnimations:dt.querySelectorAll('.die.big').length &&
        [...dt.querySelectorAll('.die.big')].some(el=>el.getAnimations().length>0),
    };
  }),{banner:'더블!한 번 더',bursts:1,shaking:0,faceAnimations:false});
  const payday=page.locator('.payday[role="status"]');
  await payday.waitFor();
  assert.match(await payday.innerText(), /월급 두 배/);
  const notice=page.locator('.salary-upgrade[role="status"]');
  await notice.waitFor();
  const particle=(names[0].charCodeAt(names[0].length-1)-0xac00)%28?'을':'를';
  const who=await page.evaluate(()=>window.__dn.state().players[0].name);
  assert.equal((await notice.locator('p').innerText()).replace(/\s+/g,' '),
    `${who}님이 ${names[0]}${particle} 아파트로 업그레이드했습니다.`);
  await page.waitForFunction(()=>window.__dn.sceneDone==='salary');
  assert.equal(await page.locator('.salary-upgrade,#dicefx .dt').count(),0);
  assert.equal(await page.evaluate(i=>window.__dn.state().owners[i].level,sceneTiles[0]),2);
  const cues=await page.evaluate(()=>window.calls.filter(key=>['fx/double','say/double','say/salary-double','fx/hammer'].includes(key)));
  assert.deepEqual(cues,['fx/double','say/double','say/salary-double','fx/hammer']);
  assert.equal(await payday.count(),0);
  for(const [i,k] of ['spring','summer','autumn','winter'].entries()){
    await page.evaluate(i=>window.__dn.season(i),i);
    const count=await page.locator('#weather .wb.'+k).count();
    assert.ok(count>0 && count<=20);
    assert.equal(await page.evaluate(()=>document.querySelector('#weather').getAnimations({subtree:true}).length),count);
  }
  assert.deepEqual(await page.evaluate(()=>window.__dn.errors),[]);
  assert.deepEqual(errors,[]);
} finally {
  await browser.close();
}
