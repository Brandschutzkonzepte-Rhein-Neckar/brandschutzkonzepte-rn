import { ImapFlow } from 'imapflow';
import { simpleParser } from 'mailparser';
import nodemailer from 'nodemailer';

// Postfach info@ für das Dashboard. Nur angemeldete Team-Mitglieder (Supabase) dürfen es benutzen.
// Zugang: dasselbe Google-App-Passwort wie für das Kontaktformular (SMTP_PASS in Vercel).
const ME = 'info@brandschutzkonzepte-rn.de';
const SB_URL = 'https://nljozjjggxmislalmuvf.supabase.co';
const SB_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sam96ampnZ3htaXNsYWxtdXZmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTgyMTg1MjYsImV4cCI6MjExMzc5NDUyNn0.f1XFIX-hvgbpdgIu97R41B3o0nPgN8GTqC4GIkOWxTY';

const user = () => process.env.SMTP_USER || ME;
const mailRx = /^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]{2,}$/;
const addrs = v => (Array.isArray(v) ? v : []).map(x => String(x || '').trim()).filter(x => mailRx.test(x)).slice(0, 50);
const flat = a => (a ? (Array.isArray(a) ? a : [a]).flatMap(x => x.value || []) : []);
const thrUrl = t => { try { return 'https://mail.google.com/mail/u/0/#all/' + BigInt(t).toString(16); } catch { return ''; } };

async function teamOk(req) {
  const tok = String(req.headers.authorization || '').replace(/^Bearer\s+/i, '');
  if (!tok || tok.length > 4000) return false;
  try {
    const r = await fetch(SB_URL + '/rest/v1/rpc/is_team', { method: 'POST', headers: { apikey: SB_KEY, Authorization: 'Bearer ' + tok, 'Content-Type': 'application/json' }, body: '{}' });
    return r.ok && (await r.json()) === true;
  } catch { return false; }
}

async function withImap(fn) {
  const c = new ImapFlow({ host: 'imap.gmail.com', port: 993, secure: true, auth: { user: user(), pass: process.env.SMTP_PASS }, logger: false, socketTimeout: 20000 });
  await c.connect();
  try {
    const all = (await c.list()).find(b => b.specialUse === '\\All');
    const lock = await c.getMailboxLock(all ? all.path : 'INBOX');
    try { return await fn(c); } finally { lock.release(); }
  } finally { await c.logout().catch(() => {}); }
}

const msgMeta = (m, p) => {
  const from = flat(p?.from)[0] || (m.envelope?.from || [])[0] || {};
  const to = p ? flat(p.to) : (m.envelope?.to || []);
  const cc = p ? flat(p.cc) : (m.envelope?.cc || []);
  const names = [from, ...to, ...cc].filter(a => a && a.address).map(a => ({ emailAddress: a.address, displayName: a.name || '' }));
  return {
    id: String(m.uid), subject: (p?.subject ?? m.envelope?.subject) || '', sender: from.address || '',
    toRecipients: to.map(a => a.address).filter(Boolean), ccRecipients: cc.map(a => a.address).filter(Boolean),
    date: (p?.date || m.internalDate || m.envelope?.date || new Date()).toISOString(), addressDisplayNames: names,
    labelIds: m.flags && !m.flags.has('\\Seen') ? ['UNREAD'] : []
  };
};
const snip = p => String(p?.text || '').replace(/\s+/g, ' ').trim().slice(0, 160);

async function search(q) {
  return withImap(async c => {
    let uids = (await c.search(q ? { gmraw: q } : { all: true }, { uid: true })) || [];
    uids = uids.slice(-150);
    if (!uids.length) return { threads: [] };
    const rows = [];
    for await (const m of c.fetch(uids, { uid: true, envelope: true, flags: true, internalDate: true, threadId: true, source: { start: 0, maxLength: 6000 } }, { uid: true })) {
      let p = null; try { p = await simpleParser(m.source); } catch {}
      rows.push({ m, p });
    }
    const th = new Map();
    for (const r of rows.sort((a, b) => b.m.internalDate - a.m.internalDate)) {
      const k = String(r.m.threadId || r.m.uid);
      if (!th.has(k)) th.set(k, { id: k, messageCount: 0, messages: [{ ...msgMeta(r.m, r.p), snippet: snip(r.p) }] });
      th.get(k).messageCount++;
    }
    return { threads: [...th.values()].slice(0, 40) };
  });
}

async function thread(id) {
  if (!/^\d{1,25}$/.test(id)) throw Object.assign(new Error('id'), { status: 400 });
  return withImap(async c => {
    let uids = (await c.search({ threadId: id }, { uid: true })) || [];
    if (!uids.length) uids = (await c.search({ uid: id }, { uid: true })) || [];
    const out = [];
    for await (const m of c.fetch(uids.slice(-30), { uid: true, flags: true, internalDate: true, envelope: true, source: true }, { uid: true })) {
      let p = null; try { p = await simpleParser(m.source); } catch {}
      out.push({ ...msgMeta(m, p), snippet: snip(p), plaintextBody: String(p?.text || '').slice(0, 60000), attachments: (p?.attachments || []).filter(a => a.contentDisposition !== 'inline').map(a => ({ filename: a.filename || 'Anhang' })) });
    }
    if (uids.length) await c.messageFlagsAdd(uids, ['\\Seen'], { uid: true }).catch(() => {});
    out.sort((a, b) => new Date(a.date) - new Date(b.date));
    return { id, messages: out, viewUrl: thrUrl(id) };
  });
}

async function original(uid) {
  if (!/^\d{1,12}$/.test(uid)) throw Object.assign(new Error('id'), { status: 400 });
  return withImap(async c => {
    const m = await c.fetchOne(uid, { source: true }, { uid: true });
    if (!m) throw Object.assign(new Error('nf'), { status: 404 });
    return simpleParser(m.source);
  });
}

const atts = a => (Array.isArray(a) ? a : []).slice(0, 10).map(x => ({ filename: String(x.filename || 'Anhang').slice(0, 200), contentType: String(x.mimeType || 'application/octet-stream').slice(0, 100), content: Buffer.from(String(x.content || ''), 'base64'), ...(x.cid ? { cid: String(x.cid).slice(0, 100) } : {}) }));
const transport = () => nodemailer.createTransport({ host: 'smtp.gmail.com', port: 465, secure: true, auth: { user: user(), pass: process.env.SMTP_PASS }, connectionTimeout: 10000, socketTimeout: 20000 });
const FROM = { name: 'Brandschutzkonzepte Rhein-Neckar', address: ME };
const reSub = (s, pre) => (new RegExp('^' + pre + ':', 'i').test(s || '') ? s : pre + ': ' + (s || ''));

async function send(a) {
  const to = addrs(a.to), cc = addrs(a.cc);
  if (!to.length) throw Object.assign(new Error('to'), { status: 400 });
  await transport().sendMail({ from: FROM, to, cc, subject: String(a.subject || '').slice(0, 300), text: String(a.body || ''), html: a.htmlBody ? String(a.htmlBody) : undefined, attachments: atts(a.attachments) });
  return { ok: true };
}

async function reply(a) {
  const o = await original(String(a.messageId || ''));
  const from = flat(o.replyTo).length ? flat(o.replyTo) : flat(o.from);
  let to = from.map(x => x.address), cc = [];
  if (a.replyAll) { cc = [...flat(o.to), ...flat(o.cc)].map(x => x.address); }
  const self = x => x && x.toLowerCase() !== ME;
  to = [...new Set(to.filter(self))]; cc = [...new Set(cc.filter(x => self(x) && !to.includes(x)))];
  if (!to.length) to = flat(o.to).map(x => x.address).filter(self);
  const refs = [].concat(o.references || [], o.messageId || []).filter(Boolean);
  await transport().sendMail({ from: FROM, to, cc, subject: reSub(o.subject, 'Re'), inReplyTo: o.messageId, references: refs, text: String(a.body || ''), html: a.htmlBody ? String(a.htmlBody) : undefined, attachments: atts(a.attachments) });
  return { ok: true };
}

async function forward(a) {
  const to = addrs(a.to);
  if (!to.length) throw Object.assign(new Error('to'), { status: 400 });
  const o = await original(String(a.messageId || ''));
  const head = `\n\n---------- Weitergeleitete Nachricht ----------\nVon: ${o.from?.text || ''}\nDatum: ${o.date ? o.date.toLocaleString('de-DE') : ''}\nBetreff: ${o.subject || ''}\nAn: ${o.to?.text || ''}\n\n`;
  const text = String(a.forwardText || '') + head + (o.text || '');
  const html = a.htmlBody ? String(a.htmlBody) + '<br><br>' + (o.html || ('<pre>' + (o.text || '').replace(/[<>&]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;' }[c])) + '</pre>')) : undefined;
  const orig = (o.attachments || []).slice(0, 15).map(x => ({ filename: x.filename, content: x.content, contentType: x.contentType, cid: x.cid }));
  await transport().sendMail({ from: FROM, to, subject: reSub(o.subject, 'WG'), text, html, attachments: [...orig, ...atts(a.attachments)] });
  return { ok: true };
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).json({ error: 'method' }); }
  if (!(await teamOk(req))) return res.status(401).json({ error: 'auth' });
  if (!process.env.SMTP_PASS) return res.status(503).json({ error: 'config' });
  let b; try { b = typeof req.body === 'string' ? JSON.parse(req.body) : req.body; } catch { b = null; }
  if (!b || typeof b !== 'object') return res.status(400).json({ error: 'body' });
  const a = b.args && typeof b.args === 'object' ? b.args : {};
  try {
    let out;
    switch (b.tool) {
      case 'search_threads': out = await search(String(a.query || '').slice(0, 500)); break;
      case 'get_thread': out = await thread(String(a.threadId || '')); break;
      case 'send_message': out = await send(a); break;
      case 'reply': out = await reply(a); break;
      case 'forward': out = await forward(a); break;
      default: return res.status(400).json({ error: 'tool' });
    }
    return res.status(200).json({ payload: out });
  } catch (e) {
    console.error('mail', b.tool, e.code || e.responseText || e.message);
    const auth = e.authenticationFailed || /auth/i.test(String(e.responseText || e.response || ''));
    return res.status(e.status || (auth ? 502 : 500)).json({ error: auth ? 'mail_auth' : 'mail' });
  }
}
