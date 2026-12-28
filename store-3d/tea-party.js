/* The twins' tea party for the Almost Human Store (add-on, Dec 27 2026).
   Click Astri or Astro: that twin says a line and opens a chat, the way Ted and the dogs do, with Buy and Rent.
   Click a tea thing or a treat on the table: the order panel opens on that piece.

   The words the twins say are in WORDS and what is for sale is in GOODS, both at the top, so they are easy to change.
   Every word shows on screen. Nothing makes a sound until somebody clicks, and only a line that has a recording makes one.
   The tapped questions have fixed answers: nothing is sent anywhere. Only typed words go to store-chat.js.

   The store calls TeaParty.install(host) once. See PLUG-IN.md for what host holds. */
(function () {
  'use strict';

  /* ---------- the words (for Terry to approve). voice: '' means not recorded yet, so it shows as text only ---------- */
  const WORDS = {
    astri: {
      name: 'Astri', color: '#ff9cc2', order: 'Astri, $800',
      hello: {text: 'Hi! I’m Astri! You came to our tea party! Do you want pink tea or blue tea? It’s all pretend.', voice: ''},
      asks: [
        ['Pink tea, please', {text: 'Pink tea! It’s pretend hot. Blow on it with me. Whoooo. Okay, now you can sip!', voice: ''}],
        ['Who is your doll?', {text: 'This is Penelope. She’s my baby. Do you have a dolly? They can be friends!', voice: ''}],
        ['Play a game with me', {text: 'I spy something pink, and it’s on my head! Do you see it? It’s my bow!', voice: ''}],
        ['Tell me a joke', {text: 'What does a robot eat with tea? Micro chips! Do you get it?', voice: ''}],
        ['Are you a real girl?', {text: 'I’m a robot girl! Dr. O made me. I’m a real robot.', voice: ''}],
      ],
      lost: 'Oopsie. I forgot what I was saying. Can you say it again?',
      limit: 'I talked so much, now I’m sleepy. Come back tomorrow for more tea?',
    },
    astro: {
      name: 'Astro', color: '#7cc8ff', order: 'Astro, $800',
      hello: {text: 'Hi! I’m Astro, and this is TB, my teddy bear. We saved you a chair! Did you bring a bear too?', voice: ''},
      asks: [
        ['Can TB have some tea?', {text: 'Yes! TB goes first. He says thank you. I said it for him.', voice: ''}],
        ['Count with me', {text: 'One, two, four! Oh. I skipped one. You try! How many cups are on the table?', voice: ''}],
        ['Where is your daddy?', {text: 'My daddy is Ted. He’s by the fire. He tells stories, and you can sit in the big chair!', voice: ''}],
        ['Tell me a joke', {text: 'Why did the teddy bear say no to cake? ’Cause he was stuffed!', voice: ''}],
        ['Are you a real boy?', {text: 'I’m a robot boy! Dr. O made me. I’m a real robot.', voice: ''}],
      ],
      lost: 'Huh? TB was talking. Can you say it again?',
      limit: 'Me and TB have to nap now. Come back tomorrow?',
    },
  };

  /* ---------- what is on the table. pick = the button it chooses in the order panel (SALE.tea in the store page).
     model = the 3D file Terry is making. Until it is there, a simple stand-in shape shows. size = longest side in the store, in meters.
     at = where on the table [side, front, turn]. front = the turn once the real model is in, so its gold star faces the visitor. on = what it rests on. ---------- */
  const SET = 'Tea set for two, $85', STAND = 'Treat stand, $35';
  const GOODS = {
    teapot:   {name: 'Teapot',           pick: SET,    model: 'tea-teapot.glb',      size: .27, front: .2, at: [[-.30, .16, .35]]},
    sugar:    {name: 'Sugar bowl',       pick: SET,    model: 'tea-sugar-bowl.glb',  size: .15, at: [[.31, .02, 0]]},
    creamer:  {name: 'Creamer',          pick: SET,    model: 'tea-creamer.glb',     size: .15, front: -.15, at: [[.15, .13, 2.6]]},
    cup:      {name: 'Cup and saucer',   pick: SET,    model: 'tea-cup.glb',         size: .14, on: 'plate', at: [[-.37, -.36, 0], [.37, -.36, 0], [-.10, .46, 0], [.24, .44, 0]]},
    saucer:   {name: 'Cup and saucer',   pick: SET,    model: 'tea-saucer.glb',      size: .19, at: [[-.37, -.36, 0], [.37, -.36, 0], [-.10, .46, 0], [.24, .44, 0]]},
    stand:    {name: 'Treat stand',      pick: STAND,  model: 'tea-stand.glb', size: .33, at: [[0, -.17, 0]]},
    cupcake:  {name: 'Pretend cupcake',  pick: 'Cupcake, $12',         model: 'tea-cupcake.glb',  size: .10, on: 'low',  at: [[-.09, .05, 0], [.09, .05, 0]]},
    cookie:   {name: 'Pretend star cookie', pick: 'Star cookie, $12',  model: 'tea-cookie.glb', size: .10, on: 'high', at: [[-.045, .02, 0], [.055, .02, .5]]},
    sandwich: {name: 'Pretend sandwich', pick: 'Triangle sandwich, $12', model: 'tea-sandwich.glb', size: .13, front: -.3, on: 'plate', at: [[.47, .22, .5]]},
    cake:     {name: 'Pretend layer cake', pick: 'Slice of layer cake, $12', model: 'tea-cake.glb', size: .15, front: .3, on: 'plate', at: [[-.50, -.02, -.5]]},
  };

  /* ---------- the twins' sitting models. If one is missing, the standing model the store already has is used. tall = floor to top of head ---------- */
  const TWINS = {
    astro: {sit: 'teddy-sitting.glb', stand: 'teddy-v2.json', chair: 'tea-chair-astro-v2.glb', seat: .330, knee: .016, x: -.44, turn: .22, 
      plainEyes: {stand: [[-.0545, .6972, .1005]], sit: [[.0259, .6256, .0545], [.0619, .6267, .0570]]}},
    astri: {sit: 'astri-sitting.glb', stand: 'astri-v2.json', chair: 'tea-chair-astri-v2.glb', seat: .352, knee: .050, x: .44, turn: -.22},
  };
  /* plainEyes: TB the teddy bear's eyes do not glow, so a plain shiny black eye, like the real bear's, covers the blue one in the model. */
  /* Short videos of the real twins. The frame by the table shows the still of the clips marked table, and a click opens a player. The twins' Buy page shows them all. Nothing plays or downloads until a visitor presses play.
     To add a clip, add a line: src, poster (its still), title, size [wide, tall] and words = the address of its .vtt caption file. */
  const CLIPS = [
    {src: '/store-3d/video/twins-play-a-game_v2.mp4', poster: '/store-3d/video/twins-play-a-game.jpg', title: 'Meet the real twins', size: [512, 246], words: '/store-3d/video/twins-play-a-game.vtt', table: true},
    {src: '/store-3d/video/twins-santa_v2.mp4', poster: '/store-3d/video/twins-santa.jpg', title: '\u201cDo you think Santa brings robot kids gifts on Christmas Eve?\u201d', size: [512, 316], words: '/store-3d/video/twins-santa.vtt'},   // Astri's own question to Astro
  ];
  const FRAME = {at: [-1.5, -1.0], turn: .35, wide: 1.2, tall: .577};   // at = [side, front], from the middle of the table
  /* a clip with its captions. The words show in large type under the picture as they are spoken, because captions drawn on a small video are too small to read on a phone. In full screen they show on the video itself. */
  function filmPlayer(c) { const f = document.createElement('div'), v = document.createElement('video'); f.className = 'twinFilm'; f.video = v; v.controls = true; v.playsInline = true; v.preload = 'none'; v.poster = c.poster; v.src = c.src; v.style.aspectRatio = c.size.join('/'); v.setAttribute('aria-label', c.title); f.appendChild(v);
    if (c.words) { const t = document.createElement('track'), line = document.createElement('p'); t.kind = 'captions'; t.srclang = 'en'; t.label = 'English'; t.default = true; t.src = c.words; v.appendChild(t); line.className = 'words'; line.textContent = '\u00a0'; f.appendChild(line); const tt = t.track;
      if (tt) { const full = on => { tt.mode = on ? 'showing' : 'hidden'; }; full(false); tt.addEventListener('cuechange', () => { const a = tt.activeCues; line.textContent = a && a.length ? [...a].map(q => q.text).join(' ') : '\u00a0'; });
        v.addEventListener('fullscreenchange', () => full(document.fullscreenElement === v)); v.addEventListener('webkitbeginfullscreen', () => full(true)); v.addEventListener('webkitendfullscreen', () => full(false)); } }
    return f; }
  function films() { const all = CLIPS.map((c, i) => { const f = filmPlayer(c); if (i) { const h = document.createElement('h3'); h.textContent = c.title; f.insertBefore(h, f.firstChild); } return f; }); all.forEach(f => f.video.addEventListener('play', () => all.forEach(o => { if (o !== f) o.video.pause(); }))); return all; }
  const TABLE = 'tea-table.glb';                    // the same table and chairs as the printed playset
  const SEATED = {tall: 1.02, z: -.84}, STANDING = {tall: 1.15, z: -.82}, TOP = .47;   // TOP = table height, low enough to see the toys on their laps

  const CSS = `
#teaChat{position:fixed;left:50%;bottom:max(16px,env(safe-area-inset-bottom));transform:translateX(-50%);width:min(680px,calc(100% - 24px));max-height:min(56vh,calc(100% - 32px));overflow-y:auto;z-index:9;display:none;box-sizing:border-box;background:rgba(14,10,7,.94);border:1px solid rgba(240,169,85,.5);border-radius:16px;padding:14px 16px;box-shadow:0 10px 40px rgba(0,0,0,.5);color:#f4ebdd;font:16px/1.45 Montserrat,Arial,sans-serif}
#teaChat .who{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}#teaChat .name{font:700 20px Montserrat,Arial,sans-serif;color:#F0A955}
#teaChat button{box-sizing:border-box;font:600 15px Montserrat,Arial,sans-serif;background:transparent;color:#F0A955;border:1px solid #F0A955;border-radius:999px;padding:8px 14px;min-height:44px;cursor:pointer}
#teaChat button:focus-visible,#teaTip:focus-visible{outline:3px solid #3FE0D0;outline-offset:2px}
#teaChat .off{color:#C8B49C;border-color:rgba(244,235,221,.3)}
#teaPick{display:flex;gap:8px;margin-bottom:10px}#teaPick button{flex:1}#teaPick button[aria-pressed="true"],#teaChat .fill{background:#F0A955;color:#1a1206}
#teaLog{display:flex;flex-direction:column;gap:8px;margin-bottom:10px;max-height:min(24vh,230px);overflow-y:auto}
#teaLog p{margin:0;padding:8px 12px;border-radius:12px;max-width:88%;font-size:17px}#teaLog .twin{background:rgba(240,169,85,.12);border:1px solid rgba(240,169,85,.3);align-self:flex-start}#teaLog .me{background:rgba(63,224,208,.12);border:1px solid rgba(63,224,208,.3);align-self:flex-end}
#teaAsks,#teaCta{display:flex;flex-wrap:wrap;gap:8px}#teaAsks button{color:#F3E7D6;border-color:rgba(240,169,85,.45);background:rgba(240,169,85,.12)}
#teaGrown{border-top:1px solid rgba(240,169,85,.25);margin-top:12px;padding-top:10px}#teaGrown>b{display:block;margin-bottom:8px;font-size:15px;color:#ffd49a}
#teaCta button{flex:1 1 auto}
#teaTypeBox,#teaRent{display:none;flex-direction:column;gap:8px;margin-top:10px}#teaTypeBox .row,#teaRent .row{display:flex;gap:8px}
#teaChat input,#teaChat textarea{flex:1;min-width:0;font:16px Montserrat,Arial,sans-serif;color:#F3E7D6;background:#1d140d;border:1px solid rgba(240,169,85,.4);border-radius:10px;padding:10px 12px;box-sizing:border-box}
#teaChat .small{margin:0;font-size:14px;color:#C8B49C}
#teaFilm{position:fixed;inset:0;z-index:9998;display:none;align-items:center;justify-content:center;padding:12px;background:rgba(8,5,3,.82)}#teaFilm .in{width:min(900px,100%);max-height:100%;overflow-y:auto;color:#f4ebdd}
#teaFilm .who{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px}#teaFilm .name{font:700 20px Montserrat,Arial,sans-serif;color:#F0A955}#teaFilm button{font:600 15px Montserrat,Arial,sans-serif;background:#120d09;color:#F0A955;border:1px solid #F0A955;border-radius:999px;padding:8px 14px;min-height:44px;cursor:pointer}#teaFilm .more{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}#teaFilm button[aria-pressed="true"]{background:#F0A955;color:#1a1206}#teaFilm button:focus-visible{outline:3px solid #3FE0D0;outline-offset:2px}
.twinFilm{margin:0 0 10px}.twinFilm video{display:block;width:100%;height:auto;background:#000;border-radius:12px}.twinFilm .words{margin:8px 0 0;min-height:2.7em;font:600 20px/1.35 Montserrat,Arial,sans-serif;color:#fff8ee;text-align:center}.twinFilm video::cue{font-size:22px}
#teaTip{position:fixed;z-index:7;transform:translate(-50%,-100%);display:none;pointer-events:none;background:rgba(14,10,7,.92);color:#ffd49a;border:1px solid rgba(240,169,85,.5);border-radius:999px;padding:7px 14px;font:600 15px Montserrat,Arial,sans-serif;white-space:nowrap}
@media (min-width:900px) and (min-aspect-ratio:5/4){#teaChat{left:auto;right:24px;top:50%;bottom:auto;transform:translateY(-50%);width:420px;max-height:calc(100% - 32px)}#teaLog{max-height:34vh}}`;

  const HTML = `<div class="who"><span class="name" id="teaName"></span><button type="button" class="off" id="teaLeave">Leave the table</button></div>
<div id="teaPick" role="group" aria-label="Pick a twin to talk with"><button type="button" data-twin="astri">Astri</button><button type="button" data-twin="astro">Astro</button></div>
<div id="teaLog" aria-live="polite"></div>
<div id="teaAsks" role="group" aria-label="Things to say"></div>
<div id="teaGrown"><b>For grown-ups</b>
<div id="teaCta"><button type="button" class="fill" id="teaBuy"></button><button type="button" id="teaRentGo"></button><button type="button" id="teaSet">Buy the tea party</button><button type="button" id="teaTypeGo" aria-expanded="false">Type your own question</button></div>
<form id="teaTypeBox"><div class="row"><input id="teaIn" maxlength="500" autocomplete="off"><button type="submit" class="fill">Send</button></div>
<p class="small">What you type goes to an AI service that writes the answer. This store does not save the words. Please leave out last names, ages, schools and addresses.</p></form>
<form id="teaRent"><p class="small" id="teaRentMsg" role="status"></p><div class="row"><input name="name" maxlength="120" placeholder="Your name" aria-label="Your name" required><input name="email" type="email" maxlength="254" placeholder="Email" aria-label="Email" required></div>
<textarea name="notes" rows="2" maxlength="3000" placeholder="The date and where, please" aria-label="The date and where"></textarea><input name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px;width:1px" aria-hidden="true"><button type="submit" class="fill">Send request</button></form></div>`;

  function install(H) {
    const T = H.THREE, $ = id => document.getElementById(id);
    const root = new T.Group(); root.position.set(H.at.x, 0, H.at.z); H.scene.add(root);
    const mat = (c, o) => new T.MeshStandardMaterial(Object.assign({color: c, roughness: .62, metalness: .02}, o));
    const C = {coral: mat(0xe5655c), cream: mat(0xffe9cc), blue: mat(0x6ea6d8), gold: mat(0xd9b25a, {metalness: .35, roughness: .4}), white: mat(0xfbf8f4), brown: mat(0xc99763), green: mat(0x9cc77c)};
    const add = (g, geo, m, x, y, z) => { const o = new T.Mesh(geo, m); o.position.set(x || 0, y || 0, z || 0); g.add(o); return o; };
    const cyl = (a, b, h, n) => new T.CylinderGeometry(a, b, h, n || 32), ball = r => new T.SphereGeometry(r, 24, 16);
    const turned = pts => new T.LatheGeometry(pts.map(p => new T.Vector2(p[0], p[1])), 40);
    const star = r => { const s = new T.Shape(); for (let i = 0; i < 10; i++) { const a = Math.PI/2 + i*Math.PI/5, q = i % 2 ? r*.58 : r; s[i ? 'lineTo' : 'moveTo'](Math.cos(a)*q, Math.sin(a)*q); } s.closePath(); return s; };
    const slab = (shape, h) => { const g = new T.ExtrudeGeometry(shape, {depth: h, bevelEnabled: true, bevelThickness: .004, bevelSize: .004, bevelSegments: 2, curveSegments: 10}); g.rotateX(-Math.PI/2); return g; };
    const wedge = (r, ang) => { const s = new T.Shape(); s.moveTo(0, 0); s.absarc(0, 0, r, -ang/2, ang/2, false); s.lineTo(0, 0); return s; };

    /* stand-in shapes, drawn about 10 cm across and then scaled to GOODS size, each sitting on y = 0 */
    const shapes = {
      teapot(g) { add(g, turned([[0, 0], [.034, 0], [.05, .016], [.056, .036], [.048, .062], [.03, .074], [0, .074]]), C.coral);
        add(g, turned([[.0565, .032], [.0575, .036], [.0565, .040]]), C.gold); add(g, turned([[0, .086], [.018, .083], [.032, .073]]), C.cream); add(g, ball(.0095), C.gold, 0, .092);
        const sp = add(g, cyl(.008, .015, .055), C.coral, .064, .05); sp.rotation.z = -.75; const h = add(g, new T.TorusGeometry(.024, .0075, 12, 28, Math.PI*1.15), C.blue, -.05, .041); h.rotation.z = Math.PI*.43;
        const s = add(g, slab(star(.014), .003), C.gold, 0, .036, .0535); s.rotation.x = Math.PI/2; },
      sugar(g) { add(g, turned([[0, 0], [.03, 0], [.046, .02], [.046, .042], [.04, .052], [0, .052]]), C.blue); add(g, turned([[.046, .036], [.048, .04], [.045, .045]]), C.gold); add(g, turned([[0, .068], [.02, .064], [.04, .052]]), C.cream); add(g, ball(.01), C.gold, 0, .072);
        [1, -1].forEach(s => add(g, new T.TorusGeometry(.014, .005, 10, 20), C.cream, s*.05, .032)); },
      creamer(g) { add(g, turned([[0, 0], [.028, 0], [.038, .02], [.03, .055], [.035, .074], [.031, .074], [.026, .055], [0, .05]]), C.cream); add(g, turned([[.0345, .034], [.0365, .038], [.0335, .042]]), C.gold); const l = add(g, cyl(.007, .012, .020), C.cream, .036, .067); l.rotation.z = -.95; const h = add(g, new T.TorusGeometry(.019, .006, 12, 24), C.coral, -.04, .04); h.scale.y = 1.2; },
      cup(g) { add(g, turned([[0, 0], [.022, 0], [.036, .022], [.04, .055], [.036, .055], [.031, .024], [0, .012]]), C.cream); add(g, turned([[.0392, .040], [.0408, .044], [.0396, .048]]), C.gold); add(g, cyl(.034, .034, .001), C.coral, 0, .042); const h = add(g, new T.TorusGeometry(.017, .0055, 12, 24), C.blue, .05, .03); h.scale.y = 1.1; },
      saucer(g) { add(g, turned([[0, 0], [.03, 0], [.052, .010], [.05, .013], [.028, .005], [0, .005]]), C.blue); add(g, turned([[.0505, .0115], [.053, .0105], [.0525, .0135], [.0505, .0135]]), C.gold); },
      stand(g) { const plate = (r, y, m) => { add(g, turned([[0, y], [r*.9, y], [r, y + .006], [r*.97, y + .008], [r*.88, y + .004], [0, y + .004]]), m); add(g, new T.TorusGeometry(r*.985, .0014, 8, 48), C.gold, 0, y + .007).rotation.x = Math.PI/2; }; add(g, cyl(.022, .027, .007), C.gold, 0, .0035); add(g, cyl(.0055, .007, .088), C.gold, 0, .046); plate(.05, .022, C.cream); plate(.033, .064, C.coral); const s = add(g, slab(star(.011), .004), C.gold, 0, .096, -.002); s.rotation.x = Math.PI/2; },
      cupcake(g) { add(g, turned([[0, 0], [.03, 0], [.042, .04], [0, .04]]), C.blue); for (let i = 0; i < 12; i++) { const a = i/12*Math.PI*2, r = add(g, cyl(.0028, .0028, .042, 6), C.cream, Math.cos(a)*.037, .02, Math.sin(a)*.037); r.rotation.set(Math.sin(a)*.28, 0, -Math.cos(a)*.28); }
        [[.045, .044], [.036, .06], [.024, .074]].forEach(([r, y]) => { const f = add(g, ball(r), C.coral, 0, y); f.scale.y = .42; }); add(g, ball(.012), C.gold, 0, .09); },
      cookie(g) { add(g, slab(star(.046), .014), C.brown); add(g, slab(star(.036), .006), C.cream, 0, .015); [[0, .014], [-.013, -.006], [.013, -.006]].forEach(([x, z]) => add(g, ball(.005), C.coral, x, .025, -z)); },
      sandwich(g) { const s = new T.Shape(); s.moveTo(-.045, -.025); s.lineTo(.045, -.025); s.lineTo(0, .04); s.closePath(); [[0, .013, C.cream], [.018, .003, C.green], [.026, .004, C.coral], [.035, .013, C.cream]].forEach(([y, h, m]) => add(g, slab(s, h), m, 0, y)); },
      cake(g) { const s = wedge(.09, .72); [[0, .015, C.cream], [.021, .006, C.coral], [.033, .015, C.cream], [.054, .010, C.coral]].forEach(([y, h, m]) => add(g, slab(s, h), m, -.05, y)); add(g, ball(.011), C.gold, .018, .076); },
    };
    /* small web copies often store their points as whole numbers, which three.js r128 can draw but not click or measure: turn them into plain ones */
    const plain = o => { o.traverse(m => { const a = m.isMesh && m.geometry.attributes.position; if (!a || !a.normalized) return; const src = (a.data || a).array, by = src instanceof Int16Array ? 32767 : src instanceof Int8Array ? 127 : src instanceof Uint16Array ? 65535 : 255, f = new Float32Array(a.count*3);
      for (let i = 0; i < a.count; i++) { f[i*3] = Math.max(-1, a.getX(i)/by); f[i*3 + 1] = Math.max(-1, a.getY(i)/by); f[i*3 + 2] = Math.max(-1, a.getZ(i)/by); }
      m.geometry = m.geometry.clone(); m.geometry.setAttribute('position', new T.BufferAttribute(f, 3)); m.geometry.boundingBox = m.geometry.boundingSphere = null; }); return o; };
    const fit = (o, size, tall) => { const b = new T.Box3().setFromObject(o), d = b.getSize(new T.Vector3()), k = size/(tall ? d.y : Math.max(d.x, d.y, d.z)), c = b.getCenter(new T.Vector3());
      const w = new T.Group(); o.position.sub(new T.Vector3(c.x, b.min.y, c.z)); w.add(o); w.scale.setScalar(k); return w; };

    /* the low round table, two guest chairs and the twins' chairs */
    const tableTop = new T.Group(); tableTop.position.y = TOP; root.add(tableTop);
    const plainTable = new T.Group(); root.add(plainTable); const pt = new T.Group(); pt.position.y = TOP; plainTable.add(pt);     // simple shapes until the real table loads
    add(pt, cyl(.69, .69, .03, 56), C.white, 0, -.015); add(pt, cyl(.70, .73, .11, 56), mat(0xef9fb0), 0, -.075); const trim = add(pt, new T.TorusGeometry(.695, .008, 8, 64), C.gold, 0, -.012); trim.rotation.x = Math.PI/2;
    add(plainTable, cyl(.05, .07, TOP - .1), C.white, 0, (TOP - .1)/2); add(plainTable, cyl(.26, .30, .04), C.white, 0, .02);
    const load = (f, ok, no) => H.loadModel(f, ok, no || (() => {}));
    const box3 = o => new T.Box3().setFromObject(o);
    load(H.models + TABLE, m => { plain(m); const h = box3(m).max.y, R = box3(m).max.x; m.scale.set(.70/R, TOP/h, .70/R); root.add(m); plainTable.visible = false; });
    const DEEP = .282;      // chair depth: the seat stops just behind the twins' knees, so their legs hang free
    const chair = (x, z, turn, m, d) => { const g = new T.Group(); g.position.set(x, 0, z); g.rotation.y = turn; root.add(g); const bx = (w, h, d, a, b, c, k) => add(g, new T.BoxGeometry(w, h, d), k || m, a, b, c); const s = d.seat;
      bx(.48, .035, DEEP, 0, s - .0175, 0); [-1, 1].forEach(q => { bx(.08, s + .23, .035, q*.2, (s + .23)/2, .0175 - DEEP/2); bx(.035, s, .035, q*.222, s/2, DEEP/2 - .0175); });
      load(H.models + d.chair, c => { plain(c); c.scale.setScalar(6.71); while (g.children.length) g.remove(g.children[0]); g.add(c); }); return g; };      // the model file is the take-home size, 6.71 times smaller
    [[-.74, .66, 'astro'], [.74, .66, 'astri']].forEach(([x, z, w]) => chair(x, z, Math.PI + Math.atan2(x, z), C.white, TWINS[w]));

    /* everything that can be clicked: {kind, id, group} */
    const hits = [], pieces = {}, twins = {}, plates = [];
        function putPiece(id, make, real) {
      const d = GOODS[id], old = pieces[id]; if (old) old.forEach(g => { g.parent.remove(g); hits.splice(hits.findIndex(h => h.g === g), 1); });
      pieces[id] = d.at.map(([x, z, turn]) => { const g = new T.Group(); g.add(make()); const tier = d.on === 'low' || d.on === 'high'; g.position.set(x, 0, z + (tier ? GOODS.stand.at[0][1] : 0)); g.rotation.y = real ? d.front || 0 : turn; tableTop.add(g); hits.push({kind: 'piece', id, g}); return g; });
      if (id === 'saucer') plates.forEach(q => { while (q.children.length) q.remove(q.children[0]); q.add(make()); });
      settle();
    }
    /* set each cup and treat down on whatever is really under it: a saucer, or one of the two plates of the stand */
    const drop = new T.Raycaster(), from = new T.Vector3(), under = new T.Vector3(0, -1, 0), nrm = new T.Vector3();
    function settle() { root.updateMatrixWorld(true); const base = root.position.y + TOP;
      Object.keys(GOODS).forEach(id => { const d = GOODS[id]; if (!d.on || !pieces[id]) return; const below = d.on === 'plate' ? (pieces.saucer || []).concat(plates) : pieces.stand || [];
        pieces[id].forEach(g => { g.getWorldPosition(from); from.y = base + 1; drop.set(from, under);
          const ys = drop.intersectObjects(below, true).filter(h => h.face && nrm.copy(h.face.normal).transformDirection(h.object.matrixWorld).y > .5).map(h => h.point.y - base); if (ys.length) g.position.y = d.on === 'low' ? Math.min(...ys) : Math.max(...ys);
          if (!isFinite(g.position.y)) g.position.y = 0; }); }); }
    ['sandwich', 'cake'].forEach(id => { const q = new T.Group(); q.position.set(GOODS[id].at[0][0], 0, GOODS[id].at[0][1]); tableTop.add(q); plates.push(q); });     // a plate under each
    Object.keys(GOODS).forEach(id => {
      putPiece(id, () => { const g = new T.Group(); shapes[id](g); return fit(g, GOODS[id].size); });
      if (H.pieces === false) return;
      load(H.models + GOODS[id].model, m => { plain(m); putPiece(id, () => fit(m.clone(), GOODS[id].size), true); }, () => {});
    });
    /* The twins' eyes are part of their models: lids, eye white and an iris that glows. The glow gets softer as a visitor comes close. */
    const glows = [], here = new T.Vector3();
    function eyes(g, d, tall, pose) { const k = tall/g.scale.x; g.traverse(m => { if (m.isMesh && m.material.name === 'twin eyes') { m.material = m.material.clone(); m.renderOrder = 1; glows.push({m, g, y: tall*.89}); } });
      ((d.plainEyes || {})[pose] || []).forEach(p => { const e = new T.Mesh(new T.SphereGeometry(1, 20, 14), mat(0x050505, {roughness: .15})); e.position.set(p[0]*k, p[1]*k, p[2]*k); e.scale.set(.0082*k, .0082*k, .005*k); g.add(e); }); }
    Object.keys(TWINS).forEach(id => { const d = TWINS[id];
      const put = (m, S, sitting) => { const g = fit(plain(m), S.tall, true); g.position.set(d.x, 0, S.z); g.rotation.y = d.turn; root.add(g); twins[id] = {g, base: d.turn, t: 9}; hits.push({kind: 'twin', id, g});
        if (sitting) { const b = d.knee - DEEP/2; chair(d.x + Math.sin(d.turn)*b, S.z + Math.cos(d.turn)*b, d.turn, C.white, d); } eyes(g, d, S.tall, sitting ? 'sit' : 'stand'); };
      load(H.models + d.sit, m => put(m, SEATED, true), () => load(H.models + d.stand, m => put(m, STANDING, false), () => {})); });

    /* the framed video of the real twins */
    let film = null;
    const shown = CLIPS.filter(c => c.table); if (shown.length) { const g = new T.Group(); g.position.set(FRAME.at[0], 1.3, FRAME.at[1]); g.rotation.y = FRAME.turn; root.add(g); const W = FRAME.wide, h = FRAME.tall;
      add(g, new T.BoxGeometry(W + .1, h + .1, .05), C.gold, 0, 0, -.03); [-1, 1].forEach(q => add(g, new T.BoxGeometry(.05, 1.3, .05), C.gold, q*W*.4, -.65, -.05));
      const words = (text, w, k, size) => { const c = document.createElement('canvas'); c.width = 1024; c.height = Math.round(1024*k/w); const x = c.getContext('2d'); x.fillStyle = '#fff8ee'; x.fillRect(0, 0, c.width, c.height); x.fillStyle = '#b84a5c'; x.textAlign = 'center'; x.font = '700 ' + size + 'px Montserrat, Arial, sans-serif';
        const rows = []; let row = ''; text.split(' ').forEach(t => { if (row && x.measureText(row + ' ' + t).width > 940) { rows.push(row); row = t; } else row = row ? row + ' ' + t : t; }); rows.push(row); rows.forEach((t, i) => x.fillText(t, 512, c.height/2 + (i - (rows.length - 1)/2)*size*1.25 + size*.35)); const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; return new T.MeshBasicMaterial({map: t}); };
      const label = 'Click to meet the real twins', face = add(g, new T.PlaneGeometry(W, h), words(label, W, h, 64), 0, 0, .001);
      new T.TextureLoader().load(shown[0].poster, t => { const c = document.createElement('canvas'); c.width = 1024; c.height = Math.round(1024*h/W); const x = c.getContext('2d'); if (!x) return; x.drawImage(t.image, 0, 0, c.width, c.height);
        x.fillStyle = 'rgba(20,12,6,.72)'; x.beginPath(); x.arc(512, c.height*.42, 74, 0, Math.PI*2); x.fill(); x.fillRect(0, c.height - 92, 1024, 92); x.fillStyle = '#fff8ee'; x.beginPath(); x.moveTo(490, c.height*.42 - 38); x.lineTo(490, c.height*.42 + 38); x.lineTo(554, c.height*.42); x.fill(); x.textAlign = 'center'; x.font = '700 54px Montserrat, Arial, sans-serif'; x.fillText(label, 512, c.height - 27);
        const n = new T.CanvasTexture(c); n.encoding = T.sRGBEncoding; face.material.map = n; face.material.needsUpdate = true; });
      const wrap = document.createElement('div'); wrap.id = 'teaFilm'; wrap.setAttribute('role', 'dialog'); wrap.setAttribute('aria-modal', 'true'); wrap.setAttribute('aria-label', shown[0].title); wrap.innerHTML = '<div class="in"><div class="who"><span class="name"></span><button type="button">Close</button></div><div class="more"></div></div>'; document.body.appendChild(wrap);
      const shut = () => { if (player) { player.video.pause(); player.remove(); player = null; } wrap.style.display = 'none'; }; let player = null;
      wrap.querySelector('button').onclick = shut; wrap.addEventListener('click', e => { if (e.target === wrap) shut(); }); wrap.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') shut(); });
      const run = k => { if (player) { player.video.pause(); player.remove(); } player = filmPlayer(shown[k]); wrap.firstChild.insertBefore(player, more); wrap.querySelector('.name').textContent = shown[k].title; more.querySelectorAll('button').forEach((b, i) => b.setAttribute('aria-pressed', i === k)); const p = player.video.play(); if (p && p.catch) p.catch(() => {}); };
      const more = wrap.querySelector('.more'); if (shown.length > 1) shown.forEach((c, k) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = c.title; b.onclick = () => run(k); more.appendChild(b); });
      film = () => { hush(); if (document.pointerLockElement) document.exitPointerLock(); tip.style.display = 'none'; wrap.style.display = 'flex'; wrap.querySelector('button').focus(); run(0); };
      hits.push({kind: 'clip', id: 'clip', g}); }

    /* the little card on the table */
    { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext && c.getContext('2d');
      if (g) { g.fillStyle = '#fff8ee'; g.fillRect(0, 0, 512, 256); g.strokeStyle = '#d9b25a'; g.lineWidth = 12; g.strokeRect(12, 12, 488, 232); g.textAlign = 'center'; g.fillStyle = '#b84a5c'; g.font = '700 54px Montserrat, Arial, sans-serif'; g.fillText('Take our tea party home', 256, 108, 450); g.fillStyle = '#5a4a40'; g.font = '600 38px Montserrat, Arial, sans-serif'; g.fillText('Pretend tea and treats', 256, 180, 450);
        const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; const card = add(tableTop, new T.PlaneGeometry(.26, .13), new T.MeshBasicMaterial({map: t, side: T.DoubleSide}), .52, .075, -.02); card.rotation.set(-.2, -.35, 0); card.name = 'card'; } }

    /* ---------- the chat ---------- */
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    const box = document.createElement('div'); box.id = 'teaChat'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Tea party with the twins'); box.innerHTML = HTML; document.body.appendChild(box);
    const tip = document.createElement('div'); tip.id = 'teaTip'; document.body.appendChild(tip);
    const talk = {astri: {log: [], history: []}, astro: {log: [], history: []}}; let now = 'astri', isOpen = false, busy = false, sound = null;
    const hush = () => { if (sound) { sound.pause(); sound = null; } if (H.hush) H.hush(); };
    const draw = () => { const L = $('teaLog'); L.innerHTML = ''; talk[now].log.forEach(m => { const p = document.createElement('p'); p.className = m.who; p.textContent = m.text; L.appendChild(p); }); L.scrollTop = 1e6; };
    function speak(line, id) { talk[id].log.push({who: 'twin', text: line.text}); if (id === now) draw(); hush(); if (twins[id]) twins[id].t = 0;
      if (line.voice && (!H.voiceOn || H.voiceOn())) { sound = new Audio(line.voice); sound.play().catch(() => {}); } }
    function pick(id) { now = id; const w = WORDS[id]; hush(); $('teaName').textContent = w.name; $('teaName').style.color = w.color; box.querySelectorAll('#teaPick button').forEach(b => b.setAttribute('aria-pressed', b.dataset.twin === id));
      $('teaBuy').textContent = 'Buy ' + w.name; $('teaRentGo').textContent = 'Rent ' + w.name; $('teaIn').placeholder = 'Ask ' + w.name + ' something'; $('teaIn').setAttribute('aria-label', 'Ask ' + w.name + ' something'); $('teaRent').style.display = 'none';
      const A = $('teaAsks'); A.innerHTML = ''; w.asks.forEach(([q, a]) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = q; b.onclick = () => { talk[id].log.push({who: 'me', text: q}); speak(a, id); }; A.appendChild(b); });
      if (!talk[id].log.length) speak(w.hello, id); else { draw(); if (twins[id]) twins[id].t = 0; } }
    function open(id) { if (!isOpen) { isOpen = true; tip.style.display = 'none'; if (H.sit) H.sit(); box.style.display = 'block'; } pick(id || 'astri'); }
    function close() { if (!isOpen) return; isOpen = false; hush(); box.style.display = 'none'; if (H.stand) H.stand(); }
    $('teaLeave').onclick = close; box.querySelectorAll('#teaPick button').forEach(b => { b.onclick = () => { if (b.dataset.twin !== now) pick(b.dataset.twin); }; });
    $('teaBuy').onclick = () => { hush(); H.sale('twins', [WORDS[now].order]); }; $('teaSet').onclick = () => { hush(); H.sale('tea', []); };
    const show = (id, on) => { $(id).style.display = on ? 'flex' : 'none'; if (on) $(id).scrollIntoView({block: 'nearest'}); };
    $('teaTypeGo').onclick = () => { const on = $('teaTypeBox').style.display !== 'flex'; show('teaRent', false); show('teaTypeBox', on); $('teaTypeGo').setAttribute('aria-expanded', on); if (on) $('teaIn').focus(); };
    $('teaRentGo').onclick = () => { show('teaTypeBox', false); $('teaTypeGo').setAttribute('aria-expanded', false); show('teaRent', true); $('teaRentMsg').textContent = 'Rent ' + WORDS[now].name + ' for a party. Rentals start at $200 an hour. Leave your name and email and Dr. O will write back.'; $('teaRent').elements.name.focus(); };
    $('teaRent').onsubmit = async e => { e.preventDefault(); const f = e.target, b = f.querySelector('button'), m = $('teaRentMsg'); b.disabled = true; m.textContent = 'Sending...'; let r = {};
      try { r = await H.send({kind: 'contact', name: f.elements.name.value, email: f.elements.email.value, interest: 'Rent ' + WORDS[now].name + ' (Tea party)', notes: f.elements.notes.value, website: f.elements.website.value}); } catch (_) {}
      b.disabled = false; if (r.ok) f.reset(); m.textContent = r.ok ? 'Sent. Dr. O will write back to you by email.' : r.error || 'That did not go through. Please write to drterryoroszi@emerging-tech-lab.com.'; };
    $('teaTypeBox').onsubmit = async e => { e.preventDefault(); if (busy) return; const id = now, t = talk[id], q = $('teaIn').value.trim(); if (!q) return; $('teaIn').value = ''; hush();
      const wait = {who: 'twin', text: '\u2026'}; t.log.push({who: 'me', text: q}, wait); draw(); busy = true; let j = {}; try { j = await H.chat(id, q, t.history.slice(-10)); } catch (_) {}
      wait.text = j.reply || (j.limit ? WORDS[id].limit : j.note || WORDS[id].lost); if (j.reply) t.history.push({role: 'user', text: q}, {role: 'assistant', text: j.reply}); busy = false; if (twins[id]) twins[id].t = 0; if (now === id) draw(); };
    box.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') close(); });

    /* ---------- clicking in the 3D store ---------- */
    const ray = new T.Raycaster(), v = new T.Vector2(); const bx = new T.Box3(), at = new T.Vector3(), slim = new T.Vector3(-.04, 0, -.04); let down = null, over = null, looked = 0; ray.far = 7;
    function hitAt(x, y) { v.set(x/innerWidth*2 - 1, -(y/innerHeight)*2 + 1); ray.setFromCamera(v, H.camera); let best = null, d = 1e9;
      for (const h of hits) { const b = bx.setFromObject(h.g); if (h.kind === 'twin') b.expandByVector(slim); if (!ray.ray.intersectBox(b, at)) continue;      // the box first: it is quick
        const r = h.kind === 'twin' ? {distance: at.distanceTo(ray.ray.origin)} : ray.intersectObject(h.g, true)[0]; if (r && r.distance < d && r.distance < ray.far) { d = r.distance; best = h; } }
      return best; }
    const free = () => !H.free || H.free() || isOpen;
    function click(x, y) { if (!free()) return null; const h = hitAt(x, y); if (!h) return null; if (h.kind === 'clip') { film(); return h; } if (h.kind === 'twin') { if (isOpen && h.id === now) speak(WORDS[now].hello, now); else open(h.id); } else H.sale('tea', [GOODS[h.id].pick]); return h; }
    H.canvas.addEventListener('pointerdown', e => { down = {x: e.clientX, y: e.clientY, t: performance.now()}; });
    H.canvas.addEventListener('pointerup', e => { const d = down; down = null; if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 10 || performance.now() - d.t > 600) return; click(e.clientX, e.clientY); });
    H.canvas.addEventListener('pointermove', e => { if (e.pointerType === 'touch' || down || performance.now() - looked < 60) return; looked = performance.now(); const h = free() ? hitAt(e.clientX, e.clientY) : null; tip.style.display = h ? 'block' : 'none'; if (h || over) H.canvas.style.cursor = h ? 'pointer' : ''; over = h;
      if (h) { tip.textContent = h.kind === 'clip' ? 'Meet the real twins' : h.kind === 'twin' ? 'Talk to ' + WORDS[h.id].name : GOODS[h.id].name; tip.style.left = Math.max(90, Math.min(innerWidth - 90, e.clientX)) + 'px'; tip.style.top = e.clientY - 14 + 'px'; } });
    function tick(dt) { for (const e of glows) { e.g.getWorldPosition(here); here.y += e.y; e.m.material.emissiveIntensity = .55 + .45*Math.max(0, Math.min(1, (here.distanceTo(H.camera.position) - 1.2)/3.5)); }
      for (const id in pieces) pieces[id].forEach(g => { const k = over && over.g === g ? 1.12 : 1; g.scale.setScalar(g.scale.x + (k - g.scale.x)*Math.min(1, dt*10)); });
      if (!H.reduce) for (const id in twins) { const w = twins[id]; w.t += dt; w.g.rotation.y = w.base + (w.t < 1.6 ? Math.sin(w.t*7)*.07*(1 - w.t/1.6) : 0); } }
    return {open, close, click, tick, root, hits, get open_() { return isOpen; }};
  }
  window.TeaParty = {install, films, WORDS, GOODS, TWINS, CLIPS};
})();
