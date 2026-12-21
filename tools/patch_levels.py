import sys
path = sys.argv[1]
s = open(path).read()


def rep(o, n, cnt=1):
    global s
    assert s.count(o) == cnt, (o[:90], s.count(o))
    s = s.replace(o, n)


def cut(a, b, new=''):
    global s
    i = s.index(a); j = s.index(b, i) + len(b); s = s[:i] + new + s[j:]


# ================= HTML =================
rep('''  <div><div id="time">00:00.00</div><div id="best">Mejor: —</div><div id="items">Premios 0/0</div></div>''',
    '''  <div><div id="time">00:00.00</div><div id="lvl"></div><div id="best"></div><div id="items"></div></div>''')
rep('''    <button id="again" class="hbtn" aria-label="Reiniciar nivel" title="Reiniciar (R)">↻</button>''',
    '''    <button id="again" class="hbtn" aria-label="Reiniciar nivel" title="Reiniciar (R)">↻</button>
    <button id="menuBtn" class="hbtn" aria-label="Elegir nivel" title="Niveles (Esc)">☰</button>''')
rep('''#items{font-size:14px;color:var(--mist);margin-top:2px}''', '''#items{font-size:14px;color:var(--mist);margin-top:2px}
#lvl{font-family:"Cinzel",Georgia,serif;font-size:15px;font-weight:700;margin-top:4px}''')
cut('<div id="hint">', '</div>\n')
cut('<div class="ov" id="startOv">', '</div></div>\n')
cut('#hint{transition', '#hint.off{opacity:0}\n')
cut('<div class="ov" id="winOv">', '</div></div>\n', '''<div class="ov" id="winOv"><div class="card">
  <h2 id="winTitle">Nivel superado</h2>
  <p class="need" id="winNeed"></p>
  <div class="res">
    <div class="rank"><span id="winRank">A</span><div><div class="big" id="winScore">0</div><small>puntos</small></div></div>
    <div class="rows" id="winRows"></div>
  </div>
  <p id="winBest"></p>
  <div class="btns" id="winBtns"></div>
</div></div>
''')
cut('<div class="ov" id="loseOv">', '</div></div>\n', '''<div class="ov" id="loseOv"><div class="card">
  <h2>Avión roto</h2>
  <p>Un choque demasiado fuerte o un roce con las espinas de brillo ámbar. Busca otra trayectoria.</p>
  <div class="btns"><button data-act="retry">Reintentar (R)</button><button data-act="menu">Niveles</button></div>
</div></div>
<div class="ov" id="menuOv"><div class="card menu">
  <h2>Papiro</h2>
  <p class="sub" id="menuSub"></p>
  <div class="lvgrid" id="lvGrid"></div>
  <p class="sub" id="menuTot"></p>
</div></div>
''')
rep('''.card .rec{''', '''.btns{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
.need{font-size:17px}
.need b{color:var(--ember);font-family:"Cinzel",Georgia,serif;font-size:22px}
.need.ok b{color:#fff}
.menu{width:min(780px,95vw);max-height:94vh;overflow:auto;padding:18px 20px}
.menu .sub{color:var(--mist);font-size:15px;margin-top:8px}
.lvgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(122px,1fr));gap:8px;margin-top:12px}
.card .lv{margin:0;padding:8px 10px;min-height:66px;text-align:left;display:flex;flex-direction:column;gap:1px;font-family:"Alegreya Sans",system-ui,sans-serif;font-size:14px;letter-spacing:0;font-weight:500;position:relative}
.lv b{font-family:"Cinzel",Georgia,serif;font-size:17px}
.lv small{color:var(--mist);font-size:13px;line-height:1.15}
.lv .rk{position:absolute;right:8px;top:6px;font-family:"Cinzel",Georgia,serif;font-weight:700;font-size:17px}
.lv .cr{font-size:12px;color:#f6e7c8}
.lv.next{border-color:#fff;box-shadow:0 0 16px rgba(190,220,255,.35)}
.lv:disabled{opacity:.35;cursor:not-allowed}
@media (max-height:520px){.menu{padding:10px 14px}.menu h2{font-size:22px}.lvgrid{grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:6px;margin-top:8px}.card .lv{min-height:54px;padding:5px 8px}.menu .sub{margin-top:4px;font-size:14px}}
.card .rec{''')
rep('''.card button{margin-top:18px;''', '''.card button{margin-top:14px;''')
rep('''<script>
{
// ====== Configuración ======''', '''<script src="levels.js"></script>
<script>
{
// ====== Configuración ======''')

# ================= JS: configuración por nivel =================
rep('const WORLD_W = 5200, WORLD_H = 900, GROUND_Y = 860;', 'const WORLD_H = 900, GROUND_Y = 860;')
cut("const BEST_KEY = 'crazygravity_best_v1';", "const num = n => Math.round(n).toLocaleString('es-ES');", '''const SPIKE_H = 30;
const PTS = { heal: 150, time: 150, shield: 300, dash: 300, relic: 1000 };
const PTS_PER_SEC = 100, HP_PTS = 10, FULL_BONUS = 1000;
const HEAL = 35, TIME_BONUS = 2, DASH_V = 560, DASH_CD = 1.2, BOOST_MAX = 1050;
const num = n => Math.round(n).toLocaleString('es-ES');

// ====== Niveles (datos en levels.js) ======
const LEVELS = window.CG_LEVELS || [];
let LV, LI = 0, WORLD_W = 5000, START = { x: 165, y: 684 }, PAD, FINISH;
let blocks = [], movers = [], spikes = [], fans = [], orbs = [], pickups = [], signs = [], lanterns = [], motes = [];
let NORMAL = 0, RELICS = 0, MAXS = 1;
let floats = [], gotItems = 0, gotRelics = 0, pickPts = 0;
const PROG_KEY = 'crazygravity_progress_v2';
let prog = { unlocked: 1, lv: {} };
try { const p = JSON.parse(localStorage.getItem(PROG_KEY) || 'null'); if (p && typeof p.unlocked === 'number') prog = { unlocked: 1, lv: {}, ...p }; } catch (e) {}
const saveProg = () => { try { localStorage.setItem(PROG_KEY, JSON.stringify(prog)); } catch (e) {} };
const lvLabel = i => i === 0 ? 'Tutorial' : 'Nivel ' + i;
function rankOf(total) { const r = total / MAXS; return r >= .85 ? 'S' : r >= .7 ? 'A' : r >= .55 ? 'B' : 'C'; }

function loadLevel(i) {
  LI = i; LV = LEVELS[i]; WORLD_W = LV.w;
  START = { x: LV.start[0], y: LV.start[1] };
  PAD = { x: LV.pad[0], y: LV.pad[1], w: LV.pad[2], h: LV.pad[3] };
  FINISH = { ...LV.finish };
  blocks = [
    { x: -200, y: GROUND_Y, w: WORLD_W + 400, h: 400, kind: 'ground' },
    { x: -200, y: -400, w: WORLD_W + 400, h: 400, kind: 'ceil' },
    { x: -400, y: -400, w: 400, h: 1800, kind: 'wall' },
    { x: WORLD_W, y: -400, w: 400, h: 1800, kind: 'wall' },
    { ...PAD, kind: 'pad' },
    ...LV.blocks.map(b => ({ x: b[0], y: b[1], w: b[2], h: b[3] })),
  ];
  movers = LV.movers.map(m => ({ ...m, ph: m.ph || 0, y: m.base, vy: 0 }));
  spikes = LV.spikes.map(sp => ({ ...sp }));
  fans = LV.fans.map(f => ({ ...f, a: 0 }));
  orbs = LV.orbs.map(o => ({ ...o, amp: o.amp || 0, speed: o.speed || 1, ph: o.ph || 0, base: o.y }));
  pickups = LV.pickups.map(p => ({ ...p }));
  signs = LV.signs || [];
  NORMAL = pickups.filter(k => k.t !== 'relic').length; RELICS = pickups.length - NORMAL;
  MAXS = pickups.reduce((a, k) => a + PTS[k.t], 0) + 100 * HP_PTS + FULL_BONUS + LV.par * 50;
  makeDecor();
  simT = 0;
  reset();
}''')
rep('''let best = null;
try { const b = parseFloat(localStorage.getItem(BEST_KEY)); if (b > 0) best = b; } catch (e) {}
''', '')
rep('''let overlayOpen = isTouch, hintGone = false;
function hideHint() { hintGone = true; $('hint').classList.add('off'); }''', '''let overlayOpen = true;
function hideHint() {}''')
rep('''  $('winOv').classList.remove('on'); $('loseOv').classList.remove('on');
  $('hint').classList.toggle('off', overlayOpen || hintGone);''', '''  $('winOv').classList.remove('on'); $('loseOv').classList.remove('on');''')
rep('''const cam = { x: START.x, y: START.y };''', '''const cam = { x: 165, y: 684 };''')

# ================= Entrada =================
rep('''  else if (e.code === 'KeyR') reset();
  else if (e.code === 'Enter' && (P.state === 'won' || P.state === 'broken')) reset();''', '''  else if (e.code === 'KeyR' && !menuOpen()) reset();
  else if (e.code === 'Escape' || e.code === 'KeyM') { if (menuOpen()) closeMenu(); else openMenu(); }
  else if (e.code === 'Enter' && !menuOpen()) {
    if (P.state === 'won') { if (P.passed && LI < LEVELS.length - 1) loadLevel(LI + 1); else reset(); }
    else if (P.state === 'broken') reset();
  }''')
rep('''document.querySelectorAll('[data-restart]').forEach(b => b.addEventListener('click', () => reset()));''',
    '''document.addEventListener('click', e => {
  const b = e.target.closest('[data-act]'); if (!b) return;
  const a = b.dataset.act;
  if (a === 'retry') reset();
  else if (a === 'next') loadLevel(Math.min(LI + 1, LEVELS.length - 1));
  else if (a === 'menu') openMenu();
  else if (a === 'play') { if (isTouch) goFullscreen(); loadLevel(+b.dataset.lv); closeMenu(); }
});
$('menuBtn').addEventListener('click', e => { e.currentTarget.blur(); openMenu(); });

// ====== Menú de niveles ======
const menuOpen = () => $('menuOv').classList.contains('on');
function openMenu() {
  const nextLv = Math.min(prog.unlocked, LEVELS.length - 1);
  let cranes = 0, cranesMax = 0;
  $('lvGrid').innerHTML = LEVELS.map((L, i) => {
    const rec = prog.lv[i], locked = i > prog.unlocked;
    const rc = L.pickups.filter(p => p.t === 'relic').length; cranesMax += rc; cranes += rec ? rec.relics || 0 : 0;
    const name = String(L.name).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
    return '<button class="lv' + (i === nextLv && !rec ? ' next' : '') + '" data-act="play" data-lv="' + i + '"' + (locked ? ' disabled' : '') + '>'
      + '<b>' + (i === 0 ? 'Tutorial' : i) + '</b><small>' + (locked ? 'Bloqueado' : i === 0 ? 'Controles y premios' : name) + '</small>'
      + (rec && i > 0 ? '<span class="rk">' + rec.rank + '</span><span class="cr">' + '✦'.repeat(rec.relics || 0) + '</span>' : '')
      + '</button>';
  }).join('');
  const done = Object.keys(prog.lv).filter(k => +k > 0).length;
  $('menuSub').textContent = !prog.lv[0] && prog.unlocked <= 1 ? 'Empieza por el tutorial para aprender los controles.' : 'Supera la puntuación mínima de cada nivel para desbloquear el siguiente.';
  $('menuTot').textContent = 'Niveles superados: ' + done + ' de ' + (LEVELS.length - 1) + ' · Grullas: ' + cranes + ' de ' + cranesMax;
  $('menuOv').classList.add('on'); overlayOpen = true;
  $('winOv').classList.remove('on'); $('loseOv').classList.remove('on');
  setTimeout(() => { const b = document.querySelector('.lv.next') || document.querySelector('.lv:not(:disabled)'); b && b.focus({ preventScroll: true }); }, 50);
}
function closeMenu() {
  $('menuOv').classList.remove('on'); overlayOpen = false;
  if (P.state === 'won' || P.state === 'broken') reset();
}''')

# ================= Física =================
rep('''    const ny = m.base + Math.sin(simT * m.speed) * m.amp;''', '''    const ny = m.base + Math.sin(simT * m.speed + m.ph) * m.amp;''')
rep('''  for (const f of fans) f.a += f.speed * dt;''', '''  for (const f of fans) f.a += f.speed * dt;
  for (const o of orbs) if (o.amp) o.y = o.base + Math.sin(simT * o.speed + o.ph) * o.amp;''')
rep('''    if (thrusting()) { P.state = 'flying'; $('hint').classList.add('off'); }''', '''    if (thrusting()) P.state = 'flying';''')
rep('''    if (P.x > s.x - R && P.x < s.x + s.w + R && P.y + R > GROUND_Y - SPIKE_H + 6) return hazardHit(0, -1);''',
    '''    if (P.x > s.x - R && P.x < s.x + s.w + R && (s.top ? P.y - R < SPIKE_H - 6 : P.y + R > GROUND_Y - SPIKE_H + 6)) return hazardHit(0, s.top ? 1 : -1);''')

# ================= Victoria / puntuación mínima =================
cut('''  const t = runTime;
  let recT = false, recS = false;''', '''  $('winBest').innerHTML = msg.join(' · ');''', '''  const t = runTime;
  const relicPts = gotRelics * PTS.relic, itemPts = pickPts - relicPts;
  const timePts = Math.max(0, (LV.par - t) * PTS_PER_SEC), hpPts = Math.round(P.hp) * HP_PTS;
  const full = gotItems === NORMAL && gotRelics === RELICS ? FULL_BONUS : 0;
  const total = Math.round(timePts + itemPts + relicPts + hpPts + full);
  const rank = rankOf(total), pass = total >= LV.min, last = LI === LEVELS.length - 1;
  P.passed = pass;
  const prev = prog.lv[LI];
  let recS = false, recT = false;
  if (pass) {
    prog.unlocked = Math.max(prog.unlocked, Math.min(LI + 1, LEVELS.length - 1));
    const r = prev ? { ...prev } : {};
    if (!prev || total > prev.score) { r.score = total; r.rank = rank; recS = !!prev; }
    if (!prev || t < prev.time) { r.time = t; recT = !!prev; }
    r.relics = Math.max(prev ? prev.relics || 0 : 0, gotRelics);
    prog.lv[LI] = r; saveProg();
  }
  const rows = [
    ['Tiempo', fmt(t) + ' / ' + LV.par + ' s', timePts], ['Premios', gotItems + '/' + NORMAL, itemPts],
    ['Grullas de papel', gotRelics + '/' + RELICS, relicPts], ['Estado del avión', Math.round(P.hp) + '%', hpPts],
  ];
  if (full) rows.push(['Colección completa', '', full]);
  $('winRows').innerHTML = rows.map(r => '<span>' + r[0] + '</span><span>' + r[1] + '</span><span>+' + num(r[2]) + '</span>').join('')
    + '<span class="tot">Total</span><span class="tot">mín. ' + num(LV.min) + '</span><span class="tot">' + num(total) + '</span>';
  $('winScore').textContent = num(total);
  const rk = $('winRank'); rk.className = pass ? rank : ''; rk.innerHTML = '<i>' + (pass ? rank : '–') + '</i>';
  const need = $('winNeed');
  if (LV.tutorial) {
    $('winTitle').textContent = 'Tutorial completado';
    need.className = 'need ok'; need.innerHTML = 'Ya conoces la caverna. En los niveles necesitarás una <b>puntuación mínima</b> para avanzar.';
  } else if (pass) {
    $('winTitle').textContent = last ? '¡Montaña conquistada!' : 'Nivel superado';
    need.className = 'need ok';
    need.innerHTML = last ? 'Has superado los ' + (LEVELS.length - 1) + ' niveles. Vuelve a por las grullas y los rangos S.'
      : 'Mínimo ' + num(LV.min) + ' · te sobraron <b>' + num(total - LV.min) + '</b> puntos';
  } else {
    $('winTitle').textContent = 'Puntuación insuficiente';
    need.className = 'need';
    need.innerHTML = 'Te faltaron <b>' + num(LV.min - total) + '</b> puntos para pasar (mínimo ' + num(LV.min) + ').<br>Recoge más premios y grullas, llega con más vida o vuela más rápido.';
  }
  const msg = [];
  if (recS) msg.push('<span class="rec">¡Nueva mejor puntuación!</span>'); else if (prev && !LV.tutorial) msg.push('Mejor puntuación: ' + num(prev.score));
  if (recT) msg.push('<span class="rec">¡Nuevo mejor tiempo!</span>'); else if (prev && !LV.tutorial) msg.push('Mejor tiempo: ' + fmt(prev.time));
  $('winBest').innerHTML = msg.join(' · ');
  $('winBtns').innerHTML = pass && !last
    ? '<button data-act="next">' + (LV.tutorial ? 'Empezar nivel 1' : 'Siguiente nivel') + ' (Enter)</button><button data-act="retry">Repetir (R)</button><button data-act="menu">Niveles</button>'
    : '<button data-act="retry">' + (pass ? 'Repetir' : 'Reintentar') + ' (R)</button><button data-act="menu">Niveles</button>';''')

# ================= HUD =================
rep('''  $('best').textContent = 'Mejor: ' + (best === null ? '—' : fmt(best)) + (bestScore === null ? '' : ' · ' + num(bestScore) + ' pts');''',
    '''  const rec = prog.lv[LI];
  const bt = (LV.tutorial ? 'Llega a la meta' : 'Mínimo ' + num(LV.min) + ' pts') + (rec && !LV.tutorial ? ' · Mejor ' + num(rec.score) : '');
  if ($('best').textContent !== bt) $('best').textContent = bt;
  const lt = lvLabel(LI) + (LI ? ' · ' + LV.name : '');
  if ($('lvl').textContent !== lt) $('lvl').textContent = lt;''')

# ================= Arranque =================
cut('''// Móvil y tableta: textos táctiles y pantalla de inicio (pantalla completa + horizontal)''', '''resize();
reset();''', '''if (isTouch) $('pwKey').hidden = true;
resize();
loadLevel(Math.min(prog.lv[0] ? prog.unlocked : 0, LEVELS.length - 1));
openMenu();''')

# ================= Dibujo =================
cut('''// Polvo luminoso que flota en la caverna''', '''const lanterns = [[820, 70], [1720, 60], [2660, 90], [3460, 55], [4380, 75], [5080, 60]];''', '''// Decoración por nivel: polvo luminoso y faroles colgantes (lejos de bloques del techo, aspas y puertas)
function makeDecor() {
  motes = Array.from({ length: Math.round(WORLD_W / 37) }, (_, i) => ({
    x: hash(i + .1 + LI) * WORLD_W, y: 40 + hash(i + .7 + LI) * 780, s: 1 + hash(i + .3) * 2.2, ph: hash(i + .9) * 6.28,
  }));
  lanterns = [];
  for (let x = 700 + hash(LI + 1) * 300; x < WORLD_W - 300; x += 760 + hash(x) * 400) {
    if (blocks.some(b => b.kind === undefined && b.y <= 0 && x > b.x - 40 && x < b.x + b.w + 40)) continue;
    if (fans.some(f => Math.abs(f.x - x) < f.r + 60) || movers.some(m => Math.abs(m.x - x) < 120)) continue;
    if (pickups.some(p => Math.abs(p.x - x) < 70 && p.y < 200)) continue;
    lanterns.push([Math.round(x), 45 + Math.round(hash(x + 3) * 40)]);
  }
}''')
rep('''const GLOW_SHIELD = makeGlow(185, 165, 255),''', '''const GLOW_LAMP = makeGlow(150, 215, 130);
const GLOW_SHIELD = makeGlow(185, 165, 255),''')
cut('''  // Faroles colgantes (decoración)''', '''  // Meta: arco de piedra con luz''', '''  // Faroles colgantes (decoración): luz verdosa y jaula de hierro, distintos de los premios
  for (const [lx, len] of lanterns) {
    if (lx < vx0 || lx > vx1) continue;
    drawLamp(lx, len);
  }

  // Carteles del tutorial
  ctx.font = `500 17px "Alegreya Sans",system-ui,sans-serif`;
  for (const sg of signs) {
    if (sg.x < vx0 - 220 || sg.x > vx1 + 220) continue;
    const lines = (isTouch ? sg.t : sg.d).split('\\n');
    const w = Math.max(...lines.map(l => ctx.measureText(l).width)) + 34, h = lines.length * 22 + 22;
    const x0 = sg.x - w / 2, y0 = sg.y - h / 2;
    ctx.fillStyle = 'rgba(8,13,26,.82)'; rr(x0, y0, w, h, 6); ctx.fill();
    ctx.strokeStyle = 'rgba(219,230,255,.35)'; ctx.lineWidth = 1.2; ctx.stroke();
    ctx.fillStyle = '#dbe6ff'; ctx.beginPath(); ctx.moveTo(sg.x, y0 - 6); ctx.lineTo(sg.x + 6, y0); ctx.lineTo(sg.x, y0 + 6); ctx.lineTo(sg.x - 6, y0); ctx.fill();
    ctx.fillStyle = '#e6eeff'; ctx.textAlign = 'center';
    lines.forEach((l, i) => ctx.fillText(l, sg.x, y0 + 28 + i * 22));
  }

  // Meta: arco de piedra con luz''')
rep('''      // farol de la salida
      ctx.strokeStyle = 'rgba(120,150,200,.6)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(b.x + 12, b.y); ctx.lineTo(b.x + 12, b.y - 46); ctx.stroke();
      ctx.globalCompositeOperation = 'lighter'; glow(GLOW_PALE, b.x + 12, b.y - 52, 50, .45 + .05 * Math.sin(simT * 3)); ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = '#e6efff'; rr(b.x + 8, b.y - 58, 8, 11, 3); ctx.fill();''', '''      // farol de la salida (sobre un poste)
      ctx.strokeStyle = '#2a3550'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(b.x + 14, b.y); ctx.lineTo(b.x + 14, b.y - 40); ctx.stroke();
      drawLamp(b.x + 14, b.y - 64, true);''')
cut('''  // Espinas del suelo''', '''  // Masas de espinas flotantes''', '''  // Espinas (suelo y techo)
  for (const s of spikes) {
    if (s.x + s.w < vx0 || s.x > vx1) continue;
    const top = !!s.top, by = top ? 0 : GROUND_Y, dir = top ? 1 : -1;
    ctx.globalCompositeOperation = 'lighter';
    for (let x = s.x + 20; x < s.x + s.w; x += 50) glow(GLOW_EMBER, x, by + dir * 6, 44, .28 + .08 * Math.sin(simT * 2 + x));
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#05070d'; ctx.strokeStyle = 'rgba(255,143,63,.55)'; ctx.lineWidth = 1.2;
    const n = Math.round(s.w / 16), w = s.w / n;
    ctx.beginPath();
    for (let i = 0; i < n; i++) {
      const bx = s.x + i * w, h = SPIKE_H * (.7 + hash(bx) * .55), lean = (hash(bx + 1) - .5) * 14;
      ctx.moveTo(bx - 2, by - dir * 2); ctx.quadraticCurveTo(bx + w * .3, by + dir * h * .5, bx + w / 2 + lean, by + dir * h);
      ctx.quadraticCurveTo(bx + w * .75, by + dir * h * .45, bx + w + 2, by - dir * 2);
    }
    ctx.fill(); ctx.stroke();
  }
  // Masas de espinas flotantes''')
rep('''function drawRock(x, y, w, h) {''', '''function drawLamp(lx, len, post) {
  if (!post) { // cadena
    ctx.strokeStyle = 'rgba(110,130,160,.55)'; ctx.lineWidth = 1.4;
    for (let y = 2; y < len - 4; y += 9) { ctx.beginPath(); ctx.ellipse(lx, y + 4, 2.2, 4, 0, 0, 7); ctx.stroke(); }
  }
  const fl = .85 + .15 * Math.sin(simT * 7 + lx) * Math.sin(simT * 3.1 + lx * .3);
  ctx.globalCompositeOperation = 'lighter'; glow(GLOW_LAMP, lx, len + 14, 58, .26 * fl); ctx.globalCompositeOperation = 'source-over';
  // jaula de hierro con tapa y llama verdosa
  ctx.fillStyle = '#1a2233'; ctx.beginPath(); ctx.moveTo(lx - 9, len + 4); ctx.lineTo(lx, len - 2); ctx.lineTo(lx + 9, len + 4); ctx.fill();
  ctx.fillStyle = `rgba(190,235,150,${.75 * fl})`; ctx.beginPath(); ctx.ellipse(lx, len + 15, 3.5, 6, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = '#2b3650'; ctx.lineWidth = 2;
  ctx.strokeRect(lx - 7, len + 4, 14, 20);
  ctx.beginPath(); ctx.moveTo(lx, len + 4); ctx.lineTo(lx, len + 24); ctx.stroke();
  ctx.fillStyle = '#1a2233'; ctx.fillRect(lx - 9, len + 23, 18, 4);
}
function drawRock(x, y, w, h) {''')
open(path, 'w').write(s)
print('patched')
