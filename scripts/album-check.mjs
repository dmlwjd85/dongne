// Run against npm run preview. Verify all city selectors and served artwork.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import { cityIds, modelsFor, openAllCities, stagesFor } from './city-packs.mjs';

// 명소 구경에서 가장 먼저 보이는 대표 명소
const FIRST = {seoul:'남산서울타워',busan:'해운대해수욕장',samcheok:'죽서루',gyeongju:'불국사',cheonan:'천안호두과자',daejeon:'성심당'};

const url = new URL(process.argv[2] || 'http://127.0.0.1:4181/dongne/');
const browser = await chromium.launch({executablePath: process.env.CHROMIUM});
try {
  const page = await browser.newPage({viewport:{width:1366,height:768},serviceWorkers:'block'});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('response', r => { if (r.status() >= 400) errors.push(r.url()); });
  await openAllCities(page);
  await page.goto(url.href);
  const ids = cityIds;
  for (const id of ids) {
    url.search = '?pack=' + id;
    await page.goto(url.href);
    await page.locator('.browse').click();
    const gallery = page.locator('dialog.landmarks');
    const count = await gallery.locator('option').count();
    assert.equal(count,Object.keys(modelsFor(id)).length,id);
    assert.equal(await page.evaluate(()=>DN.pack.id),id);
    const name = await gallery.locator('h2').textContent();
    if (FIRST[id]) assert.equal(name,FIRST[id]);
    assert.deepEqual(await gallery.locator('.tiers button').allTextContents(),stagesFor(id)[name],id+' '+name);
    const frames = await gallery.evaluate(async el => {
      const images = new Set();
      for (let i=0; i<el.querySelectorAll('option').length; i++) {
        for (const b of el.querySelectorAll('.tiers button')) {
          b.click();
          const until = performance.now()+6000;
          while(el.querySelector('.miniature').getAttribute('aria-busy')==='true'){
            if(performance.now()>until)throw Error('명소 그림 표시 시간 초과');
            await new Promise(requestAnimationFrame);
          }
          const img=el.querySelector('.miniature img');
          await img.decode();
          if (!img.naturalWidth || !img.alt.includes(b.textContent)) throw Error(img.src);
          images.add(img.src);
        }
        el.querySelector('nav button:last-child').click();
      }
      return images.size;
    });
    assert.equal(frames, count*4);
    await page.keyboard.press('Escape');
    await gallery.waitFor({state:'detached'});
    console.log(id,frames,'frames');
  }
  assert.deepEqual(errors,[]);
} finally { await browser.close(); }
