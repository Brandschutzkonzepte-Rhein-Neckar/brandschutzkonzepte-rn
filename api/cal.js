// Google Kalender von info@ für das Dashboard. Nur angemeldete Team-Mitglieder (Supabase).
// Zugang: Apps Script im Konto info@ (Vorlage: tools/kalender-apps-script.gs).
const ME = 'info@brandschutzkonzepte-rn.de';
const SB_URL = 'https://nljozjjggxmislalmuvf.supabase.co';
const SB_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sam96ampnZ3htaXNsYWxtdXZmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTgyMTg1MjYsImV4cCI6MjExMzc5NDUyNn0.f1XFIX-hvgbpdgIu97R41B3o0nPgN8GTqC4GIkOWxTY';
const fail = (status, code) => Object.assign(new Error(code), { status, code });

async function teamOk(req) {
  const tok = String(req.headers.authorization || '').replace(/^Bearer\s+/i, '');
  if (!tok || tok.length > 4000) return false;
  try {
    const r = await fetch(SB_URL + '/rest/v1/rpc/is_team', { method: 'POST', headers: { apikey: SB_KEY, Authorization: 'Bearer ' + tok, 'Content-Type': 'application/json' }, body: '{}' });
    return r.ok && (await r.json()) === true;
  } catch { return false; }
}

const okLocal = v => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/.test(v);
const TOOLS = new Set(['list_events', 'create_event', 'update_event', 'delete_event']);

// Leitet an das Apps Script im Konto info@ weiter (Web-App-Adresse in GCAL_URL, Schlüssel in GCAL_SECRET).
export async function bridge(tool, a) {
  const url = String(process.env.GCAL_URL || '').trim(), raw = String(process.env.GCAL_SECRET || '').trim(), secret = (raw.match(/[a-f0-9]{64}/i) || [raw])[0];
  if (!url || !secret || !/^https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec$/.test(url)) throw fail(503, 'config');
  if (tool === 'list_events' && (!okLocal(a.startTime) || !okLocal(a.endTime))) throw fail(400, 'time');
  if (tool !== 'list_events' && tool !== 'create_event' && !/^[A-Za-z0-9_@.-]{1,1024}$/.test(String(a.eventId || ''))) throw fail(400, 'id');
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify({ secret, tool, args: a }), redirect: 'follow' });
  const j = await r.json().catch(() => null);
  if (!j) { console.error('cal bridge', r.status, r.url.slice(0, 60)); throw fail(502, 'bridge_' + r.status); }
  if (j.error === 'auth') { console.error('cal: Schlüssel passt nicht'); throw fail(503, 'secret'); }
  if (j.error) { console.error('cal', tool, j.error, j.message); throw fail(502, 'google'); }
  return j.payload;
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method === 'GET' && req.query && req.query.check === '1') { // Verbindungstest ohne Termindaten
    try { const now = new Date(), d = now.toISOString().slice(0, 10); await bridge('list_events', { startTime: d + 'T00:00:00', endTime: d + 'T00:01:00', pageSize: 1 }); return res.status(200).json({ bridge: 'ok' }); }
    catch (e) { return res.status(200).json({ bridge: e.code || 'fehler' }); }
  }
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).json({ error: 'method' }); }
  if (!(await teamOk(req))) return res.status(401).json({ error: 'auth' });
  let b; try { b = typeof req.body === 'string' ? JSON.parse(req.body) : req.body; } catch { b = null; }
  if (!b || typeof b !== 'object') return res.status(400).json({ error: 'body' });
  const a = b.args && typeof b.args === 'object' ? b.args : {};
  try {
    if (!TOOLS.has(b.tool)) return res.status(400).json({ error: 'tool' });
    console.log('cal', b.tool);
    return res.status(200).json({ payload: await bridge(b.tool, a) });
  } catch (e) {
    if (!e.status) console.error('cal', b.tool, e.message);
    return res.status(e.status || 500).json({ error: e.code || 'cal' });
  }
}
