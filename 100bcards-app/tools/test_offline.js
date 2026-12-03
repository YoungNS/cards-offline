const path = require('path');
const { chromium } = require('playwright');

const file = 'file:///' + path.join(__dirname, '..', 'index.html').replace(/\\/g, '/');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    headless: true,
    args: ['--no-sandbox']
  });
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, offline: true });
  const page = await context.newPage();
  const failed = [];
  page.on('requestfailed', r => failed.push(r.url().slice(0, 120) + ' :: ' + (r.failure() && r.failure().errorText)));
  try {
    await page.goto(file, { waitUntil: 'load', timeout: 60000 });
    await page.waitForTimeout(4000);
    console.log('title:', await page.title());
    console.log('bodyText:', (await page.evaluate(() => document.body.innerText)).slice(0, 500));
    console.log('failedRequests:', failed.length, failed.slice(0, 10));
    await page.screenshot({ path: path.join(__dirname, '..', 'offline-test.png'), fullPage: false });
    console.log('screenshot saved');
  } catch (e) {
    console.error('ERROR:', e.message);
  } finally {
    await browser.close();
  }
})();
