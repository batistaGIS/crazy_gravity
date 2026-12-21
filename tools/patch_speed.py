import sys
path = sys.argv[1]
s = open(path).read()


def rep(o, n, cnt=1):
    global s
    assert s.count(o) == cnt, (o[:90], s.count(o))
    s = s.replace(o, n)


# ---------- Datos: nivel velocidad aparte de la progresión ----------
rep('''const LEVELS = window.CG_LEVELS || [];''', '''const LEVELS = [...(window.CG_LEVELS || [])];
const NL = LEVELS.length;                       // niveles de la progresión (tutorial + 16)
const SPEED_LV = window.CG_SPEED ? (LEVELS.push(window.CG_SPEED), NL) : -1;
const PREVIEW_SPEED = true;                     // vista previa: se puede jugar aunque esté bloqueado
const STREAK_NEED = 3;                          // racha de niveles seguidos con rango A o S''')
for a, b in [
    ("if (P.passed && LI < LEVELS.length - 1) loadLevel(LI + 1); else reset(); }", "if (P.passed && LI < NL - 1) loadLevel(LI + 1); else if (LV.speed) openMenu(); else reset(); }"),
    ("else if (a === 'next') loadLevel(Math.min(LI + 1, LEVELS.length - 1));", "else if (a === 'next') loadLevel(Math.min(LI + 1, NL - 1));"),
    ("const nextLv = prog.lv[0] ? Math.min(prog.unlocked, LEVELS.length - 1) : 0;", "const nextLv = prog.lv[0] ? Math.min(prog.unlocked, NL - 1) : 0;"),
    ("' de ' + (LEVELS.length - 1) + ' · Grullas: '", "' de ' + (NL - 1) + ' · Grullas: '"),
    ("<b>' + (LEVELS.length + k) + '</b>", "<b>' + (NL + k) + '</b>"),
    ("pass = total >= LV.min, last = LI === LEVELS.length - 1;", "pass = total >= LV.min, last = LI === NL - 1;"),
    ("prog.unlocked = Math.max(prog.unlocked, Math.min(LI + 1, LEVELS.length - 1));", "if (!LV.speed) prog.unlocked = Math.max(prog.unlocked, Math.min(LI + 1, NL - 1));"),
    ("'Has superado los ' + (LEVELS.length - 1) + ' niveles.", "'Has superado los ' + (NL - 1) + ' niveles."),
    ("loadLevel(Math.min(prog.lv[0] ? prog.unlocked : 0, LEVELS.length - 1));", "loadLevel(Math.min(prog.lv[0] ? prog.unlocked : 0, NL - 1));"),
]:
    rep(a, b)
rep('''  $('lvGrid').innerHTML = LEVELS.map((L, i) => {''', '''  $('lvGrid').innerHTML = LEVELS.slice(0, NL).map((L, i) => {''')

# ---------- Física por nivel ----------
rep('''let NORMAL = 0, RELICS = 0, MAXS = 1;''', '''let NORMAL = 0, RELICS = 0, MAXS = 1;
let maxSpeedL = 640, thrustL = 1350, boostMaxL = 1050, rings = [], topSpeed = 0, zoom = 1, baseScale = 1;''')
rep('''  signs = LV.signs || [];''', '''  signs = LV.signs || [];
  const ph = LV.physics || {};
  maxSpeedL = ph.maxSpeed || MAX_SPEED; thrustL = ph.thrust || THRUST; boostMaxL = ph.boostMax || BOOST_MAX;
  rings = (LV.rings || []).map(r => ({ ...r, hit: false }));''')
rep('''  if (thrusting()) { P.vx += hx * THRUST * dt; P.vy += hy * THRUST * dt; }''', '''  if (thrusting()) { P.vx += hx * thrustL * dt; P.vy += hy * thrustL * dt; }''')
rep('''  const maxS = P.boost > 0 ? BOOST_MAX : MAX_SPEED;''', '''  const maxS = P.boost > 0 ? boostMaxL : maxSpeedL;''')
rep('''  particles = []; shards = []; trail = []; floats = []; weatherNow = { wind: 0, rain: 0 };''',
    '''  particles = []; shards = []; trail = []; floats = []; weatherNow = { wind: 0, rain: 0 }; topSpeed = 0;
  for (const r of rings) r.hit = false;''')

# Anillos de velocidad
rep('''  if (P.state === 'flying') for (const k of pickups)''', '''  if (P.state === 'flying') {
    topSpeed = Math.max(topSpeed, Math.hypot(P.vx, P.vy));
    for (const r of rings) if (!r.hit && Math.abs(P.x - r.x) < 34 && Math.abs(P.y - r.y) < r.r) hitRing(r);
  }
  if (P.state === 'flying') for (const k of pickups)''')
rep('''function floatText(x, y, text) {''', '''function hitRing(r) {
  r.hit = true;
  P.vx = Math.max(P.vx, 0) + 560; P.vy *= .5; P.boost = 1.1; shake = Math.max(shake, 5);
  window.CGAudio && CGAudio.boost();
  for (let i = 0; i < 26; i++) { const a = i / 26 * 7; spawn(r.x, r.y, Math.cos(a) * 60 - 300, Math.sin(a) * r.r * 3, .6, '#cff6ff', 3); }
  floatText(r.x, r.y - r.r - 14, '¡Turbo!');
}
function floatText(x, y, text) {''')

# ---------- Cámara: aleja el zoom con la velocidad ----------
rep('''  scale = isTouch ? Math.min(vh / 560, vw / 860) : Math.min(vh / 720, vw / 1000);''',
    '''  baseScale = isTouch ? Math.min(vh / 560, vw / 860) : Math.min(vh / 720, vw / 1000);
  scale = baseScale * zoom;''')
rep('''  let tx = P.x + P.vx * .35, ty = P.y + P.vy * .2;''', '''  const zt = LV && LV.speed && P.state === 'flying' ? 1 - clamp((Math.hypot(P.vx, P.vy) - 500) / 1000, 0, 1) * .28 : 1;
  zoom += (zt - zoom) * Math.min(1, dt * 2.5); scale = baseScale * zoom;
  let tx = P.x + P.vx * (LV && LV.speed ? .45 : .35), ty = P.y + P.vy * .2;''')

# ---------- Dibujo: anillos y líneas de velocidad ----------
rep('''  // Fenómenos de la expansión
  for (const z of zones) drawZone(z, vx0, vx1, vy0, vy1);''', '''  // Fenómenos de la expansión
  for (const z of zones) drawZone(z, vx0, vx1, vy0, vy1);
  // Anillos de velocidad
  for (const r of rings) {
    if (r.x < vx0 - 100 || r.x > vx1 + 100) continue;
    const a = r.hit ? .25 : 1, pulse = .5 + .5 * Math.sin(simT * 6 + r.x);
    ctx.globalCompositeOperation = 'lighter'; glow(GLOW_DASH, r.x, r.y, r.r * 1.6, (.35 + .15 * pulse) * a); ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = a; ctx.strokeStyle = '#cff6ff'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.ellipse(r.x, r.y, 16, r.r, 0, 0, 7); ctx.stroke();
    ctx.strokeStyle = 'rgba(207,246,255,.45)'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(r.x, r.y, 24 + pulse * 6, r.r + 10 + pulse * 6, 0, 0, 7); ctx.stroke();
    ctx.fillStyle = '#e6fbff';
    for (const o of [-14, 6]) { ctx.beginPath(); ctx.moveTo(r.x + o - 6, r.y - 12); ctx.lineTo(r.x + o + 8, r.y); ctx.lineTo(r.x + o - 6, r.y + 12); ctx.lineTo(r.x + o - 2, r.y); ctx.fill(); }
    ctx.globalAlpha = 1;
  }''')
rep('''  // Viñeta
  const vg =''', '''  // Líneas de velocidad (nivel velocidad)
  if (LV && LV.speed && P.state === 'flying') {
    const sp = Math.hypot(P.vx, P.vy), k = clamp((sp - 450) / 900, 0, 1);
    if (k > 0) {
      ctx.strokeStyle = `rgba(220,240,255,${.12 + k * .3})`; ctx.lineWidth = 1.5; ctx.beginPath();
      for (let i = 0; i < 46; i++) {
        const y = hash(i + 3) * vh, L = (60 + hash(i) * 160) * k * (vw / 1000);
        const x = vw - ((simT * (900 + hash(i + 1) * 900) * k + hash(i + 2) * vw) % (vw + L));
        ctx.moveTo(x, y); ctx.lineTo(x + L, y);
      }
      ctx.stroke();
    }
  }
  // Viñeta
  const vg =''')

# ---------- HUD: velocímetro ----------
rep('''<div id="items"></div></div>''', '''<div id="items"></div><div id="spd" hidden></div></div>''')
rep('''#lvl{''', '''#spd{font-family:"Cinzel",Georgia,serif;font-size:clamp(20px,3vw,28px);font-weight:700;color:#cff6ff;text-shadow:0 0 14px rgba(140,235,255,.7);font-variant-numeric:tabular-nums;margin-top:2px}
#lvl{''')
rep('''  updateTip();''', '''  updateTip();
  const sEl = $('spd');
  if (sEl.hidden !== !LV.speed) sEl.hidden = !LV.speed;
  if (LV.speed) { const kmh = Math.round(Math.hypot(P.vx, P.vy) * .35) + ' km/h'; if (sEl.textContent !== kmh) sEl.textContent = kmh; }''')
rep('''  const lt = lvLabel(LI) + (LI ? ' · ' + LV.name : '');''', '''  const lt = LV.speed ? 'Nivel velocidad' : lvLabel(LI) + (LI ? ' · ' + LV.name : '');''')
rep('''  const bt = (LV.tutorial ? 'Llega a la meta' : 'Mínimo ' + num(LV.min) + ' pts')''', '''  const bt = (LV.tutorial ? 'Llega a la meta' : LV.speed ? 'Sin mínimo: bate tu récord' : 'Mínimo ' + num(LV.min) + ' pts')''')

# ---------- Racha y desbloqueo ----------
rep('''  P.passed = pass;''', '''  P.passed = pass;
  let unlockedNow = false;
  if (!LV.tutorial && !LV.speed) {
    prog.streak = pass && (rank === 'S' || rank === 'A') ? (prog.streak || 0) + 1 : 0;
    if (prog.streak >= STREAK_NEED && !prog.speed) { prog.speed = 1; unlockedNow = true; }
    saveProg();
  }''')
rep('''  if (full) rows.push(['Colección completa', '', full]);''', '''  if (full) rows.push(['Colección completa', '', full]);
  if (LV.speed) rows.push(['Velocidad punta', Math.round(topSpeed * .35) + ' km/h', null]);''')
rep('''.map(r => '<span>' + r[0] + '</span><span>' + r[1] + '</span><span>+' + num(r[2]) + '</span>').join('')''',
    '''.map(r => '<span>' + r[0] + '</span><span>' + r[1] + '</span><span>' + (r[2] === null ? '' : '+' + num(r[2])) + '</span>').join('')''')
rep('''  if (LV.tutorial) {
    $('winTitle').textContent = 'Tutorial completado';''', '''  if (LV.speed) {
    $('winTitle').textContent = '¡Meta a toda velocidad!';
    need.className = 'need ok'; need.innerHTML = 'Velocidad punta: <b>' + Math.round(topSpeed * .35) + ' km/h</b>';
  } else if (LV.tutorial) {
    $('winTitle').textContent = 'Tutorial completado';''')
rep('''  $('winBest').innerHTML = msg.join(' · ');''', '''  if (unlockedNow) msg.unshift('<span class="rec">¡Racha de ' + STREAK_NEED + '! Has desbloqueado el nivel velocidad.</span>');
  else if (!LV.tutorial && !LV.speed && !prog.speed && prog.streak) msg.unshift('Racha: ' + prog.streak + ' de ' + STREAK_NEED + ' con rango A o S');
  $('winBest').innerHTML = msg.join(' · ');''')
rep('''  $('winBtns').innerHTML = pass && !last''', '''  $('winBtns').innerHTML = LV.speed
    ? '<button data-act="retry">Otra vez<span class="key"> (R)</span></button><button data-act="menu">Niveles</button>'
    : pass && !last''')
# romper el avión rompe la racha
rep('''  P.state = 'broken'; P.hp = 0; shake = 16; flash = 1; endTimer = 0;''', '''  P.state = 'broken'; P.hp = 0; shake = 16; flash = 1; endTimer = 0;
  if (!LV.tutorial && !LV.speed && prog.streak) { prog.streak = 0; saveProg(); }''')

# ---------- Menú: casilla del nivel velocidad ----------
rep('''  <div class="lvgrid" id="lvGrid"></div>
  <p class="sub" id="menuTot"></p>''', '''  <div class="lvgrid" id="lvGrid"></div>
  <div class="lvgrid" id="spdGrid"></div>
  <p class="sub" id="menuTot"></p>''')
rep('''.lv.next{''', '''#spdGrid{grid-template-columns:minmax(0,1fr)}
.card .lv.speed{flex-direction:row;align-items:center;gap:14px;min-height:58px;border-color:rgba(140,235,255,.6);background:linear-gradient(90deg,rgba(140,235,255,.14),transparent)}
.lv.speed b{color:#cff6ff;font-size:19px;white-space:nowrap}
.lv.speed .pv{font-size:12px;color:#cff6ff}
.lv.next{''')
rep('''  const done = Object.keys(prog.lv).filter(k => +k > 0).length;''', '''  if (SPEED_LV >= 0) {
    const open = !!prog.speed, rec = prog.lv[SPEED_LV];
    $('spdGrid').innerHTML = '<button class="lv speed" data-act="play" data-lv="' + SPEED_LV + '"' + (open || PREVIEW_SPEED ? '' : ' disabled') + '>'
      + '<b>» Nivel velocidad</b><small>' + (open ? (rec ? 'Récord: ' + num(rec.score) + ' pts · ' + rec.rank : 'Desbloqueado: pisa a fondo')
        : 'Bloqueado · encadena ' + STREAK_NEED + ' niveles seguidos con rango A o S (racha ' + (prog.streak || 0) + '/' + STREAK_NEED + ')')
      + (!open && PREVIEW_SPEED ? ' <span class="pv">· vista previa: jugable</span>' : '') + '</small></button>';
  }
  const done = Object.keys(prog.lv).filter(k => +k > 0 && +k < NL).length;''')

# ---------- Música ----------
rep('''  window.CGAudio && CGAudio.setLevel(i);''', '''  window.CGAudio && CGAudio.setLevel(i);
  if (!overlayOpen) window.CGAudio && CGAudio.setMode(LV.speed ? 'speed' : 'play');''')
rep('''  $('menuOv').classList.remove('on'); overlayOpen = false;
  window.CGAudio && CGAudio.setMode('play');''', '''  $('menuOv').classList.remove('on'); overlayOpen = false;
  window.CGAudio && CGAudio.setMode(LV && LV.speed ? 'speed' : 'play');''')
rep('''  if (window.CGAudio) CGAudio.thrust(''', '''  if (window.CGAudio && LV.speed) CGAudio.speedIntensity(overlayOpen ? 0 : P.state === 'flying' ? Math.hypot(P.vx, P.vy) / 1100 : P.state === 'ready' ? .12 : .05);
  if (window.CGAudio) CGAudio.thrust(''')
rep("usa el propulsor para cruzar 16 niveles", "usa el propulsor para cruzar, además de un nivel extra de velocidad pura, 16 niveles")
open(path, 'w').write(s)
print('ok')
