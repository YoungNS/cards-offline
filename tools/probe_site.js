const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    headless: true,
    args: ['--no-sandbox']
  });
  const page = await browser.newPage();
  try {
    const res = await page.goto('https://100bcards.com/', { waitUntil: 'domcontentloaded', timeout: 45000 });
    console.log('status:', res && res.status());
    console.log('url:', page.url());
    console.log('title:', await page.title());
    const html = await page.evaluate(() => document.documentElement.outerHTML);
    console.log('htmlLength:', html.length);
    console.log('htmlHead:', html.slice(0, 1200));
  } catch (e) {
    console.error('ERROR:', e.message);
  } finally {
    await browser.close();
  }
})();
