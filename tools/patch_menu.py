import sys
path = sys.argv[1]
s = open(path).read()


def rep(o, n, cnt=1):
    global s
    assert s.count(o) == cnt, (o[:100], s.count(o))
    s = s.replace(o, n)


# ---------- Estructura del menú ----------
rep('''<div class="ov" id="menuOv"><div class="card menu">
  <h2>Papiro</h2>
  <p class="sub" id="menuSub"></p>
  <div class="lvgrid" id="lvGrid"></div>
  <div class="lvgrid" id="spdGrid"></div>
  <p class="sub" id="menuTot"></p>''', '''<div class="ov" id="menuOv"><div class="card menu">
  <div class="mhead">
    <a class="mbtn" id="guideLink" href="guia.html" target="_blank" rel="noopener">Guía</a>
    <h2>Papiro</h2>
    <button class="mbtn gear" id="gearBtn" aria-label="Ajustes" title="Ajustes">⚙</button>
  </div>
  <div id="menuMain">
  <p class="sub" id="menuSub"></p>
  <div id="tutBox"></div>
  <h3 class="mh">Niveles</h3>
  <div class="lvgrid" id="lvGrid"></div>
  <h3 class="mh">Niveles extra</h3>
  <div class="lvgrid" id="spdGrid"></div>
  <p class="sub" id="menuTot"></p>''')
rep('''  <div class="vol"><label>Música <input type="range" id="musicVol" min="0" max="1" step="0.05"></label><label>Efectos <input type="range" id="sfxVol" min="0" max="1" step="0.05"></label></div>
</div></div>''', '''  </div>
  <div id="menuSet" hidden>
    <h3 class="mh">Ajustes</h3>
    <div class="srow"><span>Sonido</span><button class="tog" id="setMute" aria-pressed="true">Activado</button></div>
    <label class="srow"><span>Música</span><input type="range" id="musicVol" min="0" max="1" step="0.05"></label>
    <label class="srow"><span>Efectos</span><input type="range" id="sfxVol" min="0" max="1" step="0.05"></label>
    <div class="srow" id="fsRow"><span>Pantalla completa</span><button class="tog" id="setFs">Activar</button></div>
    <h3 class="mh">Controles</h3>
    <div class="ctrls" id="ctrlTxt"></div>
    <p class="sub">¿Dudas sobre premios, peligros o puntuación? Consulta la <a href="guia.html" target="_blank" rel="noopener">guía del juego</a>.</p>
    <button class="back" id="setBack">← Volver a los niveles</button>
  </div>
</div></div>''')

# ---------- Estilos ----------
rep('''.menu{width:min(780px,95vw);max-height:94vh;overflow:auto;padding:18px 20px}''', '''.menu{width:min(780px,95vw);max-height:94vh;overflow:auto;padding:16px 20px 18px}
.mhead{display:grid;grid-template-columns:72px minmax(0,1fr) 72px;align-items:center;gap:8px}
.mhead h2{margin:0}
.card .mbtn{margin:0;min-height:44px;min-width:44px;padding:6px 12px;font-size:15px;justify-self:start;text-decoration:none;color:var(--pale);border:1px solid rgba(219,230,255,.4);border-radius:4px;display:inline-flex;align-items:center;justify-content:center;font-family:"Cinzel",Georgia,serif;font-weight:700}
.card .mbtn.gear{justify-self:end;font-size:22px;padding:4px 10px;line-height:1}
.mbtn:hover{background:rgba(219,230,255,.1)}
.mh{margin:16px 0 0;text-align:left;font-family:"Cinzel",Georgia,serif;font-size:16px;color:var(--mist);letter-spacing:.02em}
#tutBox{margin-top:12px}
.card .lv.tut{width:100%;flex-direction:row;align-items:center;gap:14px;min-height:56px;border-color:rgba(219,230,255,.5)}
.lv.tut b{font-size:19px;white-space:nowrap}
.lv.tut .ok{margin-left:auto;color:#fff;font-size:14px}
#menuSet{text-align:left}
.srow{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-top:12px;font-size:16px}
.srow input{width:min(260px,50vw);accent-color:#dbe6ff;height:32px}
.card .tog{margin:0;min-height:44px;min-width:120px;padding:6px 14px;font-size:15px}
.card .tog[aria-pressed="false"]{opacity:.6}
.ctrls{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:4px 18px;margin-top:8px;font-size:15px;color:var(--mist)}
.ctrls b{color:var(--pale)}
#menuSet a,#menuMain a{color:#cfe0ff}
.card .back{display:block;margin:18px auto 0}''')
rep('''@media (max-height:520px){.menu{padding:10px 14px}.menu h2{font-size:22px}''', '''@media (max-height:520px){.menu{padding:10px 14px}.menu h2{font-size:22px}.mh{margin-top:10px;font-size:14px}.card .lv.tut{min-height:46px}''')

# ---------- Lógica: tutorial aparte y niveles 1-16 ----------
rep('''  $('lvGrid').innerHTML = LEVELS.slice(0, NL).map((L, i) => {''', '''  const tdone = !!prog.lv[0];
  $('tutBox').innerHTML = '<button class="lv tut' + (tdone ? '' : ' next') + '" data-act="play" data-lv="0"><b>Tutorial</b><small>Aprende los controles, los premios y los peligros en un recorrido seguro</small>'
    + '<span class="ok">' + (tdone ? '✓ Completado' : 'Empieza aquí') + '</span></button>';
  $('lvGrid').innerHTML = LEVELS.slice(0, NL).map((L, i) => {
    if (i === 0) return '';''')
rep('''    const rc = L.pickups.filter(p => p.t === 'relic').length; cranesMax += rc; cranes += rec ? rec.relics || 0 : 0;''',
    '''    const rc = L.pickups.filter(p => p.t === 'relic').length; cranesMax += rc; cranes += rec ? rec.relics || 0 : 0;''')
rep('''      + '<b>' + (i === 0 ? 'Tutorial' : i) + '</b><small>' + (locked ? 'Bloqueado' : i === 0 ? 'Controles y premios' : name) + '</small>\'''',
    '''      + '<b>' + i + '</b><small>' + (locked ? 'Bloqueado' : name) + '</small>\'''')
rep('''  $('menuSub').textContent = !prog.lv[0] && prog.unlocked <= 1 ? 'Empieza por el tutorial para aprender los controles.' : 'Supera la puntuación mínima de cada nivel para desbloquear el siguiente.';''',
    '''  $('menuSub').textContent = !prog.lv[0] ? 'Si es tu primera vez, empieza por el tutorial.' : 'Supera la puntuación mínima de cada nivel para abrir el siguiente. Una racha de ' + STREAK_NEED + ' con rango A o S abre un nivel extra.';
  showSettings(false);''')
rep('''  $('musicVol').value = window.CGAudio ? CGAudio.prefs.music : 0; $('sfxVol').value = window.CGAudio ? CGAudio.prefs.sfx : 0;''',
    '''  syncSettings();''')
rep('''function closeMenu() {''', '''// ====== Ajustes ======
function syncSettings() {
  const A = window.CGAudio, on = !!A && !A.prefs.muted;
  $('musicVol').value = A ? A.prefs.music : 0; $('sfxVol').value = A ? A.prefs.sfx : 0;
  $('setMute').textContent = on ? 'Activado' : 'Silenciado'; $('setMute').setAttribute('aria-pressed', on);
  const fsOk = !!document.documentElement.requestFullscreen && document.fullscreenEnabled !== false;
  $('fsRow').hidden = !fsOk;
  $('setFs').textContent = document.fullscreenElement ? 'Salir' : 'Activar';
  $('ctrlTxt').innerHTML = isTouch
    ? '<div><b>Primer dedo</b>: joystick para orientar</div><div><b>Segundo dedo</b> mantenido: propulsor</div><div><b>Doble toque</b> o botón <b>»</b>: Impulso</div><div>Juega con el móvil <b>en horizontal</b></div>'
    : '<div><b>Ratón</b>: orientar el avión</div><div><b>Espacio</b> mantenido: propulsor</div><div><b>Doble Espacio</b> o <b>Mayús</b>: Impulso</div><div><b>R</b> reiniciar · <b>Esc</b> menú</div>';
}
function showSettings(on) {
  $('menuSet').hidden = !on; $('menuMain').hidden = on;
  $('gearBtn').setAttribute('aria-expanded', on);
  if (on) { syncSettings(); setTimeout(() => $('setBack').focus({ preventScroll: true }), 30); }
}
$('gearBtn').addEventListener('click', () => showSettings($('menuMain').hidden === false));
$('setBack').addEventListener('click', () => showSettings(false));
$('setMute').addEventListener('click', () => { if (window.CGAudio) { CGAudio.init(); CGAudio.toggleMute(); } syncSettings(); syncSoundBtn(); });
$('setFs').addEventListener('click', () => {
  try {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); else goFullscreen();
  } catch (e) {}
  setTimeout(syncSettings, 300);
});

function closeMenu() {''')
# el botón ♪ del HUD también refresca los ajustes
rep('''$('soundBtn').addEventListener('click', e => { e.currentTarget.blur(); if (window.CGAudio) { CGAudio.init(); CGAudio.toggleMute(); } syncSoundBtn(); });''',
    '''$('soundBtn').addEventListener('click', e => { e.currentTarget.blur(); if (window.CGAudio) { CGAudio.init(); CGAudio.toggleMute(); } syncSoundBtn(); syncSettings(); });''')
# Esc: si los ajustes están abiertos, vuelve a la lista
rep('''  else if (e.code === 'Escape' || e.code === 'KeyM') { if (menuOpen()) closeMenu(); else openMenu(); }''',
    '''  else if (e.code === 'Escape' || e.code === 'KeyM') { if (menuOpen() && !$('menuSet').hidden) showSettings(false); else if (menuOpen()) closeMenu(); else openMenu(); }''')
open(path, 'w').write(s)
print('ok')
