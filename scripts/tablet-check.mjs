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
  // Check both hand-offs separately from the timing run. A cached camera
  // frame must contain the same tiles as the four live foreground strips.
  await page.evaluate(async () => {
    const dn=window.__dn;
    const flat=document.querySelector('.zoom-board');
    const plaques=[...document.querySelectorAll('#signs .bp')];
    if(plaques.length!==32)throw Error('테두리 지명 누락');
    function verify(moving) {
      const visible=el=>getComputedStyle(el).visibility==='visible';
      if (!visible(document.querySelector('.live-board'))) throw Error('확대 전환 중 바탕이 사라짐');
      const live=document.querySelectorAll('.raised-row');
      if (!flat || visible(flat)!==moving || [...live].some(el=>visible(el)===moving))
        throw Error('카메라와 건물 표시 전환 실패');
      if(plaques.some(el=>!el.matches('.mine')&&visible(el)===moving))throw Error('지명판 전환 실패');
      if (moving && getComputedStyle(document.querySelector('#signs')).clipPath==='none')
        throw Error('확대 중 지붕이 지명에 가려짐');
    }
    function samePixels() {
      const canvas=document.createElement('canvas');
      canvas.width=canvas.height=2048;
      const pen=canvas.getContext('2d',{willReadFrequently:true});
      pen.drawImage(document.querySelector('.live-board'),0,0);
      // 내 땅의 금색 이름표는 확대 그림에 굳히지 않고 늘 위에 살아 있다
      for(const el of plaques){
        if(el.matches('.mine'))continue;
        const {canvas,l,t}=el._plaque;
        pen.drawImage(canvas,l,t);
      }
      for(const row of document.querySelectorAll('.raised-row'))
        pen.drawImage(row,parseInt(row.style.left),parseInt(row.style.top));
      // 확대용 그림은 메모리를 아끼려고 판보다 작아 테두리 화소가 조금씩 다르다. 같은 크기로 맞춰 16화소 네모의 평균끼리 견준다.
      // 칸이나 지명 글자가 하나라도 빠지면 그 네모의 평균이 크게 달라진다
      const size=flat.width,cells=size/16;
      const averages=source=>{
        const copy=document.createElement('canvas');
        copy.width=copy.height=size;
        const c=copy.getContext('2d',{willReadFrequently:true});
        c.drawImage(source,0,0,size,size);
        const data=c.getImageData(0,0,size,size).data,sum=new Float64Array(cells*cells*3);
        for(let y=0;y<size;y++)for(let x=0;x<size;x++)for(let k=0;k<3;k++)
          sum[((y>>4)*cells+(x>>4))*3+k]+=data[(y*size+x)*4+k]/256;
        return sum;
      };
      const one=averages(canvas),two=averages(flat),gap=Math.max(...one.map((v,i)=>Math.abs(v-two[i])));
      if(gap>6)throw Error('합성본과 실제 판 불일치 '+gap.toFixed(1));
    }
    verify(false);
    samePixels();
    for (const move of [()=>dn.zoomTo(12,true),()=>dn.zoomOut()]) {
      const done=move();
      await new Promise(requestAnimationFrame);
      verify(true);
      await done;
      verify(false);
    }
    dn.setSpeed(4);
    await dn.ownAll(1,2);
    await new Promise(requestAnimationFrame);
    samePixels();
    // A small edit must refresh the lettering inside the fixed plaque.
    await dn.ownAll(2,12);
    await new Promise(requestAnimationFrame);
    samePixels();
    dn.setSpeed(1);
  });
  assert.deepEqual(await north(),unowned);
  assert.equal(check.caps,27);
  assert.deepEqual(check.errors,[]);
  await page.evaluate(() => { window.__dn.newGame(); window.__dn.stop(); });
  assert.equal(await page.locator('.city-caps img[hidden]').count(),0);
  assert.equal(await page.locator('.city-piece,.raised-row,.zoom-board:visible').count(),0);
  await page.waitForSelector('#world.cached-rim');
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
      const data=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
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
