import nodemailer from 'nodemailer';

// Jede Anfrage geht an diese Adresse. Das App-Passwort steht nur als SMTP_PASS in den Vercel-Umgebungsvariablen.
const TO = 'info@brandschutzkonzepte-rn.de';
// Öffentlicher Supabase-Schlüssel (anon): darf Anfragen nur einfügen, nicht lesen. Damit erscheinen Anfragen im Dashboard.
const SB_URL = 'https://nljozjjggxmislalmuvf.supabase.co';
const SB_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sam96ampnZ3htaXNsYWxtdXZmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTgyMTg1MjYsImV4cCI6MjExMzc5NDUyNn0.f1XFIX-hvgbpdgIu97R41B3o0nPgN8GTqC4GIkOWxTY';
const line = (v, n) => String(v ?? '').replace(/[\r\n\t]+/g, ' ').trim().slice(0, n);

export default async function handler(req, res) {
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).json({ error: 'method' }); }
  let host = null;
  try { host = req.headers.origin ? new URL(req.headers.origin).host : null; } catch { host = ''; }
  if (host !== null && host !== req.headers.host) return res.status(403).json({ error: 'origin' });

  let b;
  try { b = typeof req.body === 'string' ? JSON.parse(req.body) : req.body; } catch { b = null; }
  if (!b || typeof b !== 'object') return res.status(400).json({ error: 'body' });
  if (b.web) return res.status(200).json({ ok: true }); // Honeypot
  const name = line(b.name, 200), mail = line(b.email, 200), text = String(b.text ?? '').trim().slice(0, 8000);
  if (name.length < 2 || !/^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]{2,}$/.test(mail) || !text) return res.status(400).json({ error: 'fields' });
  const saved = fetch(SB_URL + '/rest/v1/anfragen', {
    method: 'POST', headers: { apikey: SB_KEY, Authorization: 'Bearer ' + SB_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
    body: JSON.stringify({ name, email: mail, firma: line(b.firma, 200) || null, ort: line(b.ort, 200) || null, telefon: line(b.telefon, 60) || null, leistung: line(b.leistung, 300) || null, nachricht: text.slice(0, 5000), quelle: line(b.quelle, 60) || 'Webseite' })
  }).then(r => r.ok).catch(e => { console.error('Supabase fehlgeschlagen', e.message); return false; });
  if (!process.env.SMTP_PASS) { if (await saved) return res.status(200).json({ ok: true }); console.error('SMTP_PASS fehlt'); return res.status(503).json({ error: 'config' }); }

  try {
    const t = nodemailer.createTransport({
      host: process.env.SMTP_HOST || 'smtp.gmail.com', port: Number(process.env.SMTP_PORT || 465),
      secure: process.env.SMTP_SECURE !== 'false', auth: { user: process.env.SMTP_USER || TO, pass: process.env.SMTP_PASS },
      connectionTimeout: 8000, socketTimeout: 8000
    });
    await t.sendMail({ from: { name: 'Webseite Brandschutzkonzepte', address: TO }, to: TO, replyTo: { name, address: mail }, subject: b.typ === 'partner' ? `Partneranfrage: ${line(b.firma, 200) || name}` : `Projektanfrage: ${name}`
      , text: text + (/^Ablage: webseite\//m.test(text) ? '\n\nDie Dateien öffnen Sie im Dashboard bei dieser Anfrage: https://brandschutzkonzepte-rn.de/dashboard' : '') });
    await saved;
    return res.status(200).json({ ok: true });
  } catch (e) { console.error('Mailversand fehlgeschlagen', e.code || e.message); if (await saved) return res.status(200).json({ ok: true }); return res.status(502).json({ error: 'send' }); }
}
