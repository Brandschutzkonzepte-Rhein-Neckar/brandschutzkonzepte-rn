// Push-Benachrichtigungen für das interne Dashboard. Speichert keine Seiten oder Daten zwischen.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('push', e => {
  let d = {}; try { d = e.data.json(); } catch {}
  e.waitUntil((async () => {
    await self.registration.showNotification(d.title || 'Brandschutzkonzepte', { body: d.body || '', tag: d.tag || undefined, icon: '/dashboard/icon-weiss-192.png', data: { v: d.v || 'start', m: d.m || '' } });
    try { await self.navigator.setAppBadge((await self.registration.getNotifications()).length || 1); } catch {}
  })());
});
self.addEventListener('notificationclick', e => {
  e.notification.close(); const v = /^[a-z]{2,6}$/.test(e.notification.data?.v) ? e.notification.data.v : 'start';
  const m = /^\d{1,25}$/.test(e.notification.data?.m) ? e.notification.data.m : '';
  e.waitUntil((async () => {
    const w = (await self.clients.matchAll({ type: 'window', includeUncontrolled: true })).find(c => new URL(c.url).pathname.startsWith('/dashboard'));
    if (w) { w.postMessage({ pushGo: v, m }); return w.focus(); }
    return self.clients.openWindow('/dashboard?v=' + v + (m ? '&m=' + m : ''));
  })());
});
