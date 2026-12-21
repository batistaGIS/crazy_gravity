import sys
path = sys.argv[1]
s = open(path).read()


def rep(o, n, cnt=1):
    global s
    assert s.count(o) == cnt, (o[:90], s.count(o))
    s = s.replace(o, n)


# ---------- Datos de nivel ----------
rep('''let blocks = [], movers = [], spikes = [], fans = [], orbs = [], pickups = [], signs = [], lanterns = [], motes = [];''',
    '''let blocks = [], movers = [], spikes = [], fans = [], orbs = [], pickups = [], signs = [], lanterns = [], motes = [], zones = [];''')
rep('''  signs = LV.signs || [];''', '''  signs = LV.signs || [];
  zones = (LV.zones || []).map(z => ({ ...z }));''')

# ---------- Física de los fenómenos (adelantos de la expansión) ----------
rep('''  P.vy += G * dt;
  // Descomposición''', '''  P.vy += G * dt;
  applyZones(dt);
  // Descomposición''')
rep('''function hitRect(r, bvx, bvy) {''', '''// Viento, lluvia, turbinas y gravedad invertida
let weatherNow = { wind: 0, rain: 0 };
function inZone(z) { return P.x > z.x && P.x < z.x + z.w && P.y > z.y && P.y < z.y + z.h; }
function applyZones(dt) {
  let wind = 0, rain = 0;
  for (const z of zones) {
    if (z.k === 'turbine') {
      const ux = Math.cos(z.a), uy = Math.sin(z.a), dx = P.x - z.x, dy = P.y - z.y;
      const t = dx * ux + dy * uy, pp = Math.abs(-dx * uy + dy * ux);
      if (t > 0 && t < z.len && pp < z.wid) {
        const f = z.pow * (1 - t / z.len * .6) * (1 - pp / z.wid * .5);
        P.vx += ux * f * dt; P.vy += uy * f * dt;
        P.av += Math.sin(simT * 17) * 1.2 * dt * 3; wind = Math.max(wind, .6);
      }
      continue;
    }
    if (!inZone(z)) continue;
    if (z.k === 'wind') {
      const g = .55 + .45 * Math.sin(simT * 2.3 + z.x) * Math.sin(simT * .9);
      P.vx += z.fx * g * dt; P.vy += z.fy * g * dt;
      P.av += Math.sin(simT * 11 + P.x * .013) * z.turb * g * dt * 3;
      wind = Math.max(wind, g);
    } else if (z.k === 'rain') {
      P.vy += G * z.grav * dt;
      P.av += Math.sin(simT * 13 + P.y * .02) * z.turb * dt * 2;
      rain = 1;
    } else if (z.k === 'grav') {
      P.vy -= 2 * G * dt;
    }
  }
  weatherNow = { wind, rain };
}

function hitRect(r, bvx, bvy) {''')

# ---------- Sonido del clima ----------
rep('''  if (window.CGAudio) CGAudio.thrust(''', '''  if (window.CGAudio) CGAudio.weather(P.state === 'flying' && !overlayOpen ? weatherNow.wind : 0, P.state === 'flying' && !overlayOpen ? weatherNow.rain : 0);
  if (window.CGAudio) CGAudio.thrust(''')
rep('''  particles = []; shards = []; trail = []; floats = [];''', '''  particles = []; shards = []; trail = []; floats = []; weatherNow = { wind: 0, rain: 0 };''')

# ---------- Consejos con final (x2) ----------
rep('''if (P.x >= signs[i].x - 420) k = i;''', '''if (P.x >= signs[i].x - 420) k = signs[i].x2 && P.x > signs[i].x2 ? -1 : i;''')

# ---------- Dibujo de los fenómenos ----------
rep('''  // Premios
  for (const k of pickups) {''', '''  // Fenómenos de la expansión
  for (const z of zones) drawZone(z, vx0, vx1, vy0, vy1);

  // Premios
  for (const k of pickups) {''')
rep('''function planePath(pts) {''', '''function drawZone(z, vx0, vx1, vy0, vy1) {
  if (z.k === 'turbine') {
    if (z.x + 800 < vx0 || z.x - 800 > vx1) return;
    const ux = Math.cos(z.a), uy = Math.sin(z.a), nx = -uy, ny = ux;
    // chorro de aire
    const ex = z.x + ux * z.len, ey = z.y + uy * z.len;
    const gr = ctx.createLinearGradient(z.x, z.y, ex, ey);
    gr.addColorStop(0, 'rgba(200,225,255,.16)'); gr.addColorStop(1, 'rgba(200,225,255,0)');
    ctx.fillStyle = gr; ctx.beginPath();
    ctx.moveTo(z.x + nx * z.wid * .6, z.y + ny * z.wid * .6); ctx.lineTo(ex + nx * z.wid, ey + ny * z.wid);
    ctx.lineTo(ex - nx * z.wid, ey - ny * z.wid); ctx.lineTo(z.x - nx * z.wid * .6, z.y - ny * z.wid * .6); ctx.fill();
    ctx.strokeStyle = 'rgba(225,240,255,.5)'; ctx.lineWidth = 2;
    for (let k = 0; k < 7; k++) {
      const t = (simT * 340 + k * z.len / 7) % z.len, a = 1 - t / z.len;
      const cx = z.x + ux * t, cy = z.y + uy * t, w = 14 + t / z.len * 20;
      ctx.globalAlpha = a * .8; ctx.beginPath();
      ctx.moveTo(cx - ux * 8 + nx * w, cy - uy * 8 + ny * w); ctx.lineTo(cx, cy); ctx.lineTo(cx - ux * 8 - nx * w, cy - uy * 8 - ny * w); ctx.stroke();
    }
    ctx.globalAlpha = 1;
    // rotor
    ctx.save(); ctx.translate(z.x, z.y - 6);
    ctx.fillStyle = '#0b111f'; ctx.beginPath(); ctx.ellipse(0, 0, 44, 12, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = 'rgba(150,180,230,.6)'; ctx.lineWidth = 1.5; ctx.stroke();
    ctx.strokeStyle = 'rgba(220,235,255,.75)'; ctx.lineWidth = 3;
    for (let k = 0; k < 4; k++) { const a = simT * 14 + k * Math.PI / 2; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * 38, Math.sin(a) * 9); ctx.stroke(); }
    ctx.restore();
    return;
  }
  if (z.x + z.w < vx0 || z.x > vx1) return;
  const x0 = Math.max(z.x, vx0), x1 = Math.min(z.x + z.w, vx1), y0 = Math.max(z.y, vy0), y1 = Math.min(z.y + z.h, vy1);
  if (z.k === 'wind') {
    ctx.strokeStyle = 'rgba(220,235,255,.22)'; ctx.lineWidth = 1.5; ctx.lineCap = 'round'; ctx.beginPath();
    const dir = Math.sign(z.fx) || 1, n = Math.round(z.w * z.h / 9000);
    for (let i = 0; i < n; i++) {
      const sp = 380 + hash(i + 2) * 300;
      const x = z.x + ((hash(i) * z.w + dir * simT * sp) % z.w + z.w) % z.w, y = z.y + hash(i + .5) * z.h + Math.sin(simT * 3 + i) * 6;
      if (x < x0 || x > x1 || y < y0 || y > y1) continue;
      const L = 30 + hash(i + 1) * 50;
      ctx.moveTo(x, y); ctx.quadraticCurveTo(x - dir * L * .5, y - 4, x - dir * L, y + z.fy / 40);
    }
    ctx.stroke();
  } else if (z.k === 'rain') {
    ctx.fillStyle = 'rgba(20,35,60,.22)'; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
    ctx.strokeStyle = 'rgba(170,200,240,.38)'; ctx.lineWidth = 1.2; ctx.beginPath();
    const n = Math.round(z.w * z.h / 4500);
    for (let i = 0; i < n; i++) {
      const x = z.x + ((hash(i) * z.w + simT * 70) % z.w), y = z.y + ((hash(i + .3) * z.h + simT * 950) % z.h);
      if (x < x0 || x > x1 || y < y0 || y > y1) continue;
      ctx.moveTo(x, y); ctx.lineTo(x - 5, y + 20);
    }
    ctx.stroke();
    ctx.fillStyle = 'rgba(170,200,240,.35)';
    for (let i = 0; i < 24; i++) { // salpicaduras en el suelo
      const x = z.x + hash(i + 9) * z.w, ph = (simT * 3 + hash(i)) % 1;
      if (x < x0 || x > x1) continue;
      ctx.globalAlpha = 1 - ph; ctx.beginPath(); ctx.ellipse(x, GROUND_Y - 2, 3 + ph * 10, 1 + ph * 2, 0, 0, 7); ctx.fill();
    }
    ctx.globalAlpha = 1;
  } else if (z.k === 'grav') {
    const gr = ctx.createLinearGradient(0, z.y + z.h, 0, z.y);
    gr.addColorStop(0, 'rgba(120,80,210,.06)'); gr.addColorStop(1, 'rgba(150,100,240,.2)');
    ctx.fillStyle = gr; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
    ctx.setLineDash([6, 10]); ctx.strokeStyle = 'rgba(190,160,255,.45)'; ctx.lineWidth = 1.5;
    ctx.strokeRect(z.x, z.y + 2, z.w, z.h - 4); ctx.setLineDash([]);
    ctx.fillStyle = 'rgba(200,175,255,.55)';
    for (let i = 0; i < 40; i++) { // partículas que "caen" hacia arriba
      const x = z.x + hash(i + 4) * z.w, y = z.y + z.h - ((hash(i + 7) * z.h + simT * 90) % z.h);
      if (x < x0 || x > x1) continue;
      ctx.fillRect(x - 1.2, y - 1.2, 2.4, 2.4);
    }
    ctx.strokeStyle = 'rgba(200,175,255,.35)'; ctx.lineWidth = 2;
    for (let x = z.x + 80; x < z.x + z.w - 40; x += 160) { // flechas hacia arriba
      if (x < x0 - 40 || x > x1 + 40) continue;
      const y = 600 - ((simT * 40 + x) % 60);
      ctx.beginPath(); ctx.moveTo(x - 12, y + 8); ctx.lineTo(x, y - 6); ctx.lineTo(x + 12, y + 8); ctx.stroke();
    }
  }
}

function planePath(pts) {''')

# ---------- Menú: etiqueta de adelanto y sección de la expansión ----------
rep('''      + (rec && i > 0 ? '<span class="rk">' ''', '''      + (L.teaser && !locked ? '<span class="tz">adelanto</span>' : '')
      + (rec && i > 0 ? '<span class="rk">' ''')
rep('''  <p class="sub" id="menuTot"></p>
''', '''  <p class="sub" id="menuTot"></p>
  <section id="expSec" hidden>
    <h3>Expansión «La tormenta»</h3>
    <p class="sub">Próximamente, como expansión de pago: nuevos niveles donde el clima y la maquinaria de la montaña cambian las reglas del vuelo. Algunas novedades ya asoman en los niveles 10 a 16.</p>
    <div class="feats" id="feats"></div>
    <div class="lvgrid" id="expGrid"></div>
  </section>
''')
rep('''.vol{display:flex;''', '''.tz{font-size:11px;color:#cdb8ff;letter-spacing:.04em}
#expSec{margin-top:16px;padding-top:12px;border-top:1px solid rgba(219,230,255,.2);text-align:left}
#expSec h3{margin:0;text-align:center;font-family:"Cinzel",Georgia,serif;font-size:20px}
#expSec .sub{text-align:center}
.feats{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px;margin-top:10px}
.feat{border:1px solid rgba(219,230,255,.2);border-radius:4px;padding:8px 10px;font-size:14px;line-height:1.3;color:var(--mist)}
.feat b{display:block;color:var(--pale);font-family:"Cinzel",Georgia,serif;font-size:15px}
.feat i{font-style:normal;font-size:12px;color:#cdb8ff}
.card .lv.exp{opacity:.5;cursor:default;border-style:dashed}
.vol{display:flex;''')
rep('''  $('menuOv').classList.add('on'); overlayOpen = true;''', '''  // Expansión: se muestra a partir del nivel 10
  const showExp = prog.unlocked >= 10;
  $('expSec').hidden = !showExp;
  if (showExp) {
    const F = [
      ['Viento', 'Ráfagas que frenan, empujan y hacen temblar el avión.', 12],
      ['Lluvia', 'El papel mojado pesa más y se vuelve inestable.', 10],
      ['Turbinas', 'Chorros de aire que te lanzan a un punto concreto.', 11],
      ['Gravedad invertida', 'Campos donde caes hacia el techo.', 13],
      ['Portales de papel', 'Pliegues del espacio que te llevan a otra parte de la cueva.', 0],
      ['Oscuridad', 'Galerías sin luz donde solo ves lo que alumbra tu farol.', 0],
    ];
    $('feats').innerHTML = F.map(f => '<div class="feat"><b>' + f[0] + '</b>' + f[1] + '<br><i>' + (f[2] ? 'Adelanto en el nivel ' + f[2] : 'Nuevo en la expansión') + '</i></div>').join('');
    $('expGrid').innerHTML = Array.from({ length: 6 }, (_, k) => '<div class="lv exp"><b>' + (LEVELS.length + k) + '</b><small>Próximamente</small></div>').join('');
  }
  $('menuOv').classList.add('on'); overlayOpen = true;''')
open(path, 'w').write(s)
print('ok')
