/* A small stamp that store-chat.js puts on each thing a store dog says, and store-voice.js checks. It means the voice
   only ever reads out words a dog really said: nobody can send it text of their own and spend the voice credits.
   The stamp is made with a key already on the site, so there is nothing new to set up. It works today and tomorrow (UTC). */
const crypto = require('crypto');
const secret = () => process.env.ELEVENLABS_API_KEY || '';
const dayOf = (ms) => new Date(ms).toISOString().slice(0, 10);
const make = (day, persona, text) => crypto.createHmac('sha256', 'store-dog-voice:' + secret()).update(day + '\n' + persona + '\n' + text).digest('hex');
exports.sign = (persona, text) => secret() ? make(dayOf(Date.now()), persona, text) : '';
exports.check = (persona, text, stamp) => {
  if (!secret() || !/^[0-9a-f]{64}$/.test(String(stamp || ''))) return false;
  const got = Buffer.from(stamp, 'hex');
  return [0, 864e5].some((back) => crypto.timingSafeEqual(got, Buffer.from(make(dayOf(Date.now() - back), persona, text), 'hex')));
};
