import crypto from 'node:crypto';

// Google Kalender von info@ für das Dashboard. Nur angemeldete Team-Mitglieder (Supabase).
// Zugang: Google-Dienstkonto mit domainweiter Delegierung, Schlüssel-JSON in der Vercel-Variable GCAL_SA.
const ME = 'info@brandschutzkonzepte-rn.de';
const TZ = 'Europe/Berlin';
const SB_URL = 'https://nljozjjggxmislalmuvf.supabase.co';
const SB_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sam96ampnZ3htaXNsYWxtdXZmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTgyMTg1MjYsImV4cCI6MjExMzc5NDUyNn0.f1XFIX-hvgbpdgIu97R41B3o0nPgN8GTqC4GIkOWxTY';
const API = 'https://www.googleapis.com/calendar/v3/calendars/' + encodeURIComponent(process.env.GCAL_ID || ME);
const fail = (status, code) => Object.assign(new Error(code), { status, code });

async function teamOk(req) {
  const tok = String(req.headers.authorization || '').replace(/^Bearer\s+/i, '');
  if (!tok || tok.length > 4000) return false;
  try {
    const r = await fetch(SB_URL + '/rest/v1/rpc/is_team', { method: 'POST', headers: { apikey: SB_KEY, Authorization: 'Bearer ' + tok, 'Content-Type': 'application/json' }, body: '{}' });
    return r.ok && (await r.json()) === true;
  } catch { return false; }
}

let tokCache = null;
async function token() {
  if (tokCache && tokCache.exp > Date.now() + 60000) return tokCache.t;
  let sa; try { sa = JSON.parse(process.env.GCAL_SA || ''); } catch { throw fail(503, 'config'); }
  if (!sa.client_email || !sa.private_key) throw fail(503, 'config');
  const now = Math.floor(Date.now() / 1000), b = o => Buffer.from(JSON.stringify(o)).toString('base64url');
  const body = b({ alg: 'RS256', typ: 'JWT' }) + '.' + b({ iss: sa.client_email, sub: process.env.GCAL_USER || ME, scope: 'https://www.googleapis.com/auth/calendar', aud: 'https://oauth2.googleapis.com/token', iat: now, exp: now + 3600 });
  const jwt = body + '.' + crypto.createSign('RSA-SHA256').update(body).sign(sa.private_key, 'base64url');
  const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer', assertion: jwt }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) { console.error('cal token', j.error, j.error_description); throw fail(502, 'google_auth'); }
  tokCache = { t: j.access_token, exp: Date.now() + (j.expires_in || 3600) * 1000 };
  return tokCache.t;
}

async function g(path, opt = {}) {
  const r = await fetch(API + path, { ...opt, headers: { Authorization: 'Bearer ' + (await token()), 'Content-Type': 'application/json', ...(opt.headers || {}) } });
  if (r.status === 204) return {};
  const j = await r.json().catch(() => ({}));
  if (!r.ok) { console.error('cal api', r.status, j.error && j.error.message); throw fail(r.status === 404 ? 404 : 502, 'google'); }
  return j;
}

// "2026-12-26T10:00:00" (Berliner Ortszeit) -> RFC3339 mit Versatz
const offset = local => {
  const d = new Date(local + 'Z'), p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: TZ, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(d).map(x => [x.type, x.value]));
  const m = Math.round((Date.UTC(+p.year, p.month - 1, +p.day, +p.hour, +p.minute, +p.second) - d.getTime()) / 60000), s = m < 0 ? '-' : '+', a = Math.abs(m);
  return local + s + String(Math.floor(a / 60)).padStart(2, '0') + ':' + String(a % 60).padStart(2, '0');
};
const okLocal = v => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/.test(v);
const full = v => (v.length === 16 ? v + ':00' : v);
const mails = a => (Array.isArray(a) ? a : []).map(x => String(x && x.email || '').trim()).filter(x => /^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]{2,}$/.test(x)).slice(0, 50).map(email => ({ email }));
const eventId = v => { const s = String(v || ''); if (!/^[A-Za-z0-9_@.-]{1,1024}$/.test(s)) throw fail(400, 'id'); return encodeURIComponent(s); };

function times(a, ev, existing) {
  if (!okLocal(a.startTime) || !okLocal(a.endTime)) return;
  const allDay = a.allDay === true || (a.allDay === undefined && existing && existing.start && existing.start.date);
  if (allDay) { ev.start = { date: a.startTime.slice(0, 10) }; ev.end = { date: a.endTime.slice(0, 10) }; }
  else { ev.start = { dateTime: full(a.startTime), timeZone: TZ }; ev.end = { dateTime: full(a.endTime), timeZone: TZ }; }
}
const fields = (a, ev) => {
  for (const k of ['summary', 'location', 'description']) if (typeof a[k] === 'string') ev[k] = a[k].slice(0, k === 'description' ? 8000 : 500);
  if (typeof a.colorId === 'string' && /^\d{1,2}$/.test(a.colorId)) ev.colorId = a.colorId;
};
const send = a => (a.notificationLevel === 'ALL' ? 'all' : 'none');

async function list(a) {
  if (!okLocal(a.startTime) || !okLocal(a.endTime)) throw fail(400, 'time');
  const q = new URLSearchParams({ timeMin: offset(full(a.startTime)), timeMax: offset(full(a.endTime)), singleEvents: 'true', orderBy: 'startTime', maxResults: String(Math.min(250, +a.pageSize || 100)), timeZone: TZ });
  const j = await g('/events?' + q);
  return { events: j.items || [] };
}
async function create(a) {
  const ev = {}; fields(a, ev); times(a, ev);
  if (!ev.start) throw fail(400, 'time');
  const at = mails(a.attendees); if (at.length) ev.attendees = at;
  let qs = '?sendUpdates=' + send(a);
  if (a.addGoogleMeetUrl) { ev.conferenceData = { createRequest: { requestId: crypto.randomUUID(), conferenceSolutionKey: { type: 'hangoutsMeet' } } }; qs += '&conferenceDataVersion=1'; }
  return g('/events' + qs, { method: 'POST', body: JSON.stringify(ev) });
}
async function update(a) {
  const id = eventId(a.eventId), old = await g('/events/' + id);
  const ev = {}; fields(a, ev); times(a, ev, old);
  const add = mails(a.addedAttendees);
  if (add.length) { const have = new Set((old.attendees || []).map(x => String(x.email).toLowerCase())); ev.attendees = [...(old.attendees || []), ...add.filter(x => !have.has(x.email.toLowerCase()))]; }
  return g('/events/' + id + '?sendUpdates=' + send(a), { method: 'PATCH', body: JSON.stringify(ev) });
}
async function remove(a) {
  await g('/events/' + eventId(a.eventId) + '?sendUpdates=' + send(a), { method: 'DELETE' });
  return { ok: true };
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).json({ error: 'method' }); }
  if (!(await teamOk(req))) return res.status(401).json({ error: 'auth' });
  let b; try { b = typeof req.body === 'string' ? JSON.parse(req.body) : req.body; } catch { b = null; }
  if (!b || typeof b !== 'object') return res.status(400).json({ error: 'body' });
  const a = b.args && typeof b.args === 'object' ? b.args : {};
  try {
    const fn = { list_events: list, create_event: create, update_event: update, delete_event: remove }[b.tool];
    if (!fn) return res.status(400).json({ error: 'tool' });
    return res.status(200).json({ payload: await fn(a) });
  } catch (e) {
    if (!e.status) console.error('cal', b.tool, e.message);
    return res.status(e.status || 500).json({ error: e.code || 'cal' });
  }
}
