/**
 * BKRN Dashboard – Kalender-Brücke für info@brandschutzkonzepte-rn.de
 * Läuft als Google Apps Script im Konto info@ und wird nur von eurer
 * Vercel-Funktion /api/cal aufgerufen (geschützt durch einen geheimen Schlüssel).
 *
 * Einrichtung: einmal die Funktion "einrichten" ausführen, dann als Web-App bereitstellen.
 * Benötigt den Dienst "Google Calendar API" (links bei "Dienste" hinzufügen, Kennung: Calendar).
 */
var CAL = 'primary';
var TZ = 'Europe/Berlin';

function einrichten() {
  var p = PropertiesService.getScriptProperties();
  var s = p.getProperty('SECRET');
  if (!s) {
    s = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '');
    p.setProperty('SECRET', s);
  }
  Calendar.Events.list(CAL, { maxResults: 1 }); // fragt einmal die Kalender-Berechtigung ab
  Logger.log('Fertig. Diesen Wert in Vercel als GCAL_SECRET eintragen:\n' + s);
}

function doPost(e) {
  var out;
  try {
    var b = JSON.parse(e.postData.contents);
    var secret = PropertiesService.getScriptProperties().getProperty('SECRET');
    if (!secret || b.secret !== secret) return json({ error: 'auth' });
    var a = b.args || {};
    if (b.tool === 'list_events') out = list(a);
    else if (b.tool === 'create_event') out = create(a);
    else if (b.tool === 'update_event') out = update(a);
    else if (b.tool === 'delete_event') out = remove(a);
    else return json({ error: 'tool' });
    return json({ payload: out });
  } catch (err) {
    return json({ error: 'google', message: String(err && err.message || err).slice(0, 300) });
  }
}

function json(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function rfc(local) { // "2026-12-26T10:00:00" Berliner Zeit -> RFC3339
  var d = Utilities.parseDate(local.length === 16 ? local + ':00' : local, TZ, "yyyy-MM-dd'T'HH:mm:ss");
  return Utilities.formatDate(d, TZ, "yyyy-MM-dd'T'HH:mm:ssXXX");
}
function full(v) { return v.length === 16 ? v + ':00' : v; }

function times(a, ev, old) {
  if (!a.startTime || !a.endTime) return;
  var allDay = a.allDay === true || (a.allDay === undefined && old && old.start && old.start.date);
  if (allDay) { ev.start = { date: a.startTime.slice(0, 10) }; ev.end = { date: a.endTime.slice(0, 10) }; }
  else { ev.start = { dateTime: full(a.startTime), timeZone: TZ }; ev.end = { dateTime: full(a.endTime), timeZone: TZ }; }
}
function fields(a, ev) {
  ['summary', 'location', 'description'].forEach(function (k) { if (typeof a[k] === 'string') ev[k] = a[k]; });
  if (typeof a.colorId === 'string' && /^\d{1,2}$/.test(a.colorId)) ev.colorId = a.colorId;
}
function mails(list) {
  return (list || []).map(function (x) { return { email: String(x && x.email || '').trim() }; })
    .filter(function (x) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(x.email); }).slice(0, 50);
}
function upd(a) { return a.notificationLevel === 'ALL' ? 'all' : 'none'; }

function list(a) {
  var r = Calendar.Events.list(CAL, {
    timeMin: rfc(a.startTime), timeMax: rfc(a.endTime), singleEvents: true, orderBy: 'startTime',
    maxResults: Math.min(250, Number(a.pageSize) || 100), timeZone: TZ
  });
  return { events: r.items || [] };
}
function create(a) {
  var ev = {}; fields(a, ev); times(a, ev);
  var at = mails(a.attendees); if (at.length) ev.attendees = at;
  var opt = { sendUpdates: upd(a) };
  if (a.addGoogleMeetUrl) {
    ev.conferenceData = { createRequest: { requestId: Utilities.getUuid(), conferenceSolutionKey: { type: 'hangoutsMeet' } } };
    opt.conferenceDataVersion = 1;
  }
  return Calendar.Events.insert(ev, CAL, opt);
}
function update(a) {
  var old = Calendar.Events.get(CAL, a.eventId);
  var ev = {}; fields(a, ev); times(a, ev, old);
  var add = mails(a.addedAttendees);
  if (add.length) {
    var have = (old.attendees || []).map(function (x) { return String(x.email).toLowerCase(); });
    ev.attendees = (old.attendees || []).concat(add.filter(function (x) { return have.indexOf(x.email.toLowerCase()) < 0; }));
  }
  return Calendar.Events.patch(ev, CAL, a.eventId, { sendUpdates: upd(a) });
}
function remove(a) {
  Calendar.Events.remove(CAL, a.eventId, { sendUpdates: upd(a) });
  return { ok: true };
}
