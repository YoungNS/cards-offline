/**
 * 抓取 100bcards.com 的完整渲染后 HTML，剥离统计/埋点脚本，
 * 生成可离线运行的 index.html。
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.dirname(__dirname);
const OUT = path.join(ROOT, 'offline');
fs.mkdirSync(OUT, { recursive: true });

const TRACKERS = [
  'googletagmanager', 'google-analytics', 'cloudflareinsights',
  '/cdn-cgi/', 'gtag(', 'GA_MEASUREMENT_ID', 'dataLayer'
];

(async () => {
  const browser = await chromium.launch({
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    headless: true,
    args: ['--no-sandbox']
  });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  try {
    await page.goto('https://100bcards.com/', { waitUntil: 'networkidle', timeout: 90000 });
    await page.waitForTimeout(3500);
    let html = await page.evaluate(() => document.documentElement.outerHTML);

    const before = html.length;
    // 移除统计类外部 <script>/<link>
    html = html.replace(/<script\b[^>]*\bsrc\s*=\s*["'][^"']*(?:googletagmanager|google-analytics|cloudflareinsights|\/cdn-cgi\/)[^"']*["'][^>]*>\s*<\/script>/gi, '');
    html = html.replace(/<link\b[^>]*\bhref\s*=\s*["'][^"']*(?:googletagmanager|google-analytics|cloudflareinsights|\/cdn-cgi\/)[^"']*["'][^>]*>/gi, '');
    // 移除内联统计脚本（整段 script 内容包含 gtag/dataLayer 等特征时）
    html = html.replace(/<script\b(?![^>]*\bsrc\s*=)[^>]*>([\s\S]*?)<\/script>/gi, (m, body) => {
      if (TRACKERS.some(t => body.includes(t))) return '';
      return m;
    });

    const finalHtml = '<!DOCTYPE html>\n' + html;
    fs.writeFileSync(path.join(OUT, 'index.html'), finalHtml, 'utf8');

    const remaining = (finalHtml.match(/https?:\/\/[^\s"')]+/g) || []).filter(u =>
      !u.startsWith('https://www.w3.org/')
    );
    console.log('原始大小:', before);
    console.log('保存大小:', finalHtml.length);
    console.log('剩余外部 URL 数量:', remaining.length);
    console.log('剩余外部 URL 示例:', [...new Set(remaining)].slice(0, 20));
    console.log('输出:', path.join(OUT, 'index.html'));
  } catch (e) {
    console.error('ERROR:', e.message);
    process.exitCode = 1;
  } finally {
    await browser.close();
  }
})();
