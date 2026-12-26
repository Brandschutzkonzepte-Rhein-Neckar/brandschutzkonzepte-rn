/**
 * BKRN Dashboard – Kalender-Brücke für info@brandschutzkonzepte-rn.de
 * Läuft als Google Apps Script im Konto info@ und wird nur von eurer
 * Vercel-Funktion /api/cal aufgerufen (geschützt durch einen geheimen Schlüssel).
 *
 * Einrichtung: einmal die Funktion "einrichten" ausführen, dann als Web-App bereitstellen.
 * Es muss kein zusätzlicher Dienst hinzugefügt werden.
 */
var TZ = 'Europe/Berlin';

function einrichten() {
  var p = PropertiesService.getScriptProperties();
  var s = p.getProperty('SECRET');
  if (!s) {
    s = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '');
    p.setProperty('SECRET', s);
  }
  CalendarApp.getDefaultCalendar().getName(); // fragt einmal die Kalender-Berechtigung ab
  Logger.log('Fertig. Diesen Wert in Vercel als GCAL_SECRET eintragen: ' + s);
}

function doPost(e) {
  try {
    var b = JSON.parse(e.postData.contents);
    var secret = PropertiesService.getScriptProperties().getProperty('SECRET');
    if (!secret || b.secret !== secret) return json({ error: 'auth' });
    var a = b.args || {}, out;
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

var cal = function () { return CalendarApp.getDefaultCalendar(); };
function when(v) { return Utilities.parseDate(v.length === 16 ? v + ':00' : v, TZ, "yyyy-MM-dd'T'HH:mm:ss"); }
function day(d) { return Utilities.formatDate(d, TZ, 'yyyy-MM-dd'); }
function dt(d) { return Utilities.formatDate(d, TZ, "yyyy-MM-dd'T'HH:mm:ssXXX"); }
function mails(list) {
  return (list || []).map(function (x) { return String(x && x.email || '').trim(); })
    .filter(function (x) { return /^[^\s@,]+@[^\s@,]+\.[^\s@,]{2,}$/.test(x); }).slice(0, 50);
}
function link(ev) {
  var id = ev.getId().split('@')[0];
  return 'https://www.google.com/calendar/event?eid=' + Utilities.base64EncodeWebSafe(id + ' ' + cal().getId()).replace(/=+$/, '');
}

// Termin im gleichen Format wie die Google-Kalender-Schnittstelle
function shape(ev) {
  var all = ev.isAllDayEvent(), me = Session.getEffectiveUser().getEmail().toLowerCase();
  var o = {
    id: ev.getId(), status: 'confirmed', summary: ev.getTitle(), location: ev.getLocation(),
    description: ev.getDescription(), colorId: ev.getColor() || undefined, htmlLink: link(ev),
    start: all ? { date: day(ev.getAllDayStartDate()) } : { dateTime: dt(ev.getStartTime()) },
    end: all ? { date: day(ev.getAllDayEndDate()) } : { dateTime: dt(ev.getEndTime()) },
    attendees: ev.getGuestList(true).map(function (g) { return { email: g.getEmail(), self: g.getEmail().toLowerCase() === me }; })
  };
  return o;
}

function list(a) {
  var evs = cal().getEvents(when(a.startTime), when(a.endTime));
  return { events: evs.slice(0, Math.min(250, Number(a.pageSize) || 100)).map(shape) };
}

function create(a) {
  var guests = mails(a.attendees), opt = {};
  if (a.location) opt.location = a.location;
  if (a.description) opt.description = a.description;
  if (guests.length) { opt.guests = guests.join(','); opt.sendInvites = a.notificationLevel === 'ALL'; }
  var title = a.summary || '(ohne Titel)', ev;
  if (a.allDay) ev = cal().createAllDayEvent(title, when(a.startTime), when(a.endTime), opt);
  else ev = cal().createEvent(title, when(a.startTime), when(a.endTime), opt);
  if (a.colorId && /^\d{1,2}$/.test(a.colorId)) ev.setColor(a.colorId);
  return shape(ev);
}

function update(a) {
  var ev = cal().getEventById(a.eventId);
  if (!ev) throw new Error('Termin nicht gefunden');
  if (typeof a.summary === 'string') ev.setTitle(a.summary);
  if (typeof a.location === 'string') ev.setLocation(a.location);
  if (typeof a.description === 'string') ev.setDescription(a.description);
  if (a.colorId && /^\d{1,2}$/.test(a.colorId)) ev.setColor(a.colorId);
  if (a.startTime && a.endTime) {
    var all = a.allDay === true || (a.allDay === undefined && ev.isAllDayEvent());
    if (all) ev.setAllDayDates(when(a.startTime), when(a.endTime));
    else ev.setTime(when(a.startTime), when(a.endTime));
  }
  mails(a.addedAttendees).forEach(function (m) { ev.addGuest(m); });
  return shape(ev);
}

function remove(a) {
  var ev = cal().getEventById(a.eventId);
  if (ev) ev.deleteEvent();
  return { ok: true };
}
