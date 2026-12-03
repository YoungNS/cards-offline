const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    headless: true,
    args: ['--no-sandbox']
  });
  const page = await browser.newPage();
  const resources = [];
  page.on('response', res => {
    const u = res.url();
    if (u === 'https://100bcards.com/') return;
    resources.push({ url: u, status: res.status(), type: res.request().resourceType() });
  });
  try {
    await page.goto('https://100bcards.com/', { waitUntil: 'networkidle', timeout: 90000 });
    await page.waitForTimeout(3000);
    const dom = await page.evaluate(() => {
      const out = [];
      document.querySelectorAll('script[src],link[href],img[src],source[src],video[src],audio[src]').forEach(el => {
        const v = el.getAttribute('src') || el.getAttribute('href');
        if (v) out.push({ tag: el.tagName, attr: v });
      });
      return out;
    });
    console.log('=== NETWORK RESOURCES ===');
    resources.forEach(r => console.log(r.status, r.type, r.url));
    console.log('=== DOM ASSETS ===');
    dom.forEach(r => console.log(r.tag, r.attr.slice(0, 200)));
    console.log('=== COUNTS ===', resources.length, dom.length);
  } catch (e) {
    console.error('ERROR:', e.message);
  } finally {
    await browser.close();
  }
})();
