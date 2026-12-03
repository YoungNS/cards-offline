const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    headless: true,
    args: ['--no-sandbox']
  });
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();
  try {
    await page.goto('http://127.0.0.1:8099/', { waitUntil: 'load', timeout: 90000 });
    await page.waitForFunction(() => navigator.serviceWorker && navigator.serviceWorker.controller, null, { timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(3000);
    const cache = await page.evaluate(async () => {
      const keys = await caches.keys();
      const c = await caches.open(keys[0]);
      return { keys, entries: (await c.keys()).map(r => r.url) };
    });
    console.log('cacheKeys:', cache.keys);
    console.log('cachedEntries:', cache.entries.length);

    await context.setOffline(true);
    await page.reload({ waitUntil: 'load', timeout: 90000 });
    await page.waitForTimeout(3000);
    console.log('offlineTitle:', await page.title());
    console.log('offlineBody:', (await page.evaluate(() => document.body.innerText)).slice(0, 200).replace(/\n/g, ' | '));
    console.log('OK: service worker 离线回退成功');
  } catch (e) {
    console.error('ERROR:', e.message);
    process.exitCode = 1;
  } finally {
    await browser.close();
  }
})();
