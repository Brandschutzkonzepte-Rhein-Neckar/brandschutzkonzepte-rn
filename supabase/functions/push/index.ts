// Push-Benachrichtigungen für das interne Dashboard.
// Aufrufe: vom Dashboard (angemeldetes Team) oder von der Datenbank (x-push-secret).
import webpush from 'npm:web-push@3.6.7';

const URL_ = Deno.env.get('SUPABASE_URL')!, SR = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, ANON = Deno.env.get('SUPABASE_ANON_KEY')!;
const SITE = 'https://brandschutzkonzepte-rn.de';
const TYPEN = ['anfrage', 'mail', 'aufgabe', 'termin', 'morgen'];
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
const out = (o: unknown, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...CORS, 'Content-Type': 'application/json' } });

async function db(path: string, init: any = {}) {
  const r = await fetch(URL_ + '/rest/v1/' + path, { ...init, headers: { apikey: SR, Authorization: 'Bearer ' + SR, 'Content-Type': 'application/json', ...(init.headers || {}) } });
  if (!r.ok) throw new Error('db ' + r.status + ' ' + (await r.text()).slice(0, 200));
  const t = await r.text(); return t ? JSON.parse(t) : null;
}
const cfg = async () => Object.fromEntries((await db('push_cfg?select=k,v')).map((x: any) => [x.k, x.v]));
const setCfg = (o: Record<string, string>) => db('push_cfg?on_conflict=k', { method: 'POST', headers: { Prefer: 'resolution=merge-duplicates,return=minimal' }, body: JSON.stringify(Object.entries(o).map(([k, v]) => ({ k, v }))) });
// true, wenn dieser Schlüssel zum ersten Mal vorkommt
const erst = async (k: string) => (await db('push_sent?on_conflict=k', { method: 'POST', headers: { Prefer: 'resolution=ignore-duplicates,return=representation' }, body: JSON.stringify([{ k: k.slice(0, 400) }]) }) || []).length > 0;

async function vapid() {
  let c = await cfg();
  if (!c.vapid) {
    await db('push_cfg?on_conflict=k', { method: 'POST', headers: { Prefer: 'resolution=ignore-duplicates,return=minimal' }, body: JSON.stringify([{ k: 'vapid', v: JSON.stringify(webpush.generateVAPIDKeys()) }]) });
    c = await cfg();
  }
  return JSON.parse(c.vapid) as { publicKey: string; privateKey: string };
}

type Abo = { id: string; endpoint: string; p256dh: string; auth: string; person: string; typen: string[]; dev: string };
type Msg = { title: string; body: string; v: string; tag?: string; m?: string };
async function send(abos: Abo[], msg: Msg) {
  if (!abos.length) return 0;
  const k = await vapid(); let n = 0;
  await Promise.all(abos.map(async a => {
    try {
      const d = webpush.generateRequestDetails({ endpoint: a.endpoint, keys: { p256dh: a.p256dh, auth: a.auth } }, JSON.stringify(msg),
        { TTL: 43200, urgency: 'high', vapidDetails: { subject: 'mailto:info@brandschutzkonzepte-rn.de', publicKey: k.publicKey, privateKey: k.privateKey } });
      const h = { ...d.headers } as Record<string, string>; delete h['Content-Length'];
      const r = await fetch(d.endpoint, { method: 'POST', headers: h, body: d.body, signal: AbortSignal.timeout(10000) });
      if (r.ok) { n++; await db('push_abo?id=eq.' + a.id, { method: 'PATCH', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ last_ok: new Date().toISOString() }) }); }
      else if (r.status === 404 || r.status === 410) await db('push_abo?id=eq.' + a.id, { method: 'DELETE' });
      else console.error('push', r.status, new URL(a.endpoint).host, (await r.text()).slice(0, 200));
    } catch (e) { console.error('push', (e as Error).message); }
  }));
  return n;
}
const abos = async (typ: string): Promise<Abo[]> => (await db('push_abo?select=*')).filter((a: Abo) => a.typen.includes(typ));

const berlin = (d = new Date()) => {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(d).map(x => [x.type, x.value]));
  return { tag: `${p.year}-${p.month}-${p.day}`, h: +p.hour, m: +p.minute };
};
const plus = (t: string, n: number) => { const d = new Date(t + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const de = (t: string) => t.slice(8, 10) + '.' + t.slice(5, 7) + '.';
const zahl = (n: number, e: string, m: string) => n === 1 ? '1 ' + e : n + ' ' + m;

async function tick() {
  const alle: Abo[] = await db('push_abo?select=*'); if (!alle.length) return;
  const c = await cfg(), now = new Date(), b = berlin(now), will = (t: string) => alle.filter(a => a.typen.includes(t));
  const wt = new Date(b.tag + 'T12:00:00Z').getUTCDay(), frueh = b.h === 8 && wt > 0 && wt < 6 && will('morgen').length > 0 && c.morgen !== b.tag;
  const mail = will('mail').length > 0, kal = frueh || (will('termin').length > 0 && b.m % 15 < 3);
  if (!mail && !kal) return;
  const code = crypto.randomUUID(); await erst('nonce:' + code);
  const pause = !c.mail_at || now.getTime() - Date.parse(c.mail_at) > 45 * 60000; // nach einer Pause nicht alles nachholen
  const r = await fetch(SITE + '/api/neu', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(45000),
    body: JSON.stringify({ code, mail, seit: pause ? 0 : Number(c.mail_uid) || 0, valid: c.mail_valid || '', ...(kal ? { von: b.tag, bis: plus(b.tag, 2) } : {}) }) });
  if (!r.ok) { console.error('neu', r.status); return; }
  const n = await r.json();
  if (n.mail) {
    await setCfg({ mail_uid: String(n.mail.bis), mail_valid: n.mail.valid, mail_at: now.toISOString() });
    const M = []; for (const m of n.mail.neu) if (await erst('mail:' + n.mail.valid + ':' + m.id)) M.push(m);
    if (M.length > 3) await send(will('mail'), { title: M.length + ' neue E-Mails', body: M.map((m: any) => m.von).join(', ').slice(0, 180), v: 'mail', tag: 'mail' });
    else for (const m of M) await send(will('mail'), { title: 'E-Mail von ' + m.von, body: m.betreff, v: 'mail', m: m.t, tag: 'mail' + m.id });
  }
  const T = (n.termine || []) as { id: string; titel: string; ort: string; start: string }[];
  for (const t of T) {
    if (t.start.length < 16) continue; const in_ = (Date.parse(t.start) - now.getTime()) / 60000;
    if (in_ > 0 && in_ <= 70 && await erst('termin:' + t.id + ':' + t.start)) await send(will('termin'), { title: 'Um ' + t.start.slice(11, 16) + ' Uhr: ' + t.titel, body: t.ort || 'Termin in Kürze', v: 'cal', tag: 'termin' });
  }
  if (frueh && await erst('morgen:' + b.tag)) {
    await setCfg({ morgen: b.tag });
    const D = await db('docs?col=in.(aufgaben,leads,team)&select=col,id,data');
    const adm = new Set(D.filter((x: any) => x.col === 'team' && x.data.rolle === 'Admin').map((x: any) => x.id));
    const heute = T.filter(t => t.start.slice(0, 10) === b.tag).length;
    for (const a of will('morgen')) {
      const mein = (z: string) => a.person === 'alle' || !z || adm.has(z) || z === a.person;
      const au = D.filter((x: any) => x.col === 'aufgaben' && x.data.status !== 'erledigt' && x.data.frist && x.data.frist <= b.tag && mein(x.data.zu)).length;
      const le = D.filter((x: any) => x.col === 'leads' && !['won', 'lost'].includes(x.data.st) && x.data.nx?.d && x.data.nx.d <= b.tag && mein(x.data.zu)).length;
      const s = [heute && zahl(heute, 'Termin', 'Termine'), au && zahl(au, 'Aufgabe fällig', 'Aufgaben fällig'), le && zahl(le, 'Lead dran', 'Leads dran')].filter(Boolean);
      if (s.length) await send([a], { title: 'Heute steht an', body: s.join(' · '), v: 'start', tag: 'morgen' });
    }
  }
}

async function event(ev: string, d: any) {
  if (ev === 'check') return { key: (await vapid()).publicKey.length };
  if (ev === 'anfrage') { if (await erst('anfrage:' + d.id)) await send(await abos('anfrage'), { title: 'Neue Anfrage über die Webseite', body: [d.firma || d.name, d.leistung].filter(Boolean).join(' · ').slice(0, 180), v: 'pipe', tag: 'anfrage' + d.id }); }
  else if (ev === 'zu') {
    const p = (await db('docs?col=eq.team&id=eq.' + encodeURIComponent(d.zu) + '&select=data'))[0], alle = !p || p.data.rolle === 'Admin';
    const A = (await abos('aufgabe')).filter(a => a.dev !== d.dev && (alle || a.person === 'alle' || a.person === d.zu)), auf = d.col === 'aufgaben';
    await send(A, { title: auf ? 'Neue Aufgabe' + (alle ? '' : ' für ' + String(p.data.name).split(' ')[0]) : 'Neuer Lead für dich', body: [String(d.titel || '').slice(0, 140), auf && d.frist ? 'bis ' + de(d.frist) : ''].filter(Boolean).join(' · '), v: auf ? 'auf' : 'vk', tag: d.col + d.id });
  } else if (ev === 'mark' && d.p !== d.bp) {
    const T = await db('docs?col=eq.team&select=id,data'), vor = (id: string) => String(T.find((x: any) => x.id === id)?.data.name || '').split(' ')[0];
    const von = d.bp && d.bp !== 'alle' ? vor(d.bp) : '', an = vor(d.p), body = [d.f, d.s].filter(Boolean).join(': ').slice(0, 180) || 'Zum Öffnen tippen';
    for (const a of (await abos('aufgabe')).filter(a => a.dev !== d.dev && (a.person === d.p || a.person === 'alle'))) {
      const wem = a.person === d.p ? 'dir' : an || 'jemandem';
      await send([a], { title: von ? `${von} hat ${wem} eine E-Mail zugewiesen` : a.person === d.p ? 'Dir wurde eine E-Mail zugewiesen' : `E-Mail für ${an} markiert`, body, v: 'mail', m: d.id, tag: 'mark' + d.id });
    }
  } else if (ev === 'tick') await tick();
  return { ok: true };
}

const HOST = /(^|\.)(push\.apple\.com|fcm\.googleapis\.com|push\.services\.mozilla\.com|notify\.windows\.com)$/;
Deno.serve(async req => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: CORS });
  if (req.method !== 'POST') return out({ error: 'method' }, 405);
  let b: any; try { b = await req.json(); } catch { return out({ error: 'body' }, 400); }
  try {
    const sec = req.headers.get('x-push-secret');
    if (sec) { if (sec !== (await cfg()).secret) return out({ error: 'auth' }, 401); return out(await event(String(b.ev), b.d || {})); }
    const auth = req.headers.get('authorization') || '';
    const t = await fetch(URL_ + '/rest/v1/rpc/is_team', { method: 'POST', headers: { apikey: ANON, Authorization: auth, 'Content-Type': 'application/json' }, body: '{}' });
    if (!t.ok || (await t.json()) !== true) return out({ error: 'auth' }, 401);
    if (b.tool === 'key') return out({ key: (await vapid()).publicKey });
    const ep = String(b.endpoint || ''); let host = ''; try { const u = new URL(ep); if (u.protocol === 'https:' && !u.port) host = u.hostname; } catch { /**/ }
    if (!HOST.test(host) || ep.length > 1000) return out({ error: 'endpoint' }, 400);
    const wo = 'push_abo?endpoint=eq.' + encodeURIComponent(ep);
    if (b.tool === 'get') return out({ abo: (await db(wo + '&select=person,typen'))[0] || null });
    if (b.tool === 'off') { await db(wo, { method: 'DELETE' }); return out({ ok: true }); }
    if (b.tool === 'on') {
      const s = (v: unknown, n: number) => String(v ?? '').slice(0, n);
      if (!/^[\w-]{80,100}$/.test(s(b.p256dh, 200)) || !/^[\w-]{16,40}$/.test(s(b.auth, 200))) return out({ error: 'keys' }, 400);
      const dev = s(b.dev, 60) || crypto.randomUUID();
      await db('push_abo?dev=eq.' + encodeURIComponent(dev) + '&endpoint=neq.' + encodeURIComponent(ep), { method: 'DELETE' });
      await db('push_abo?on_conflict=endpoint', { method: 'POST', headers: { Prefer: 'resolution=merge-duplicates,return=minimal' }, body: JSON.stringify([{ endpoint: ep, p256dh: b.p256dh, auth: b.auth, person: s(b.person, 60) || 'alle', typen: TYPEN.filter(x => (b.typen || []).includes(x)), dev, geraet: s(b.geraet, 60) }]) });
      return out({ ok: true });
    }
    if (b.tool === 'test') { const a = await db(wo + '&select=*'); return out({ n: await send(a, { title: 'Push ist eingerichtet', body: 'So sehen eure Benachrichtigungen aus.', v: 'start', tag: 'test' }) }); }
    return out({ error: 'tool' }, 400);
  } catch (e) { console.error((e as Error).message); return out({ error: 'push' }, 500); }
});
