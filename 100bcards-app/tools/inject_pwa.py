"""把离线页面注入 PWA 配置，生成项目根目录的 index.html。"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(ROOT, 'offline', 'index.html')
dst = os.path.join(ROOT, 'index.html')

with open(src, 'r', encoding='utf-8') as f:
    html = f.read()

head_extra = '''<meta name="theme-color" content="#f6f4f0">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="100B Cards">
<link rel="manifest" href="./manifest.webmanifest">
<link rel="icon" href="./icons/icon-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="./icons/icon-192.png">
<style>
#pwaMenuBtn{position:fixed;right:calc(12px + env(safe-area-inset-right));bottom:calc(12px + env(safe-area-inset-bottom));width:42px;height:42px;border-radius:50%;border:1px solid rgba(255,255,255,.3);background:rgba(30,24,60,.78);color:#fff;font-size:19px;line-height:1;z-index:2147483000;box-shadow:0 4px 14px rgba(0,0,0,.22);cursor:pointer;display:none}
#pwaMenu{position:fixed;right:calc(12px + env(safe-area-inset-right));bottom:calc(62px + env(safe-area-inset-bottom));z-index:2147483000;background:rgba(30,24,60,.95);border-radius:14px;padding:8px;display:none;box-shadow:0 8px 24px rgba(0,0,0,.25)}
#pwaMenu button{display:block;width:100%;padding:10px 18px;margin:0;border:0;background:transparent;color:#fff;font-size:14px;white-space:nowrap;border-radius:9px;cursor:pointer}
#pwaMenu button:hover{background:rgba(255,255,255,.12)}
</style>
'''

body_extra = '''<button id="pwaMenuBtn" aria-label="应用菜单">&#8943;</button>
<div id="pwaMenu">
  <button id="pwaFull">全屏显示</button>
  <button id="pwaReload">重新加载</button>
</div>
<script>
(function(){
  var b=document.getElementById('pwaMenuBtn'),m=document.getElementById('pwaMenu');
  b.style.display='block';
  b.addEventListener('click',function(e){e.stopPropagation();m.style.display=m.style.display==='block'?'none':'block';});
  document.addEventListener('click',function(){m.style.display='none';});
  document.getElementById('pwaFull').addEventListener('click',function(){
    var el=document.documentElement;
    if(!document.fullscreenElement&&!document.webkitFullscreenElement){(el.requestFullscreen||el.webkitRequestFullscreen||function(){}).call(el);}
    else{(document.exitFullscreen||document.webkitExitFullscreen||function(){}).call(document);}
  });
  document.getElementById('pwaReload').addEventListener('click',function(){location.reload();});
  if('serviceWorker' in navigator){window.addEventListener('load',function(){navigator.serviceWorker.register('./sw.js').catch(function(){});});}
})();
</script>
'''

assert '</head>' in html and '</body>' in html
html = html.replace('</head>', head_extra + '</head>', 1)
html = html.replace('</body>', body_extra + '</body>', 1)

with open(dst, 'w', encoding='utf-8') as f:
    f.write(html)
print('已生成:', dst, len(html), '字符')
