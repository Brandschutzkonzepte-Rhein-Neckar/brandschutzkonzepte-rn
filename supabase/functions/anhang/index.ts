// Dateianhänge der Webseiten-Formulare: vergibt einmalige Upload-Adressen für den privaten Speicher „dateien“.
// Besucher können damit nur neue Dateien unter webseite/<Tag>/<Kennung>/ ablegen, aber nichts lesen, ändern oder auflisten.
const URL_ = Deno.env.get('SUPABASE_URL')!, SR = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const SEITEN = ['https://brandschutzkonzepte-rn.de', 'https://www.brandschutzkonzepte-rn.de'];
const ARTEN = ['pdf', 'dwg', 'dxf', 'ifc', 'jpg', 'jpeg', 'png', 'webp', 'heic', 'heif', 'tif', 'tiff', 'docx', 'xlsx'];
const MAX_N = 10, MAX_EINZELN = 25 * 1048576, MAX_GESAMT = 60 * 1048576, MAX_TAG = 40;
const HDR = { apikey: SR, Authorization: 'Bearer ' + SR, 'Content-Type': 'application/json' };

const st = async (pfad: string, method: string, body?: unknown) => {
  const r = await fetch(URL_ + '/storage/v1/' + pfad, { method, headers: HDR, body: body === undefined ? undefined : JSON.stringify(body) });
  if (!r.ok) throw new Error('storage ' + r.status + ' ' + (await r.text()).slice(0, 200));
  return r.json();
};
const name = (n: string) => {
  const p = n.lastIndexOf('.'), a: Record<string, string> = { ä: 'ae', ö: 'oe', ü: 'ue', Ä: 'Ae', Ö: 'Oe', Ü: 'Ue', ß: 'ss' };
  const b = n.slice(0, p).normalize('NFC').replace(/[äöüÄÖÜß]/g, c => a[c]).normalize('NFKD').replace(/[^\w-]+/g, '-').replace(/-+/g, '-').replace(/^[-_]+|[-_]+$/g, '').slice(0, 80) || 'Datei';
  return b + '.' + n.slice(p + 1).toLowerCase();
};

Deno.serve(async req => {
  const o = req.headers.get('origin') || '', ok = SEITEN.includes(o);
  const cors = { 'Access-Control-Allow-Origin': ok ? o : SEITEN[0], Vary: 'Origin', 'Access-Control-Allow-Headers': 'authorization, apikey, content-type', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
  const out = (x: unknown, s = 200) => new Response(JSON.stringify(x), { status: s, headers: { ...cors, 'Content-Type': 'application/json' } });
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  if (req.method !== 'POST') return out({ error: 'method' }, 405);
  if (!ok) return out({ error: 'origin' }, 403);
  let L: any; try { L = (await req.json()).dateien; } catch { L = null; }
  if (!Array.isArray(L) || !L.length || L.length > MAX_N) return out({ error: 'anzahl' }, 400);
  let sum = 0;
  for (const f of L) {
    const n = String(f?.name || ''), g = Number(f?.groesse);
    if (n.length > 250 || !ARTEN.includes((n.match(/\.([a-z0-9]+)$/i) || [])[1]?.toLowerCase() || '')) return out({ error: 'art' }, 400);
    if (!(g > 0) || g > MAX_EINZELN) return out({ error: 'groesse' }, 400);
    sum += g;
  }
  if (sum > MAX_GESAMT) return out({ error: 'gesamt' }, 400);
  try {
    const tag = new Date().toISOString().slice(0, 10);
    const da = await st('object/list/dateien', 'POST', { prefix: 'webseite/' + tag, limit: MAX_TAG + 1 });
    if (da.length >= MAX_TAG) { console.error('Tagesgrenze erreicht'); return out({ error: 'voll' }, 429); }
    const ablage = `webseite/${tag}/${crypto.randomUUID()}`;
    const ziele = await Promise.all(L.map(async (f: any, i: number) => {
      const r = await st(`object/upload/sign/dateien/${ablage}/${String(i + 1).padStart(2, '0')}_${name(String(f.name))}`, 'POST', {});
      return URL_ + '/storage/v1' + r.url;
    }));
    return out({ ablage, ziele });
  } catch (e) { console.error('anhang', (e as Error).message); return out({ error: 'speicher' }, 502); }
});
