// Run against npm run preview. Verify all city selectors and served artwork.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import { cityIds, modelsFor, openAllCities } from './city-packs.mjs';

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
    if (id==='seoul') {
      assert.equal(await gallery.locator('h2').textContent(),'남산서울타워');
      assert.deepEqual(await gallery.locator('.tiers button').allTextContents(),
        ['남산 전망대','소나무 산책길','사랑의 자물쇠','케이블카 야경']);
    }
    if (id==='busan') {
      assert.equal(await gallery.locator('h2').textContent(),'해운대해수욕장');
      assert.deepEqual(await gallery.locator('.tiers button').allTextContents(),
        ['모래사장과 파라솔','파도와 갈매기','모래축제','한여름 해운대']);
    }
    if (id==='samcheok') {
      assert.equal(await gallery.locator('h2').textContent(),'죽서루');
      assert.deepEqual(await gallery.locator('.tiers button').allTextContents(),
        ['절벽 위 누각','대나무와 갈대','두루미 나는 강가','등불 띄운 오십천']);
    }
    if (id==='gyeongju') {
      assert.equal(await gallery.locator('h2').textContent(),'불국사');
      assert.deepEqual(await gallery.locator('.tiers button').allTextContents(),
        ['돌다리와 자하문','소나무 뜰','석등과 꽃길','불국사 다보탑']);
    }
    if (id==='cheonan') {
      assert.equal(await gallery.locator('h2').textContent(),'천안호두과자');
      assert.deepEqual(await gallery.locator('.tiers button').allTextContents(),
        ['역 앞 수레','동네 과자점','호두과자 본점','전국구 선물가게']);
    }
    if (id==='daejeon') {
      assert.equal(await gallery.locator('h2').textContent(),'성심당');
      assert.deepEqual(await gallery.locator('.tiers button').allTextContents(),
        ['찐빵집','동네 제과점','소문난 빵집','전국구 빵집']);
    }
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
