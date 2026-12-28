import { ImapFlow } from 'imapflow';
import { bridge } from './cal.js';

// Liefert dem Push-Dienst (Supabase) neue E-Mails (nur Absender und Betreff) und die Termine von heute.
// Zugang nur mit einem Einmal-Code, den der Push-Dienst direkt davor in der Datenbank anlegt.
const ME = 'info@brandschutzkonzepte-rn.de';
const SB_URL = 'https://nljozjjggxmislalmuvf.supabase.co';
const SB_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sam96ampnZ3htaXNsYWxtdXZmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTgyMTg1MjYsImV4cCI6MjExMzc5NDUyNn0.f1XFIX-hvgbpdgIu97R41B3o0nPgN8GTqC4GIkOWxTY';

async function mails(seit, valid) {
  if (!process.env.SMTP_PASS) return null;
  const c = new ImapFlow({ host: 'imap.gmail.com', port: 993, secure: true, auth: { user: process.env.SMTP_USER || ME, pass: process.env.SMTP_PASS }, logger: false, socketTimeout: 15000 });
  await c.connect();
  try {
    const lock = await c.getMailboxLock('INBOX', { readOnly: true });
    try {
      const bis = Number(c.mailbox.uidNext) - 1, v = String(c.mailbox.uidValidity), neu = [];
      if (seit && valid === v && bis > seit) {
        for await (const m of c.fetch(`${seit + 1}:${bis}`, { uid: true, envelope: true, flags: true, threadId: true, headers: ['list-unsubscribe'] }, { uid: true })) {
          const f = (m.envelope?.from || [])[0] || {};
          if (m.uid <= seit || m.flags?.has('\\Seen') || String(f.address || '').toLowerCase() === ME || /list-unsubscribe:/i.test(String(m.headers || ''))) continue;
          neu.push({ id: m.uid, t: String(m.threadId || ''), von: String(f.name || f.address || 'Unbekannt').slice(0, 80), betreff: String(m.envelope?.subject || 'Ohne Betreff').slice(0, 140) });
        }
      }
      return { bis, valid: v, neu: neu.slice(-10) };
    } finally { lock.release(); }
  } finally { await c.logout().catch(() => {}); }
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).json({ error: 'method' }); }
  let b; try { b = typeof req.body === 'string' ? JSON.parse(req.body) : req.body; } catch { b = null; }
  if (!b || !/^[a-f0-9-]{36}$/.test(String(b.code || ''))) return res.status(401).json({ error: 'auth' });
  const ok = await fetch(SB_URL + '/rest/v1/rpc/push_nonce_ok', { method: 'POST', headers: { apikey: SB_KEY, Authorization: 'Bearer ' + SB_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ n: b.code }) })
    .then(async r => r.ok && (await r.json()) === true).catch(() => false);
  if (!ok) return res.status(401).json({ error: 'auth' });
  const day = v => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v);
  const [mail, termine] = await Promise.all([
    b.mail ? mails(Number(b.seit) || 0, String(b.valid || '')).catch(e => { console.error('neu mail', e.code || e.message); return null; }) : null,
    day(b.von) && day(b.bis) ? bridge('list_events', { startTime: b.von + 'T00:00:00', endTime: b.bis + 'T00:00:00', pageSize: 50 })
      .then(p => (p?.events || []).map(e => ({ id: String(e.id || ''), titel: String(e.summary || 'Termin').slice(0, 120), ort: String(e.location || '').slice(0, 120), start: e.start?.dateTime || e.start?.date || '' })))
      .catch(e => { console.error('neu cal', e.code || e.message); return null; }) : null
  ]);
  return res.status(200).json({ mail, termine });
}
