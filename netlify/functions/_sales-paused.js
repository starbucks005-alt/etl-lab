/* Sales switch for Founder Studio, Deskworks and The Concourse (Dr. O, 2026-12-29).
   Dr. O turned the staff behind these three off because of what they cost to run, so nobody can be charged for them.
   While PAUSED is true the three checkouts refuse before Stripe is ever called.
   To sell again: turn the staff key back on, set PAUSED to false, and take the "Under construction" signs
   (search "salesPaused") off founder-studio.html, deskworks.html and the-concourse.html. */
const PAUSED = true;
const MESSAGE = 'This is under construction and not for sale right now. You have not been charged.';
module.exports = { PAUSED, MESSAGE };
