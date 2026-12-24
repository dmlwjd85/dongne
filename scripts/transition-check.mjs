// Hold one real image request per transition and inspect the visible frame.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import { openAllCities } from './city-packs.mjs';
const url = process.argv[2] || 'http://localhost:4181/dongne/';
const browser = await chromium.launch({executablePath:process.env.CHROMIUM});
try {
  for (const renderer of ['tablet','cached']) {
    const page=await browser.newPage({viewport:{width:1280,height:720},hasTouch:true,serviceWorkers:'block'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('https://fonts.googleapis.com/**',r=>r.abort());
    await openAllCities(page);
    await page.goto(url+'?pack=seoul&render='+renderer+'&quality=full&speed=4');
    await page.locator('.depart').waitFor();
    const hold=async pattern=>{
      let resume;
      const gate=new Promise(resolve=>{resume=resolve});
      const started=page.waitForRequest(pattern);
      await page.route(pattern,async r=>{await gate;await r.continue()},{times:1});
      return {started,resume};
    };
    await page.locator('.browse').click();
    const model=page.locator('.miniature img:not(.preview)');
    await model.waitFor();
    const before=await model.getAttribute('src');
    const album=await hold('**/seoul/namsan-1.webp');
    await page.locator('.tiers button').nth(1).click();
    await album.started;
    assert.equal(await model.getAttribute('src'),before);
    await page.locator('.tiers button').nth(2).click();
    await page.waitForSelector('.miniature img[src$="namsan-2.webp"]');
    album.resume();
    await page.waitForLoadState('networkidle');
    assert.match(await model.getAttribute('src'),/namsan-2\.webp$/);
    await page.locator('.dismiss').click();

    const board=await hold('**/tiles/base-00.webp');
    await page.locator('.depart').click();
    await board.started;
    await page.waitForTimeout(250);
    assert.ok(await page.locator('#home[inert]').isVisible());
    assert.ok(await page.locator('#boarding').isVisible());
    assert.ok(await page.locator('#seasonCard').isHidden());
    board.resume();
    await page.locator('#boarding').waitFor({state:'hidden'});
    assert.ok(await page.locator('#world.ready').isVisible());
    assert.ok(await page.locator('#home').isHidden());
    await page.locator('.aim-roll').waitFor();
    await page.evaluate(()=>__dn.stop());

    const tiles='#world>.base>img';
    const verify=async key=>{
      await page.waitForFunction(({tiles,key})=>{
        const images=[...document.querySelectorAll(tiles)];
        return images.length===16 && images.every(im=>im.naturalWidth && im.src.includes('base-'+key+'-'));
      },{tiles,key});
    };
    await verify('spring');
    const season=await hold('**/tiles/base-summer-00.webp');
    await page.evaluate(()=>__dn.season(1));
    await season.started;
    await verify('spring');
    await page.evaluate(()=>__dn.season(2));
    await verify('autumn');
    season.resume();
    await page.route('**/tiles/base-winter-00.webp',r=>r.abort());
    await page.evaluate(()=>__dn.season(3));
    await page.waitForLoadState('networkidle');
    await verify('autumn');
    await page.locator('#homeBtn').click();
    await page.locator('.depart').click();
    await page.locator('.aim-roll').waitFor();
    assert.ok(await page.locator('#boarding').isHidden());
    assert.deepEqual(errors,[]);
    await page.close();
    console.log('PASS',renderer,'album, first frame, stale and failed season, restart');
  }
} finally { await browser.close(); }
