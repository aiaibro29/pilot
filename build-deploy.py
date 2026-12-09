# Собирает PWA для телефона из demo/pilot.html в deploy/
import pathlib, shutil
root = pathlib.Path(__file__).parent
(root / 'deploy').mkdir(exist_ok=True)
for icon in ('icon-180.png', 'icon-512.png'):
    shutil.copy(root / 'app' / icon, root / 'deploy' / icon)
s = (root / 'demo/pilot.html').read_text()
head = """<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Пилот">
<meta name="theme-color" content="#07070f">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="manifest" href="manifest.json">
<title>Пилот</title>"""
s = s.replace('<title>Пилот — демо</title>', head)
s = s.replace('content="width=device-width, initial-scale=1, viewport-fit=cover"', 'content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no"')
s = s.replace('</body>', "<script>if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});</script>\n</body>")
(root / 'deploy/index.html').write_text(s)
(root / 'deploy/manifest.json').write_text('''{
  "name": "Пилот", "short_name": "Пилот", "start_url": "./", "display": "standalone",
  "background_color": "#07070f", "theme_color": "#07070f",
  "icons": [{"src": "icon-180.png", "sizes": "180x180", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]
}''')
(root / 'deploy/sw.js').write_text('''const CACHE = 'pilot-v1';
const FILES = ['./', './index.html', './manifest.json', './icon-180.png', './icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))));
// Свежая версия при наличии сети, кэш — офлайн. Запросы к OpenAI не кэшируем.
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(self.location.origin)) return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(cc => cc.put(e.request, c)); return r; }).catch(() => caches.match(e.request)));
});''')
print('built', len(s))
