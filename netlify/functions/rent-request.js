/* rent-request: a rental request from the Rent a Robot page (/rent-a-robot), 2026-12-08, Dr. O.
   Why this exists: the page posts to Netlify Forms, which keeps the entry but sends no email unless a notification is set in the
   Netlify dashboard. Nothing emailed Dr. O on the first test, so this sends the email itself, the same way sun-interest.js does.
   POST { name, email, robot, date, hours, guests, place, dress, notes, website }   open to anyone, from the site only.
        'website' is a trap field a person never fills in: a bot that fills it is thanked and nothing is sent.
   Sends one email to Dr. O's work address with the reply-to set to the person who asked, so she answers straight from her inbox.
   Never throws. Answers { ok: true, emailed: true|false }. 502 only when the email could not be sent, so the page can say so. */
const H = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' };
const json = (statusCode, o) => ({ statusCode, headers: H, body: JSON.stringify(o) });
const FROM = 'ETL Robots <drterryoroszi@emerging-tech-lab.com>';
const WORK = 'drterryoroszi@emerging-tech-lab.com';
const HOSTS = new Set(['emerging-tech-lab.com', 'www.emerging-tech-lab.com']);

const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const clean = (v, n) => String(v == null ? '' : v).replace(/[\r\n]+/g, ' ').trim().slice(0, n);
function host(v) { try { return new URL(v).hostname.toLowerCase(); } catch (_) { return ''; } }
function sameSite(event) {
  const h = event.headers || {};
  return HOSTS.has(host(h.origin || h.Origin || '')) || HOSTS.has(host(h.referer || h.Referer || ''));
}

exports.handler = async function (event, _ctx, deps = {}) {
  if (event.httpMethod !== 'POST') return json(405, { error: 'method_not_allowed' });
  if (!deps.skipOrigin && !sameSite(event)) return json(403, { error: 'not_from_the_site' });
  let b;
  try { b = JSON.parse(event.body || '{}'); } catch (_) { return json(400, { error: 'bad_json' }); }
  if (b.website) return json(200, { ok: true, emailed: false });

  const name = clean(b.name, 120) || (b.kind === 'notify' ? 'Notify list' : ''), email = clean(b.email, 254).toLowerCase();
  if (!name) return json(400, { error: 'Please tell us your name.' });
  if (!/^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,}$/.test(email)) return json(400, { error: 'That does not look like an email address.' });

  const robot = clean(b.robot, 300), guests = clean(b.guests, 20), date = clean(b.date, 120),
        hours = clean(b.hours, 10), place = clean(b.place, 160), dress = clean(b.dress, 200),
        notes = String(b.notes == null ? '' : b.notes).trim().slice(0, 3000);

  /* kind (added 2026-12-14 with the Almost Human building, /etl-robot-store): the same email route now also carries a
     Custom Build request, a Notify Me When Ready sign-up and a Showroom inquiry, because Netlify Forms alone emails
     nobody. No kind, or 'rental', is the rental request exactly as before. */
  const kind = ['custom', 'notify', 'contact'].includes(b.kind) ? b.kind : 'rental';
  const long = (v) => String(v == null ? '' : v).trim().slice(0, 3000);
  let rows, title, subject;
  if (kind === 'custom') {
    const item = clean(b.item, 300), friend = clean(b.friend, 120), voice = clean(b.voice, 200), photos = clean(b.photos, 4);
    rows = [['Name', name], ['Email', email], ['Wants', robot], ['Item or robot', item || 'not given'], ['Its name', friend || 'not given'],
            ['Voice', voice || 'not given'], ['Who is it', long(b.who) || 'not given'], ['Anything else', notes || 'none'],
            ['Photos', photos && photos !== '0' ? photos + ' attached in Netlify Forms (custom-build)' : 'none']];
    title = 'Custom Build request'; subject = 'Custom Build request: ' + (item || robot || name);
  } else if (kind === 'notify') {
    const interest = clean(b.interest, 200);
    rows = [['Email', email], ['Wants to hear when ready', interest]];
    title = 'Notify Me When Ready'; subject = 'Notify when ready: ' + (interest || 'an item');
  } else if (kind === 'contact') {
    const interest = clean(b.interest, 200);
    rows = [['Name', name], ['Email', email], ['Interested in', interest], ['Message', notes || 'none']];
    title = 'Showroom inquiry'; subject = 'Showroom inquiry: ' + (interest || 'Almost Human Store');
  } else {
    rows = [['Name', name], ['Email', email], ['Robots', robot], ['Date', date], ['Hours', hours], ['Guest count', guests],
            ['Venue location', place], ['Venue and dress code', dress || 'not given'], ['Programming requests', notes || 'none']];
    title = 'Rental request'; subject = 'Rental request: ' + (robot || 'robot') + (date ? ', ' + date : '') + (place ? ', ' + place : '');
  }
  const html = '<p><b>' + esc(title) + '</b> from the Almost Human Store, the ETL Robots building.</p>' +
    '<table cellpadding="4" style="border-collapse:collapse;font-family:system-ui,sans-serif;font-size:15px">' +
    rows.map(([k, v]) => '<tr><td style="color:#666;vertical-align:top;padding-right:12px">' + esc(k) + '</td><td>' + esc(v).replace(/\n/g, '<br>') + '</td></tr>').join('') +
    '</table><p style="color:#777;font-size:12px">Reply to this email to answer them. The same entry is also kept in Netlify Forms.</p>';

  const env = deps.env || process.env, f = deps.fetchFn || fetch, key = env.RESEND_API_KEY;
  if (!key) return json(502, { ok: false, emailed: false, reason: 'no_resend_key' });
  try {
    const r = await f('https://api.resend.com/emails', {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
      body: JSON.stringify({ from: FROM, to: [WORK], reply_to: email, subject: subject.slice(0, 200), html }),
    });
    if (!r.ok) return json(502, { ok: false, emailed: false, reason: 'resend_' + r.status });
    return json(200, { ok: true, emailed: true });
  } catch (e) {
    return json(502, { ok: false, emailed: false, reason: String((e && e.message) || e).slice(0, 100) });
  }
};
