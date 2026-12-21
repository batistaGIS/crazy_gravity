import sys
path = sys.argv[1]
s = open(path).read()


def rep(o, n, cnt=1):
    global s
    assert s.count(o) == cnt, (o[:100], s.count(o))
    s = s.replace(o, n)


# ================= Datos: extras infinitos =================
rep('''const SPEED_LV = window.CG_SPEED ? (LEVELS.push(window.CG_SPEED), NL) : -1;
const PREVIEW_SPEED = true;                     // vista previa: se puede jugar aunque esté bloqueado
''', '''const EXTRAS = window.CG_EXTRAS || [];
const EX0 = NL;                                 // índice del primer nivel extra
const PREVIEW = true;                           // versión de prueba: todos los niveles y extras abiertos
const EXTRA_LIVES = 3;
function makeExtraLevel(e) {
  const v = e.world === 'v';
  return {
    name: e.name, extra: e.id, def: e, endless: 1, speed: e.id === 'speed' ? 1 : 0, vertical: v ? 1 : 0,
    w: v ? e.shaft : 1e7, start: v ? [e.shaft / 2, 184] : [165, 684], pad: v ? [e.shaft / 2 - 60, 200, 120, 40] : [110, 700, 120, 160],
    finish: null, blocks: [], movers: [], spikes: [], fans: [], orbs: [], pickups: [], zones: [], rings: [], par: 0, min: 0,
    physics: e.physics, signs: [{ x: -1e9, tmax: 7, d: e.tip, t: e.tip }],
  };
}
for (const e of EXTRAS) LEVELS.push(makeExtraLevel(e));
const canPlay = i => !LEVELS[i].endless || PREVIEW || ((prog.lives || {})[LEVELS[i].extra] || 0) > 0;
''')
rep('''let maxSpeedL = 640, thrustL = 1350, boostMaxL = 1050,''', '''let maxSpeedL = 640, thrustL = 1350, boostMaxL = 1050, turnMaxL = 6.2, gen = null,''')

# ================= Carga de nivel =================
rep('''  FINISH = { ...LV.finish };
  blocks = [
    { x: -200, y: GROUND_Y, w: WORLD_W + 400, h: 400, kind: 'ground' },
    { x: -200, y: -400, w: WORLD_W + 400, h: 400, kind: 'ceil' },
    { x: -400, y: -400, w: 400, h: 1800, kind: 'wall' },
    { x: WORLD_W, y: -400, w: 400, h: 1800, kind: 'wall' },
    { ...PAD, kind: 'pad' },''', '''  FINISH = LV.finish ? { ...LV.finish } : null;
  blocks = LV.vertical ? [
    { x: -400, y: -400, w: WORLD_W + 800, h: 400, kind: 'ceil' },
    { x: -400, y: -400, w: 400, h: 1e8, kind: 'wall' },
    { x: WORLD_W, y: -400, w: 400, h: 1e8, kind: 'wall' },
    { ...PAD, kind: 'pad' },
  ] : [
    { x: -200, y: GROUND_Y, w: WORLD_W + 400, h: 400, kind: 'ground' },
    { x: -200, y: -400, w: WORLD_W + 400, h: 400, kind: 'ceil' },
    { x: -400, y: -400, w: 400, h: 1800, kind: 'wall' },
    { x: WORLD_W, y: -400, w: 400, h: 1800, kind: 'wall' },
    { ...PAD, kind: 'pad' },''')
rep('''  maxSpeedL = ph.maxSpeed || MAX_SPEED; thrustL = ph.thrust || THRUST; boostMaxL = ph.boostMax || BOOST_MAX;''',
    '''  maxSpeedL = ph.maxSpeed || MAX_SPEED; thrustL = ph.thrust || THRUST; boostMaxL = ph.boostMax || BOOST_MAX; turnMaxL = ph.turn || TURN_MAX;''')
rep('''  MAXS = pickups.reduce((a, k) => a + PTS[k.t], 0) + 100 * HP_PTS + FULL_BONUS + LV.par * 50;''',
    '''  MAXS = pickups.reduce((a, k) => a + PTS[k.t], 0) + 100 * HP_PTS + FULL_BONUS + (LV.par || 0) * 50;''')
rep('''  if (!overlayOpen) window.CGAudio && CGAudio.setMode(LV.speed ? 'speed' : 'play');''',
    '''  if (!overlayOpen) window.CGAudio && CGAudio.setMode(musicMode());''')
rep('''function hideHint() {}''', '''function hideHint() {}
const musicMode = () => LV && LV.extra ? LV.def.music : 'play';

// ====== Mundo infinito de los niveles extra ======
function rng32(seed) {
  let a = seed >>> 0;
  return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
function buildEndless() {
  blocks = blocks.filter(b => b.kind);
  movers = []; spikes = []; fans = []; orbs = []; pickups = []; zones = []; rings = [];
  gen = { r: rng32((Math.random() * 4294967295) >>> 0), n: 0, next: LV.vertical ? 560 : 1100, tick: 0 };
  pickups.push(LV.vertical ? { t: 'dash', x: LV.w / 2 + 160, y: 380, taken: false } : { t: 'dash', x: 700, y: 520, taken: false });
  extendWorld();
}
function extendWorld() {
  if (!gen || !LV.endless) return;
  const pos = LV.vertical ? P.y : P.x;
  while (gen.next < pos + (LV.vertical ? 2800 : 3800)) {
    const d = clamp((gen.next - 1000) / LV.def.ramp, 0, 1);
    const c = LV.def.chunk(gen.next, d, gen.r, gen.n++);
    for (const b of c.blocks) blocks.push({ x: b[0], y: b[1], w: b[2], h: b[3] });
    for (const sp of c.spikes) spikes.push({ ...sp });
    for (const o of c.orbs) orbs.push({ amp: 0, speed: 1, ph: 0, ...o, base: o.y, bx: o.x });
    for (const f of c.fans) fans.push({ ...f, a: 0 });
    for (const z of c.zones) zones.push({ ...z });
    for (const r of c.rings) rings.push({ ...r, hit: false });
    for (const k of c.pickups) pickups.push({ ...k, taken: false });
    gen.next += c.len;
  }
  if (++gen.tick % 120) return;   // limpieza una vez por segundo
  const cut = pos - 2500, V = LV.vertical;
  const keep = (x, y, ext) => (V ? y + ext : x + ext) > cut;
  blocks = blocks.filter(b => b.kind || keep(b.x, b.y, V ? b.h : b.w));
  spikes = spikes.filter(sp => keep(sp.x, sp.y || 0, V ? 60 : sp.w));
  zones = zones.filter(z => keep(z.x, z.y, V ? z.h || 800 : z.w || 800));
  orbs = orbs.filter(o => keep(o.x, o.y, 400)); fans = fans.filter(f => keep(f.x, f.y, 400));
  rings = rings.filter(r => keep(r.x, r.y, 200)); pickups = pickups.filter(k => keep(k.x, k.y, 200));
}''')
rep('''  P = { x: START.x, y: START.y, vx: 0, vy: 0, a: -0.35, av: 0, flip: 1, hp: 100, state: 'ready',
        shield: false, dash: false, dashCd: 0, boost: 0, inv: 0 };''', '''  P = { x: START.x, y: START.y, vx: 0, vy: 0, a: LV && LV.vertical ? 1.25 : -0.35, av: 0, flip: 1, hp: 100, state: 'ready',
        shield: false, dash: false, dashCd: 0, boost: 0, inv: 0,
        dist: 0, trickPts: 0, tricks: 0, combo: 0, lastRing: -9, spin: 0, spinT: 0, prevA: 0 };''')
rep('''  cam.x = START.x + 300; cam.y = START.y - 150;''', '''  cam.x = START.x + (LV && LV.vertical ? 0 : 300); cam.y = START.y + (LV && LV.vertical ? 250 : -150);
  if (LV && LV.endless) buildEndless();''')

# ================= Entrada =================
rep('''  else if (e.code === 'KeyR' && !menuOpen()) reset();''', '''  else if (e.code === 'KeyR' && !menuOpen()) { if (canPlay(LI)) reset(); else openMenu(); }''')
rep('''    if (P.state === 'won') { if (P.passed && LI < NL - 1) loadLevel(LI + 1); else if (LV.speed) openMenu(); else reset(); }
    else if (P.state === 'broken') reset();''', '''    if (P.state === 'won') { if (P.passed && LI < NL - 1) loadLevel(LI + 1); else reset(); }
    else if (P.state === 'broken') { if (canPlay(LI)) reset(); else openMenu(); }''')
rep('''  if (a === 'retry') reset();''', '''  if (a === 'retry') { if (canPlay(LI)) reset(); else openMenu(); }''')

# ================= Menú =================
rep('''    const rec = prog.lv[i], locked = i > prog.unlocked;''', '''    const rec = prog.lv[i], locked = !PREVIEW && i > prog.unlocked;''')
s_start = s.index('  if (SPEED_LV >= 0) {')
s_end = s.index("  const done = Object.keys(prog.lv)", s_start)
s = s[:s_start] + '''  const lives = prog.lives || {};
  $('spdGrid').innerHTML = EXTRAS.map((e, k) => {
    const i = EX0 + k, L = lives[e.id] || 0, rec = prog.lv[i], open = PREVIEW || L > 0;
    return '<button class="lv speed" data-act="play" data-lv="' + i + '"' + (open ? '' : ' disabled') + '>'
      + '<b>» ' + e.name + '</b><small>' + (L > 0 ? 'Vidas: ' + '●'.repeat(L) + '○'.repeat(Math.max(0, EXTRA_LIVES - L)) : 'Se abre con una racha de ' + STREAK_NEED)
      + (rec ? '<br>Récord: ' + num(rec.score) + ' pts · ' + num(rec.dist || 0) + ' m' : '')
      + (PREVIEW && L <= 0 ? '<br><span class="pv">Versión de prueba: abierto</span>' : '') + '</small></button>';
  }).join('');
''' + s[s_end:]
rep('''  $('menuTot').textContent = 'Niveles superados: ' + done + ' de ' + (NL - 1) + ' · Grullas: ' + cranes + ' de ' + cranesMax;''',
    '''  $('menuTot').textContent = 'Niveles superados: ' + done + ' de ' + (NL - 1) + ' · Grullas: ' + cranes + ' de ' + cranesMax
    + (EXTRAS.length ? ' · Racha: ' + (prog.streak || 0) + '/' + STREAK_NEED + ' (próximo extra: ' + EXTRAS[(prog.extraNext || 0) % EXTRAS.length].name + ')' : '');''')
rep('''  window.CGAudio && CGAudio.setMode(LV && LV.speed ? 'speed' : 'play');''', '''  window.CGAudio && CGAudio.setMode(musicMode());''')
rep('''#spdGrid{grid-template-columns:minmax(0,1fr)}
.card .lv.speed{flex-direction:row;align-items:center;gap:14px;min-height:58px;''', '''#spdGrid{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}
.card .lv.speed{gap:2px;min-height:58px;''')

# ================= Física y giro =================
rep('''  const want = tgt === null ? 0 : clamp(wrap(tgt - P.a) * gain, -TURN_MAX, TURN_MAX);''',
    '''  const want = tgt === null ? 0 : clamp(wrap(tgt - P.a) * gain, -turnMaxL, turnMaxL);''')
rep('''  for (const o of orbs) if (o.amp) o.y = o.base + Math.sin(simT * o.speed + o.ph) * o.amp;''',
    '''  for (const o of orbs) {
    if (o.amp) o.y = o.base + Math.sin(simT * o.speed + o.ph) * o.amp;
    if (o.ax) o.x = o.bx + Math.sin(simT * o.speed + o.ph) * o.ax;
  }''')
rep('''  runTime += dt;
  P.dashCd =''', '''  runTime += dt;
  if (LV.endless) {
    P.dist = Math.max(P.dist, LV.vertical ? P.y - START.y : P.x - START.x);
    const dd = clamp(P.dist / LV.def.ramp, 0, 1), ph = LV.def.physics;
    maxSpeedL = ph.maxSpeed + ph.grow * dd; boostMaxL = ph.boostMax + ph.grow * dd;
    extendWorld();
    // loopings: una vuelta completa del avión en menos de 3 s
    if (LV.extra === 'acro') {
      P.spin += wrap(P.a - P.prevA); P.spinT += dt;
      if (Math.abs(P.spin) >= Math.PI * 2) {
        P.spin -= Math.sign(P.spin) * Math.PI * 2; P.spinT = 0; P.tricks++; P.trickPts += 600;
        floatText(P.x, P.y - 40, '¡Looping! +600'); flash = Math.max(flash, .2);
        window.CGAudio && CGAudio.pickup('shield');
      } else if (P.spinT > 3) { P.spin = 0; P.spinT = 0; }
    }
  }
  P.prevA = P.a;
  P.dashCd =''')
rep('''    for (const r of rings) if (!r.hit && Math.abs(P.x - r.x) < 34 && Math.abs(P.y - r.y) < r.r) hitRing(r);''',
    '''    for (const r of rings) if (!r.hit && (LV.vertical ? Math.abs(P.y - r.y) < 34 && Math.abs(P.x - r.x) < r.r : Math.abs(P.x - r.x) < 34 && Math.abs(P.y - r.y) < r.r)) hitRing(r);''')
rep('''  if (P.state === 'flying' &&
      P.x > FINISH.x''', '''  if (P.state === 'flying' && FINISH &&
      P.x > FINISH.x''')
rep('''function hitRing(r) {
  r.hit = true;
  P.vx = Math.max(P.vx, 0) + 560; P.vy *= .5; P.boost = 1.1; shake = Math.max(shake, 5);''', '''function hitRing(r) {
  r.hit = true;
  const b = r.boost === undefined ? 560 : r.boost;
  if (r.combo) {        // acrobacia: empujón en la dirección del vuelo y combo
    const sp = Math.hypot(P.vx, P.vy) || 1; P.vx += P.vx / sp * b; P.vy += P.vy / sp * b; P.boost = .5;
    P.combo = runTime - P.lastRing < 1.8 ? P.combo + 1 : 1; P.lastRing = runTime;
    const pts = 100 * P.combo; P.trickPts += pts; P.tricks++;
    floatText(r.x, r.y - r.r - 14, (P.combo > 1 ? 'Combo ×' + P.combo + ' · ' : '') + '+' + pts);
    window.CGAudio && CGAudio.ring(P.combo);
    for (let i = 0; i < 18; i++) { const a = i / 18 * 7; spawn(r.x, r.y, Math.cos(a) * 200, Math.sin(a) * 200, .5, '#cff6ff', 2.5); }
    return;
  }
  if (LV.vertical) { P.vy = Math.max(P.vy, 0) + b; P.vx *= .5; } else { P.vx = Math.max(P.vx, 0) + b; P.vy *= .5; }
  P.boost = 1.1; shake = Math.max(shake, 5);
  if (LV.endless) { P.trickPts += 50; P.tricks++; }''')

# ================= Espinas con altura propia =================
rep('''  for (const s of spikes)
    if (P.x > s.x - R && P.x < s.x + s.w + R && (s.top ? P.y - R < SPIKE_H - 6 : P.y + R > GROUND_Y - SPIKE_H + 6)) return hazardHit(0, s.top ? 1 : -1);''',
    '''  for (const s of spikes) {
    if (P.x <= s.x - R || P.x >= s.x + s.w + R) continue;
    const by = s.y !== undefined ? s.y : s.top ? 0 : GROUND_Y;
    if (s.top ? P.y - R < by + SPIKE_H - 6 && P.y > by - 20 : P.y + R > by - SPIKE_H + 6 && P.y < by + 20) return hazardHit(0, s.top ? 1 : -1);
  }''')
rep('''    if (s.x + s.w < vx0 || s.x > vx1) continue;
    const top = !!s.top, by = top ? 0 : GROUND_Y, dir = top ? 1 : -1;''', '''    if (s.x + s.w < vx0 || s.x > vx1) continue;
    const top = !!s.top, by = s.y !== undefined ? s.y : top ? 0 : GROUND_Y, dir = top ? 1 : -1;
    if (by < vy0 - 60 || by > vy1 + 60) continue;''')

# ================= Fin del recorrido en los extras =================
rep('''  if (!LV.tutorial && !LV.speed && prog.streak) { prog.streak = 0; saveProg(); }''',
    '''  if (!LV.tutorial && !LV.endless && prog.streak) { prog.streak = 0; saveProg(); }
  if (LV.endless) endRun();''')
rep('''function win() {''', '''function endRun() {
  const e = LV.def, dist = Math.max(0, Math.round(P.dist / 10));
  const distPts = dist * 5, relicPts = gotRelics * PTS.relic, itemPts = pickPts - relicPts, trick = P.trickPts;
  const total = distPts + itemPts + relicPts + trick;
  const rank = total >= e.ranks[0] ? 'S' : total >= e.ranks[1] ? 'A' : total >= e.ranks[2] ? 'B' : 'C';
  prog.lives = prog.lives || {};
  if (!PREVIEW && prog.lives[e.id] > 0) prog.lives[e.id]--;
  const prev = prog.lv[LI], isRec = !prev || total > prev.score;
  prog.lv[LI] = isRec ? { score: total, rank, dist: Math.max(dist, prev ? prev.dist || 0 : 0) } : { ...prev, dist: Math.max(dist, prev.dist || 0) };
  saveProg();
  const rows = [
    ['Distancia', num(dist) + ' m', distPts], ['Premios', String(gotItems), itemPts], ['Grullas de papel', String(gotRelics), relicPts],
    [e.id === 'acro' ? 'Acrobacias' : 'Anillos', String(P.tricks), trick],
    ['Velocidad punta', Math.round(topSpeed * .35) + ' km/h', null], ['Tiempo de vuelo', fmt(runTime), null],
  ];
  $('winRows').innerHTML = rows.map(r => '<span>' + r[0] + '</span><span>' + r[1] + '</span><span>' + (r[2] === null ? '' : '+' + num(r[2])) + '</span>').join('')
    + '<span class="tot">Total</span><span class="tot"></span><span class="tot">' + num(total) + '</span>';
  $('winScore').textContent = num(total);
  const rk = $('winRank'); rk.className = rank; rk.innerHTML = '<i>' + rank + '</i>';
  $('winTitle').textContent = 'Fin del vuelo · ' + e.name;
  const need = $('winNeed'); need.className = 'need ok';
  need.innerHTML = 'Has llegado a <b>' + num(dist) + ' m</b>';
  const L = prog.lives[e.id] || 0, again = canPlay(LI);
  const msg = [isRec && prev ? '<span class="rec">¡Nuevo récord!</span>' : prev ? 'Récord: ' + num(prev.score) + ' pts · ' + num(prev.dist || 0) + ' m' : ''];
  msg.push(PREVIEW ? 'Versión de prueba: vidas ilimitadas' : L > 0 ? 'Te quedan ' + L + (L === 1 ? ' vida' : ' vidas') : 'Sin vidas: encadena otra racha de ' + STREAK_NEED + ' para volver');
  $('winBest').innerHTML = msg.filter(Boolean).join(' · ');
  $('winBtns').innerHTML = again
    ? '<button data-act="retry">Otra vida<span class="key"> (R)</span></button><button data-act="menu">Niveles</button>'
    : '<button data-act="menu">Seguir con los niveles</button>';
  P.passed = false;
}

function win() {''')
rep('''    if (endTimer > .7) $(P.state === 'won' ? 'winOv' : 'loseOv').classList.add('on');''',
    '''    if (endTimer > (LV.endless ? 1 : .7)) $(P.state === 'won' || LV.endless ? 'winOv' : 'loseOv').classList.add('on');''')
rep('''    if (s.y > GROUND_Y - 6) { s.y = GROUND_Y - 6;''', '''    if (!LV.vertical && s.y > GROUND_Y - 6) { s.y = GROUND_Y - 6;''')

# ================= Rachas: desbloqueo en cadena con 3 vidas =================
rep('''  let unlockedNow = false;
  if (!LV.tutorial && !LV.speed) {
    prog.streak = pass && (rank === 'S' || rank === 'A') ? (prog.streak || 0) + 1 : 0;
    if (prog.streak >= STREAK_NEED && !prog.speed) { prog.speed = 1; unlockedNow = true; }
    saveProg();
  }''', '''  let unlockedNow = -1;
  if (!LV.tutorial && !LV.endless) {
    prog.streak = pass && (rank === 'S' || rank === 'A') ? (prog.streak || 0) + 1 : 0;
    if (prog.streak >= STREAK_NEED && EXTRAS.length) {
      const k = (prog.extraNext || 0) % EXTRAS.length;
      prog.lives = prog.lives || {}; prog.lives[EXTRAS[k].id] = EXTRA_LIVES;
      prog.extraNext = k + 1; prog.streak = 0; unlockedNow = EX0 + k;
    }
    saveProg();
  }''')
rep('''  if (unlockedNow) msg.unshift('<span class="rec">¡Racha de ' + STREAK_NEED + '! Has desbloqueado el nivel velocidad.</span>');
  else if (!LV.tutorial && !LV.speed && !prog.speed && prog.streak) msg.unshift('Racha: ' + prog.streak + ' de ' + STREAK_NEED + ' con rango A o S');''',
    '''  if (unlockedNow >= 0) msg.unshift('<span class="rec">¡Racha de ' + STREAK_NEED + '! Nivel extra «' + LEVELS[unlockedNow].name + '» con ' + EXTRA_LIVES + ' vidas.</span>');
  else if (!LV.tutorial && prog.streak) msg.unshift('Racha: ' + prog.streak + ' de ' + STREAK_NEED + ' con rango A o S');''')
rep('''  $('winBtns').innerHTML = LV.speed
    ? '<button data-act="retry">Otra vez<span class="key"> (R)</span></button><button data-act="menu">Niveles</button>'
    : pass && !last''', '''  $('winBtns').innerHTML = (unlockedNow >= 0 ? '<button data-act="play" data-lv="' + unlockedNow + '">» Jugar ' + LEVELS[unlockedNow].name + '</button>' : '')
    + (pass && !last''')
rep('''    : '<button data-act="retry">' + (pass ? 'Repetir' : 'Reintentar') + '<span class="key"> (R)</span></button><button data-act="menu">Niveles</button>';''',
    '''    : '<button data-act="retry">' + (pass ? 'Repetir' : 'Reintentar') + '<span class="key"> (R)</span></button><button data-act="menu">Niveles</button>');''')

# ================= Cámara =================
rep('''  const zt = LV && LV.speed && P.state === 'flying' ? 1 - clamp((Math.hypot(P.vx, P.vy) - 500) / 1000, 0, 1) * .28 : 1;
  zoom += (zt - zoom) * Math.min(1, dt * 2.5); scale = baseScale * zoom;
  let tx = P.x + P.vx * (LV && LV.speed ? .45 : .35), ty = P.y + P.vy * .2;
  if (P.state === 'ready') tx = P.x + viewW * .25;''', '''  const zt = LV && LV.endless && P.state === 'flying' ? 1 - clamp((Math.hypot(P.vx, P.vy) - 500) / 1000, 0, 1) * .28 : 1;
  zoom += (zt - zoom) * Math.min(1, dt * 2.5); scale = baseScale * zoom;
  let tx = P.x + P.vx * (LV && LV.endless ? .45 : .35), ty = P.y + P.vy * (LV && LV.vertical ? .45 : .2);
  if (P.state === 'ready') { if (LV && LV.vertical) ty = P.y + viewH * .25; else tx = P.x + viewW * .25; }''')
rep('''  cam.y = viewH >= maxY - minY ? (minY + maxY) / 2 : clamp(cam.y, minY + viewH / 2, maxY - viewH / 2);''',
    '''  if (LV && LV.vertical) cam.y = Math.max(cam.y, -60 + viewH / 2);
  else cam.y = viewH >= maxY - minY ? (minY + maxY) / 2 : clamp(cam.y, minY + viewH / 2, maxY - viewH / 2);''')

# ================= Dibujo =================
rep('''function drawBackground() {
  const g = ctx.createLinearGradient(0, 0, 0, vh);''', '''function drawShaft() {
  const g = ctx.createLinearGradient(0, 0, 0, vh);
  g.addColorStop(0, '#0b1326'); g.addColorStop(.5, '#14244a'); g.addColorStop(1, '#0a1020');
  ctx.fillStyle = g; ctx.fillRect(0, 0, vw, vh);
  for (const [f, col, seed, inset] of [[.25, '#16244a', 3, .14], [.5, '#0f1932', 9, .05]]) {
    const k = scale * (.5 + .5 * f);
    ctx.fillStyle = col;
    for (const side of [-1, 1]) {
      ctx.beginPath(); const ex = side < 0 ? 0 : vw; ctx.moveTo(ex, -40);
      for (let sy = -40; sy <= vh + 40; sy += 20) {
        const wy = (sy - vh / 2) / k + cam.y * f;
        const depth = vw * inset + (Math.sin(wy * .004 + seed) * .5 + .5) * vw * .07 + hash(Math.floor(wy / 50) + seed + (side > 0 ? 50 : 0)) * 34 * k;
        ctx.lineTo(side < 0 ? depth : vw - depth, sy);
      }
      ctx.lineTo(ex, vh + 40); ctx.closePath(); ctx.fill();
    }
  }
  const fg = ctx.createLinearGradient(0, 0, 0, vh);
  fg.addColorStop(0, 'rgba(90,130,200,.12)'); fg.addColorStop(.5, 'rgba(90,130,200,0)'); fg.addColorStop(1, 'rgba(90,130,200,.12)');
  ctx.fillStyle = fg; ctx.fillRect(0, 0, vw, vh);
}
function drawBackground() {
  if (LV && LV.vertical) return drawShaft();
  const g = ctx.createLinearGradient(0, 0, 0, vh);''')
rep('''  // Meta: arco de piedra con luz
  const F = FINISH, fcx = F.x + F.w / 2;''', '''  // Meta: arco de piedra con luz
  if (FINISH) {
  const F = FINISH, fcx = F.x + F.w / 2;''')
rep('''  ctx.fillText('META', fcx, F.y + F.h / 2 + 9);
''', '''  ctx.fillText('META', fcx, F.y + F.h / 2 + 9);
  }
''')
rep('''    } else if (b.kind === 'ceil' || b.kind === 'wall') {
      ctx.fillStyle = '#090e1b'; ctx.fillRect(b.x, b.y, b.w, b.h);''', '''    } else if (b.kind === 'ceil' || b.kind === 'wall') {
      ctx.fillStyle = '#090e1b';
      if (b.kind === 'wall') {
        const y0 = Math.max(b.y, vy0), y1 = Math.min(b.y + b.h, vy1);
        if (y1 > y0) {
          ctx.fillRect(b.x, y0, b.w, y1 - y0);
          if (LV.vertical) { // borde rocoso del pozo
            const ex = b.x < 0 ? b.x + b.w : b.x, dir = b.x < 0 ? 1 : -1;
            ctx.beginPath(); ctx.moveTo(ex, y0);
            for (let y = Math.floor(y0 / 40) * 40; y < y1 + 40; y += 40) ctx.lineTo(ex + dir * (4 + hash(y + ex) * 14), y);
            ctx.lineTo(ex, y1 + 40); ctx.closePath(); ctx.fill();
            ctx.strokeStyle = 'rgba(130,160,215,.35)'; ctx.lineWidth = 1.5; ctx.stroke();
          }
        }
      } else ctx.fillRect(b.x, b.y, b.w, b.h);''')
rep('''    } else if (b.x + b.w > vx0 && b.x < vx1) drawRock(b.x, b.y, b.w, b.h);''',
    '''    } else if (b.x + b.w > vx0 && b.x < vx1 && b.y + b.h > vy0 && b.y < vy1) drawRock(b.x, b.y, b.w, b.h);''')
# anillos: orientación según el mundo
rep('''    ctx.globalAlpha = a; ctx.strokeStyle = '#cff6ff'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.ellipse(r.x, r.y, 16, r.r, 0, 0, 7); ctx.stroke();
    ctx.strokeStyle = 'rgba(207,246,255,.45)'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(r.x, r.y, 24 + pulse * 6, r.r + 10 + pulse * 6, 0, 0, 7); ctx.stroke();
    ctx.fillStyle = '#e6fbff';
    for (const o of [-14, 6]) { ctx.beginPath(); ctx.moveTo(r.x + o - 6, r.y - 12); ctx.lineTo(r.x + o + 8, r.y); ctx.lineTo(r.x + o - 6, r.y + 12); ctx.lineTo(r.x + o - 2, r.y); ctx.fill(); }
    ctx.globalAlpha = 1;''', '''    if (r.y < vy0 - 100 || r.y > vy1 + 100) continue;
    ctx.save(); ctx.translate(r.x, r.y); if (LV.vertical) ctx.rotate(Math.PI / 2);
    ctx.globalAlpha = a; ctx.strokeStyle = r.combo ? '#e4dcff' : '#cff6ff'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.ellipse(0, 0, 16, r.r, 0, 0, 7); ctx.stroke();
    ctx.strokeStyle = 'rgba(207,246,255,.45)'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(0, 0, 24 + pulse * 6, r.r + 10 + pulse * 6, 0, 0, 7); ctx.stroke();
    ctx.fillStyle = '#e6fbff';
    for (const o of [-14, 6]) { ctx.beginPath(); ctx.moveTo(o - 6, -12); ctx.lineTo(o + 8, 0); ctx.lineTo(o - 6, 12); ctx.lineTo(o - 2, 0); ctx.fill(); }
    ctx.restore(); ctx.globalAlpha = 1;''')
# polvo luminoso en mosaico para mundos infinitos
rep('''    const x = m.x + Math.sin(simT * .25 + m.ph) * 34, y = m.y + Math.sin(simT * .4 + m.ph * 1.3) * 24;''',
    '''    let bx = m.x, by = m.y;
    if (LV.endless) { if (LV.vertical) by += Math.round((cam.y - m.y) / 3000) * 3000; else bx += Math.round((cam.x - m.x) / 3000) * 3000; }
    const x = bx + Math.sin(simT * .25 + m.ph) * 34, y = by + Math.sin(simT * .4 + m.ph * 1.3) * 24;''')
rep('''  motes = Array.from({ length: Math.round(WORLD_W / 37) }, (_, i) => ({
    x: hash(i + .1 + LI) * WORLD_W, y: 40 + hash(i + .7 + LI) * 780,''', '''  motes = Array.from({ length: LV.endless ? 110 : Math.round(WORLD_W / 37) }, (_, i) => ({
    x: hash(i + .1 + LI) * (LV.endless && !LV.vertical ? 3000 : WORLD_W), y: LV.vertical ? hash(i + .7 + LI) * 3000 : 40 + hash(i + .7 + LI) * 780,''')
rep('''  lanterns = [];
  for (let x = 700''', '''  lanterns = [];
  if (LV.endless) return;
  for (let x = 700''')
# líneas de velocidad en todos los extras (verticales en caída libre)
rep('''  if (LV && LV.speed && P.state === 'flying') {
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
  }''', '''  if (LV && LV.endless && P.state === 'flying') {
    const sp = Math.hypot(P.vx, P.vy), k = clamp((sp - 450) / 900, 0, 1);
    if (k > 0) {
      ctx.strokeStyle = `rgba(220,240,255,${.12 + k * .3})`; ctx.lineWidth = 1.5; ctx.beginPath();
      for (let i = 0; i < 46; i++) {
        const v = simT * (900 + hash(i + 1) * 900) * k;
        if (LV.vertical) {
          const x = hash(i + 3) * vw, L = (60 + hash(i) * 160) * k * (vh / 700);
          const y = vh - ((v + hash(i + 2) * vh) % (vh + L));
          ctx.moveTo(x, y); ctx.lineTo(x, y + L);
        } else {
          const y = hash(i + 3) * vh, L = (60 + hash(i) * 160) * k * (vw / 1000);
          const x = vw - ((v + hash(i + 2) * vw) % (vw + L));
          ctx.moveTo(x, y); ctx.lineTo(x + L, y);
        }
      }
      ctx.stroke();
    }
  }''')
rep('''  // Indicador de meta fuera de pantalla
  const fx = FINISH.x + FINISH.w / 2, fy = FINISH.y + FINISH.h / 2;''', '''  // Indicador de meta fuera de pantalla
  if (FINISH) {
  const fx = FINISH.x + FINISH.w / 2, fy = FINISH.y + FINISH.h / 2;''')
rep('''    ctx.fillText('META · ' + dist + ' m', clamp(ax, 56, vw - 56), ay + (ay > vh / 2 ? -34 : 42));
  }''', '''    ctx.fillText('META · ' + dist + ' m', clamp(ax, 56, vw - 56), ay + (ay > vh / 2 ? -34 : 42));
  }
  }''')

# ================= HUD =================
rep('''  if (sEl.hidden !== !LV.speed) sEl.hidden = !LV.speed;
  if (LV.speed) { const kmh = Math.round(Math.hypot(P.vx, P.vy) * .35) + ' km/h'; if (sEl.textContent !== kmh) sEl.textContent = kmh; }
  $('items').textContent = 'Premios ' + gotItems + '/' + NORMAL + ' · Grullas ' + gotRelics + '/' + RELICS;''', '''  if (sEl.hidden !== !LV.endless) sEl.hidden = !LV.endless;
  if (LV.endless) { const tx = Math.round(Math.hypot(P.vx, P.vy) * .35) + ' km/h · ' + num(P.dist / 10) + ' m'; if (sEl.textContent !== tx) sEl.textContent = tx; }
  const it = LV.endless ? 'Premios ' + gotItems + ' · Grullas ' + gotRelics + (LV.extra === 'acro' ? ' · Acrobacias ' + P.tricks + (runTime - P.lastRing < 1.8 && P.combo > 1 ? ' · Combo ×' + P.combo : '') : '')
    : 'Premios ' + gotItems + '/' + NORMAL + ' · Grullas ' + gotRelics + '/' + RELICS;
  if ($('items').textContent !== it) $('items').textContent = it;''')
rep('''  const bt = (LV.tutorial ? 'Llega a la meta' : LV.speed ? 'Sin mínimo: bate tu récord' : 'Mínimo ' + num(LV.min) + ' pts') + (rec && !LV.tutorial ? ' · Mejor ' + num(rec.score) : '');''',
    '''  const lv = (prog.lives || {})[LV.extra] || 0;
  const bt = LV.endless ? (rec ? 'Récord ' + num(rec.score) + ' pts · ' + num(rec.dist || 0) + ' m' : 'Sin meta: llega lo más lejos posible') + (PREVIEW ? '' : ' · Vidas ' + '●'.repeat(lv))
    : (LV.tutorial ? 'Llega a la meta' : 'Mínimo ' + num(LV.min) + ' pts') + (rec && !LV.tutorial ? ' · Mejor ' + num(rec.score) : '');''')
rep('''  const lt = LV.speed ? 'Nivel velocidad' : lvLabel(LI) + (LI ? ' · ' + LV.name : '');''', '''  const lt = LV.endless ? 'Nivel extra · ' + LV.name : lvLabel(LI) + (LI ? ' · ' + LV.name : '');''')
rep('''  if (window.CGAudio && LV.speed) CGAudio.speedIntensity(overlayOpen ? 0 : P.state === 'flying' ? Math.hypot(P.vx, P.vy) / 1100 : P.state === 'ready' ? .12 : .05);''',
    '''  if (window.CGAudio && LV.endless) CGAudio.speedIntensity(overlayOpen ? 0 : P.state === 'flying' ? Math.hypot(P.vx, P.vy) / Math.max(800, maxSpeedL) : P.state === 'ready' ? .12 : .05);''')
# consejos con duración
rep('''if (P.x >= signs[i].x - 420) k = signs[i].x2 && P.x > signs[i].x2 ? -1 : i;''',
    '''if (P.x >= signs[i].x - 420) k = (signs[i].x2 && P.x > signs[i].x2) || (signs[i].tmax && runTime > signs[i].tmax) ? -1 : i;''')
s = s.replace("además de un nivel extra de velocidad pura, 16 niveles", "además de tres niveles extra infinitos (velocidad, acrobacia y caída libre), 16 niveles")
open(path, 'w').write(s)
print('ok')
