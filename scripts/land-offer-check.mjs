// Exercise actual touch targets and a turn transition without joining a shared room.
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
const base = process.argv[2] || 'http://localhost:4181/dongne/';

async function test(pack, option, width, height, cash, tile = 3) {
  const page = await browser.newPage({ viewport: { width, height }, hasTouch: true, serviceWorkers: 'block' });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.setDefaultTimeout(30000);
  try {
    await page.goto(base + '?pack=' + pack + '&mode=direct&speed=4&seed=7&render=tablet&quality=full&res=fast');
    await page.waitForSelector('.aim-roll');
    await page.evaluate(({ cash, tile }) => {
      const s = __dn.state();
      if (cash) s.players[0].cash = cash;
      s.forced = [[1, tile - 1]];
    }, { cash, tile });
    await page.locator('.aim-roll').tap();
    const panel = page.locator('#act');
    const choice = panel.locator('button[data-a*="' + option + '"]');
    await choice.waitFor();
    if (tile === 3) {
      const cards = panel.locator('.lot-card');
      assert.equal(await cards.count(), 2);
      assert.match(await cards.first().innerText(), /땅만 사기/);
      assert.match(await cards.last().innerText(), /땅\+한옥 사기/);
      if (cash === 170000) {
        assert.equal(await cards.last().isDisabled(), true);
        assert.match(await cards.last().innerText(), /1만 원 부족/);
      }
      const sizes = [[width,height]];
      if (option === 'house') sizes.push([1024,600],[844,390],[667,375],[320,568],[390,844],[768,1024],[1920,1080],[width,height]);
      for (const [w,h] of sizes) {
        await page.setViewportSize({width:w,height:h});
        await page.waitForTimeout(220);
        const ok = await panel.evaluate(el => {
          const [a,b] = el.querySelectorAll('.lot-card');
          const rect = node => node.getBoundingClientRect();
          const visible = node => {
            const {left,top,right,bottom} = rect(node);
            return left >= 0 && top >= 0 && right <= innerWidth && bottom <= innerHeight &&
              [top+4,bottom-4].every(y => node.contains(document.elementFromPoint((left+right)/2,y)));
          };
          return rect(a).top === rect(b).top && Math.abs(rect(a).width - rect(b).width) <= 1 &&
            [...el.querySelectorAll('button')].every(visible) &&
            [...el.querySelectorAll('.lot-row')].every(x => x.scrollWidth <= x.clientWidth);
        });
        assert.ok(ok, '구매 단추 가림 ' + w + 'x' + h);
      }
    } else {
      assert.equal(await panel.locator('.lot-card').count(), 0);
      assert.match(await choice.innerText(), /명소 사기/);
    }
    const expected = await page.evaluate(({tile,option}) => {
      const s = __dn.state();
      return s.players[0].cash - (option === 'skip' ? 0 :
        option === 'house' ? DN.E.houseCost(s,tile) : DN.E.buyCost(s,tile));
    }, {tile,option});
    await choice.tap();
    // A double on tile 2 grants another human roll instead of advancing to an AI.
    if (tile === 2) await page.waitForSelector('#act button[data-a*="roll"]:enabled');
    else await page.waitForFunction(() => __dn.state().seq >= 3);
    const result = await page.evaluate(tile => {
      const s = __dn.state();
      return { cash:s.players[0].cash, owner:s.owners[tile] };
    }, tile);
    assert.equal(result.cash,expected);
    assert.deepEqual(result.owner,option === 'skip' ? null : {owner:0,level:option === 'house' ? 1 : 0});
    assert.deepEqual(errors,[]);
    console.log('PASS',pack,tile,option,width,height);
  } finally { await page.close(); }
}
try {
  await test('seoul','house',1366,768);
  await test('dangjin','land',390,844,170000);
  await test('dangjin','skip',1024,600);
  await test('dangjin','land',960,600,undefined,2);
} finally { await browser.close(); }
