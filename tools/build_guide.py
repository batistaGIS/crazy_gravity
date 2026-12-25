"""Genera guia.html (guía de Papiro) a partir de levels.js, para que los datos coincidan con el juego."""
import json, sys, html

src = sys.argv[1] if len(sys.argv) > 1 else 'levels.js'
out = sys.argv[2] if len(sys.argv) > 2 else 'guia.html'
s = open(src, encoding='utf-8').read()
LEVELS = json.JSONDecoder().raw_decode(s, s.index('[', s.index('CG_LEVELS')))[0]
# Niveles especiales (routes.js): se muestran como 17, 18… y en la base de datos llevan el número 20, 21…
import os as _os
_rp = _os.path.join(_os.path.dirname(_os.path.abspath(src)), 'routes.js')
if _os.path.exists(_rp):
    _r = open(_rp, encoding='utf-8').read()
    for _k, _lv in enumerate(json.JSONDecoder().raw_decode(_r, _r.index('[', _r.index('CG_SPECIAL')))[0]):
        _lv['special'] = 20 + _k; LEVELS.append(_lv)

PTS = {'heal': 150, 'time': 150, 'shield': 300, 'dash': 300, 'relic': 1000}
TEASE = {'wind': 'viento', 'rain': 'lluvia', 'turbine': 'turbina', 'grav': 'gravedad invertida'}
esc = html.escape
shots = sys.argv[3] if len(sys.argv) > 3 else None


def img(name, alt, w=960):
    """Devuelve un <img> con la captura incrustada (JPEG reducido), o '' si no hay capturas."""
    if not shots:
        return ''
    import base64, io, os
    from PIL import Image
    p = os.path.join(shots, name)
    if not os.path.exists(p):
        return ''
    im = Image.open(p).convert('RGB')
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=70, optimize=True, progressive=True)
    return f'<img src="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}" alt="{esc(alt)}" loading="lazy" width="{im.width}" height="{im.height}">'


def features(lv):
    f = ['tres rutas (rápida, grullas y segura)'] if lv.get('special') else []
    if any(not s_.get('top') for s_ in lv['spikes']): f.append('espinas')
    if any(s_.get('top') for s_ in lv['spikes']): f.append('espinas en el techo')
    if lv['movers']: f.append('bloques móviles')
    if lv['fans']: f.append('aspas')
    if lv['orbs']: f.append('erizos móviles' if any(o.get('amp') for o in lv['orbs']) else 'erizos')
    return ', '.join(f) or 'pilares y túneles'


def maxscore(lv):
    return sum(PTS[p['t']] for p in lv['pickups']) + 1000 + 1000 + lv['par'] * 50


rows = []
for i, lv in enumerate(LEVELS):
    if i == 0:
        continue
    kinds = [p['t'] for p in lv['pickups']]
    mx = maxscore(lv)
    tz = lv.get('teaser')
    rows.append(
        f"<tr><td class=n>{i}</td><td><b>{esc(lv['name'])}</b>"
        + (f"<span class=tz>adelanto: {esc(' + '.join(TEASE[t] for t in tz))}</span>" if tz else '')
        + f"</td><td>{lv['min']:,}".replace(',', '.') + f"</td><td>{lv['par']} s</td>"
        f"<td>{len(kinds) - kinds.count('relic')}</td><td>{kinds.count('relic')}</td>"
        f"<td>{round(mx * .6):,}".replace(',', '.') + f"</td><td class=f>{features(lv)}</td></tr>")
gallery = []
for i, lv in enumerate(LEVELS):
    pic = img(f'nivel{i:02d}.jpg', f'Captura del nivel {i}: {lv["name"]}', 720)
    if not pic:
        continue
    label = 'Tutorial' if i == 0 else f'Nivel {i}'
    meta = 'Sin mínimo: aprende los controles' if i == 0 else f"Mínimo {lv['min']:,} pts · {features(lv)}".replace(',', '.', 1)
    tz = lv.get('teaser')
    title = label if i == 0 else f'{label} · {esc(lv["name"])}'
    gallery.append(f'<figure class="shot">{pic}<figcaption><b>{title}</b><span>{esc(meta)}</span>'
                   + (f'<i>Adelanto: {esc(" + ".join(TEASE[t] for t in tz))}</i>' if tz else '') + '</figcaption></figure>')
total_cranes = sum(1 for lv in LEVELS for p in lv['pickups'] if p['t'] == 'relic')
n_levels = len(LEVELS) - 1
first_top = next(i for i, lv in enumerate(LEVELS) if any(s_.get('top') for s_ in lv['spikes']))
first_mov = next(i for i, lv in enumerate(LEVELS) if any(o.get('amp') for o in lv['orbs']))
first_door = next(i for i, lv in enumerate(LEVELS) if lv['movers'] and any(b[1] == 0 and b[3] == 150 for b in lv['blocks']))

# Iconos (SVG en línea, mismos colores que el juego)
ICON = {
    'plane': '<svg viewBox="-24 -16 48 32"><path d="M18 0-14-10-8 1Z" fill="#eef3ff" stroke="#05070d" stroke-width="1.4" stroke-linejoin="round"/><path d="M18 0-8 1-12 8Z" fill="#aebbdb" stroke="#05070d" stroke-width="1.4" stroke-linejoin="round"/></svg>',
    'heal': '<svg viewBox="-24 -24 48 48"><circle r="22" fill="url(#gp)"/><path d="M0-13Q11 1 0 10Q-11 1 0-13Z" fill="#eef8ff"/><circle r="17" fill="none" stroke="rgba(200,235,255,.6)"/></svg>',
    'time': '<svg viewBox="-24 -24 48 48"><circle r="22" fill="url(#gt)"/><path d="M-8-11H8L0 0Z" fill="#fff3dc"/><path d="M-8 11H8L0 0Z" fill="none" stroke="#fff0d2" stroke-width="1.5"/><path d="M-10-12H10M-10 12H10" stroke="#fff0d2" stroke-width="1.5"/></svg>',
    'shield': '<svg viewBox="-24 -24 48 48"><circle r="22" fill="url(#gs)"/><path d="M0-15 15 0 0 15-15 0Z" fill="none" stroke="#e4dcff" stroke-width="2"/><path d="M0-7 7 0 0 7-7 0Z" fill="#f3efff"/></svg>',
    'dash': '<svg viewBox="-24 -24 48 48"><circle r="22" fill="url(#gd)"/><circle r="19" fill="none" stroke="rgba(190,245,255,.6)" stroke-dasharray="5 6"/><path d="M-10-10 0 0-10 10-7 0Z M1-10 11 0 1 10 4 0Z" fill="#e6fbff"/></svg>',
    'relic': '<svg viewBox="-24 -24 48 48"><circle r="22" fill="url(#gt)"/><g stroke="#3a2f1e" stroke-width="1" stroke-linejoin="round"><path d="M-4 2-2-18 6 2Z" fill="#f6e7c8"/><path d="M-14 2 0 9 14 2 0-3Z" fill="#fff8ea"/><path d="M-14 2-20-9-17-9-9 1M14 2 18-12 20-10" fill="none"/><path d="M1 2 9-14 7 4Z" fill="#fff8ea"/></g></svg>',
    'rock': '<svg viewBox="0 0 48 48"><rect x="12" y="4" width="24" height="40" rx="5" fill="#141d34" stroke="rgba(150,180,230,.5)"/></svg>',
    'spikes': '<svg viewBox="0 0 48 48"><ellipse cx="24" cy="42" rx="22" ry="8" fill="rgba(255,140,60,.35)"/><path d="M2 44Q6 30 9 18Q12 30 16 44Z M14 44Q19 28 22 12Q26 28 30 44Z M28 44Q32 30 36 20Q38 30 44 44Z" fill="#05070d" stroke="rgba(255,143,63,.7)"/></svg>',
    'orb': '<svg viewBox="-24 -24 48 48"><circle r="22" fill="rgba(255,140,60,.25)"/><path d="M0-20 4-12 12-16 11-8 20-6 13 0 20 6 11 8 12 16 4 12 0 20-4 12-12 16-11 8-20 6-13 0-20-6-11-8-12-16-4-12Z" fill="#05070d" stroke="rgba(255,143,63,.8)"/><circle r="5" fill="#ff8f3f"/></svg>',
    'fan': '<svg viewBox="-24 -24 48 48"><g fill="#05070d" stroke="rgba(255,143,63,.8)"><rect x="-22" y="-3" width="44" height="6" rx="3" transform="rotate(30)"/><rect x="-22" y="-3" width="44" height="6" rx="3" transform="rotate(120)"/></g><circle r="5" fill="#ff8f3f"/></svg>',
    'mover': '<svg viewBox="0 0 48 48"><path d="M18 0V10M30 0V10" stroke="rgba(140,170,220,.6)" stroke-width="2" stroke-dasharray="3 3"/><rect x="12" y="10" width="24" height="34" rx="5" fill="#141d34" stroke="rgba(150,180,230,.5)"/><circle cx="24" cy="20" r="3" fill="#dbe6ff"/><circle cx="24" cy="32" r="3" fill="#dbe6ff"/></svg>',
    'lamp': '<svg viewBox="0 0 48 48"><circle cx="24" cy="28" r="18" fill="rgba(150,215,130,.25)"/><path d="M24 0V14" stroke="rgba(110,130,160,.7)" stroke-dasharray="3 2"/><path d="M15 18 24 12 33 18Z" fill="#1a2233"/><ellipse cx="24" cy="28" rx="4" ry="7" fill="#bfeb96"/><rect x="16" y="18" width="16" height="20" fill="none" stroke="#2b3650" stroke-width="2"/></svg>',
}

DEFS = '''<svg width="0" height="0" style="position:absolute"><defs>
<radialGradient id="gp"><stop offset="0" stop-color="rgb(190,220,255)" stop-opacity=".6"/><stop offset="1" stop-color="rgb(190,220,255)" stop-opacity="0"/></radialGradient>
<radialGradient id="gt"><stop offset="0" stop-color="rgb(255,232,190)" stop-opacity=".6"/><stop offset="1" stop-color="rgb(255,232,190)" stop-opacity="0"/></radialGradient>
<radialGradient id="gs"><stop offset="0" stop-color="rgb(185,165,255)" stop-opacity=".6"/><stop offset="1" stop-color="rgb(185,165,255)" stop-opacity="0"/></radialGradient>
<radialGradient id="gd"><stop offset="0" stop-color="rgb(140,235,255)" stop-opacity=".6"/><stop offset="1" stop-color="rgb(140,235,255)" stop-opacity="0"/></radialGradient>
</defs></svg>'''

page = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Papiro · Mil grullas y un avión de papel</title>
<meta name="description" content="Papiro es un juego de habilidad gratis en el navegador: pilota un avión de papel por las cavernas de la montaña para rescatar las grullas que se llevó la tormenta, contra el reloj. Historia, récords y guía del juego.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Papiro">
<meta property="og:title" content="Papiro · Mil grullas y un avión de papel">
<meta property="og:description" content="La tormenta se llevó las últimas grullas de papel a la montaña. Solo un avión es lo bastante rápido para traerlas de vuelta. Juega gratis en el navegador.">
<meta property="og:url" content="https://batistagis.github.io/papiro/guia.html">
<meta property="og:image" content="https://batistagis.github.io/papiro/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Un avión de papel vuela entre esferas de espinas hacia una grulla de papel brillante">
<meta property="og:locale" content="es_ES">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-180.png">
<style>
@font-face{{font-family:"Cinzel";font-weight:600;font-display:swap;src:url(fonts/cinzel-600.woff2) format("woff2")}}
@font-face{{font-family:"Cinzel";font-weight:700;font-display:swap;src:url(fonts/cinzel-700.woff2) format("woff2")}}
@font-face{{font-family:"Alegreya Sans";font-weight:400;font-display:swap;src:url(fonts/alegreya-sans-400.woff2) format("woff2")}}
@font-face{{font-family:"Alegreya Sans";font-weight:500;font-display:swap;src:url(fonts/alegreya-sans-500.woff2) format("woff2")}}
@font-face{{font-family:"Alegreya Sans";font-weight:700;font-display:swap;src:url(fonts/alegreya-sans-700.woff2) format("woff2")}}
</style>
<style>
:root{{color-scheme:dark;--bg:#0a1122;--deep:#070b16;--ink:#dbe6ff;--mist:#8fa6cf;--ember:#ff8f3f;--line:rgba(219,230,255,.18);--card:rgba(13,20,40,.85)}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--deep);color:var(--ink);font:17px/1.6 "Alegreya Sans",system-ui,sans-serif;overflow-x:clip}}
h1,h2,h3{{font-family:"Cinzel",Georgia,serif;font-weight:700;line-height:1.1;margin:0}}
a{{color:#cfe0ff}}
b{{color:#fff}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 20px}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style>
</head>
<body>
{DEFS}
<style>
.hero{{background:radial-gradient(ellipse at 70% 20%,#1c2d5a 0,#0d1630 45%,var(--deep) 80%);padding:56px 0 40px;position:relative;overflow:hidden}}
.hero::before{{content:"";position:absolute;inset:0;background:linear-gradient(to bottom,transparent 70%,var(--deep)),repeating-linear-gradient(100deg,transparent 0 60px,rgba(150,190,255,.04) 60px 110px)}}
.hero .wrap{{position:relative;display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:30px;align-items:center}}
.hero h1{{font-size:clamp(40px,7vw,68px);text-shadow:0 0 30px rgba(150,190,255,.45)}}
.hero p{{font-size:19px;max-width:56ch;color:#c6d4f2}}
.hero .kick{{color:var(--mist);font-size:16px;margin:0 0 10px}}
.hero .art{{position:relative;aspect-ratio:1/1;max-width:360px;justify-self:center;width:100%}}
.hero .art .glow{{position:absolute;inset:12%;border-radius:50%;background:radial-gradient(circle,rgba(190,220,255,.35),transparent 65%)}}
.hero .art svg{{position:absolute;inset:25%;width:50%;height:50%;filter:drop-shadow(0 0 16px rgba(190,220,255,.6));animation:float 4s ease-in-out infinite}}
@keyframes float{{50%{{transform:translateY(-10px) rotate(-6deg)}}}}
.facts{{display:flex;gap:26px;flex-wrap:wrap;margin-top:18px}}
.facts div{{font-family:"Cinzel",Georgia,serif;font-size:30px}}
.facts small{{display:block;font-family:"Alegreya Sans",sans-serif;font-size:14px;color:var(--mist)}}
.cta{{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px}}
.cta a{{font-family:"Cinzel",Georgia,serif;font-weight:700;text-decoration:none;border-radius:4px;padding:12px 22px;min-height:48px;display:inline-flex;align-items:center}}
.cta .play{{font-size:19px;color:#fff;background:rgba(219,230,255,.12);border:1px solid rgba(219,230,255,.7);box-shadow:0 0 28px rgba(150,190,255,.3)}}
.cta .play:hover,.cta .play:focus-visible{{background:rgba(219,230,255,.22)}}
.cta .sec{{font-size:16px;color:#cfe0ff;border:1px solid var(--line)}}
.cta .sec:hover,.cta .sec:focus-visible{{border-color:rgba(219,230,255,.5)}}
.hero .free{{font-size:15px;color:var(--mist);margin:10px 0 0}}
.hero .art i{{position:absolute;width:20%;height:20%;opacity:.85;animation:drift 7s ease-in-out infinite}}
.hero .art i svg{{position:static;width:100%;height:100%;filter:drop-shadow(0 0 10px rgba(255,232,190,.5));animation:none}}
.hero .art .c1{{left:6%;top:10%}}.hero .art .c2{{right:4%;top:22%;animation-delay:-2.4s;width:15%;height:15%}}.hero .art .c3{{left:16%;bottom:8%;animation-delay:-4.6s;width:13%;height:13%}}
@keyframes drift{{50%{{transform:translate(8px,-12px) rotate(4deg)}}}}
@media(max-width:760px){{.hero .wrap{{grid-template-columns:1fr}}.hero .art{{max-width:150px;order:-1;margin-bottom:-10px}}}}
nav.toc{{position:sticky;top:0;z-index:5;background:rgba(7,11,22,.92);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}}
nav.toc .scroll{{display:flex;gap:4px;overflow-x:auto;padding:8px 0;white-space:nowrap}}
nav.toc a{{flex:none;text-decoration:none;color:var(--mist);padding:8px 12px;border-radius:4px;font-size:15px}}
nav.toc a:hover,nav.toc a:focus-visible{{color:#fff;background:rgba(219,230,255,.08)}}
html{{scroll-padding-top:64px;scroll-behavior:smooth}}
@media(max-width:900px){{nav.toc{{position:static}}}}
</style>
<header class="hero"><div class="wrap">
  <div>
    <p class="kick">Un avión de papel contra la gravedad · beta</p>
    <h1>Papiro</h1>
    <p>Mil grullas de papel cumplen un deseo. La tormenta se llevó las últimas montaña adentro, y solo hay una forma de papel lo bastante rápida para traerlas de vuelta.</p>
    <div class="cta"><a class="play" href="./">▶ Jugar ahora</a><a class="sec" href="#historia">La historia</a><a class="sec" href="#objetivo">Cómo se juega</a></div>
    <p class="free">Gratis, en el navegador del móvil o del ordenador, sin instalar nada.</p>
    <div class="facts"><div>{n_levels}<small>niveles + tutorial</small></div><div>1000<small>grullas por devolver</small></div><div>3<small>niveles extra</small></div><div>1<small>reto nuevo cada día</small></div></div>
  </div>
  <div class="art" aria-hidden="true"><div class="glow"></div>{ICON['plane']}<i class="c1">{ICON['relic']}</i><i class="c2">{ICON['relic']}</i><i class="c3">{ICON['relic']}</i></div>
</div></header>
<nav class="toc" aria-label="Secciones"><div class="wrap scroll">
  <a href="#historia">Historia</a><a href="#contrarreloj">Contrarreloj</a><a href="#taller">El taller</a><a href="#objetivo">Cómo se juega</a><a href="#controles">Controles</a><a href="#vuelo">El vuelo</a><a href="#peligros">Peligros</a>
  <a href="#premios">Premios</a><a href="#puntos">Puntuación</a><a href="#niveles">Niveles</a><a href="#extras">Extras y reto</a><a href="#tormenta">Expansión</a><a href="#consejos">Consejos</a><a href="#ajustes">Ajustes</a>
</div></nav>

<style>
section{{padding:44px 0 8px}}
section h2{{font-size:clamp(28px,4vw,38px);margin-bottom:6px}}
section h2+p.lead{{color:#c6d4f2;font-size:19px;margin:0 0 20px;max-width:70ch}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:18px 20px}}
.card h3{{font-size:19px;margin-bottom:8px}}
.card ul{{margin:0;padding-left:20px}}
.card li{{margin:4px 0}}
kbd{{font:600 14px "Alegreya Sans",sans-serif;border:1px solid rgba(219,230,255,.45);border-bottom-width:3px;border-radius:4px;padding:1px 7px;color:#fff;white-space:nowrap}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;counter-reset:s}}
.steps div{{border-left:2px solid rgba(219,230,255,.4);padding:4px 0 4px 14px}}
.steps b{{display:block;font-family:"Cinzel",Georgia,serif}}
</style>
<main>
<style>
.story{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;counter-reset:ch}}
.story article{{position:relative;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:20px 20px 18px}}
.story article::before{{counter-increment:ch;content:counter(ch,upper-roman);position:absolute;top:12px;right:16px;font:700 15px "Cinzel",Georgia,serif;color:var(--mist)}}
.story h3{{font-size:20px;margin:0 0 8px;padding-right:30px}}
.story p{{margin:0;color:#c6d4f2}}
.legend{{display:grid;grid-template-columns:88px minmax(0,1fr);gap:20px;align-items:center;margin-top:20px;padding:20px 22px;border:1px solid rgba(255,232,190,.35);border-radius:6px;background:linear-gradient(90deg,rgba(255,232,190,.08),transparent)}}
.legend svg{{width:88px;height:88px;filter:drop-shadow(0 0 12px rgba(255,232,190,.45))}}
.legend h3{{font-size:20px;color:#ffe9c4;margin-bottom:6px}}
.legend p{{margin:0;color:#d8ccb4}}
@media(max-width:560px){{.legend{{grid-template-columns:1fr}}.legend svg{{width:64px;height:64px}}}}
.speed{{background:linear-gradient(180deg,transparent,rgba(120,230,160,.06) 30%,rgba(120,230,160,.06) 70%,transparent)}}
.speed .card h3 .tag{{font:700 13px "Alegreya Sans",sans-serif;color:#9fe8b0;margin-left:6px}}
.split{{font:700 20px "Cinzel",Georgia,serif;font-variant-numeric:tabular-nums}}
.split.a{{color:#9fe8b0}}.split.b{{color:#ffb37a}}
.recs{{margin-top:18px;display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:16px}}
@media(max-width:800px){{.recs{{grid-template-columns:1fr}}}}
.recs ol{{list-style:none;margin:0;padding:0;columns:2 260px;column-gap:24px}}
.recs li{{break-inside:avoid;display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:8px;align-items:baseline;padding:5px 0;border-bottom:1px solid var(--line)}}
.recs li .n{{font-family:"Cinzel",Georgia,serif;color:var(--mist)}}
.recs li .t{{font:700 16px "Cinzel",Georgia,serif;color:#fff;font-variant-numeric:tabular-nums}}
.recs li small{{display:block;color:var(--mist);font-size:13px}}
.recs li.empty{{display:block;color:var(--mist)}}
.grid4{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}}
.daily{{border-color:rgba(255,214,140,.5);background:linear-gradient(90deg,rgba(255,214,140,.1),transparent)}}
.daily h3{{color:#ffe7bd}}
</style>
<section id="historia"><div class="wrap">
  <h2>La historia</h2>
  <p class="lead">Papiro no vuela por volar: cada grulla que rescatas es parte de un deseo que aún puede cumplirse.</p>
  <div class="story">
    <article><h3>La plegadora</h3><p>En un pueblo al pie de la montaña, una vieja plegadora de papel llevaba toda la vida doblando grullas. Dicen que quien pliega mil ve cumplido un deseo. A ella ya casi no le faltaban.</p></article>
    <article><h3>La tormenta</h3><p>La noche en que iba a terminar, una tormenta abrió de golpe la ventana y se llevó mil grullas montaña adentro y las repartió por grietas y cavernas donde nunca entra la luz.</p></article>
    <article><h3>La última hoja</h3><p>Las grullas planean despacio y la montaña es profunda: para alcanzarlas hacía falta algo más rápido. Con la última hoja que le quedaba no plegó una grulla. Plegó un avión, y lo llamó Papiro.</p></article>
    <article><h3>Contra el reloj</h3><p>Lejos de las manos que la plegaron, la humedad de la cueva va ablandando cada grulla. Por eso cada segundo cuenta: cruza las cavernas, rescátalas y llega al Corazón de la montaña lo antes posible.</p></article>
  </div>
  <div class="legend">{ICON['relic']}<div><h3>La leyenda de las mil grullas</h3><p>En Japón, la grulla es símbolo de larga vida y buena fortuna, y una antigua tradición cuenta que quien pliega mil grullas de papel —un <i>senbazuru</i>— ve cumplido un deseo. Todavía hoy se regalan guirnaldas de mil grullas a quien está enfermo, a los recién casados o como ofrenda por la paz. En Papiro, cada grulla que llevas hasta la meta vuelve a casa. Cuando devuelvas mil, se cumplirá tu deseo.</p></div></div>
</div></section>

<section id="contrarreloj" class="speed"><div class="wrap">
  <h2>Cada segundo cuenta</h2>
  <p class="lead">Los puntos te abren niveles, pero lo que de verdad enfrenta a los pilotos es el cronómetro. Papiro te da todo lo necesario para bajar tus tiempos décima a décima.</p>
  <div class="grid4">
    <div class="card"><h3>Tu fantasma</h3>Tu mejor vuelo de cada nivel vuela contigo como una silueta punteada. Si aún no has superado el nivel, es el que llegó más lejos; si ya lo superaste, el más rápido. Se guarda solo en tu dispositivo.</div>
    <div class="card"><h3>Medallas</h3>Cada nivel tiene tres tiempos que batir: bronce, plata y oro. Tu mejor tiempo decide la medalla, que se ve en el menú de niveles; durante el vuelo, el marcador te recuerda cuánto necesitas para la siguiente.</div>
    <div class="card"><h3>Parciales en directo</h3>Al 25, 50 y 75 % del recorrido y en la meta, junto al cronómetro aparece cuánto le sacas a tu mejor vuelo: <span class="split a">−0,42 s</span> si vas por delante, <span class="split b">+0,31 s</span> si vas por detrás.</div>
    <div class="card"><h3>Clasificación mundial</h3>Al superar un nivel puedes publicar tu marca con un apodo. Cada nivel tiene dos tablas, mejor puntuación y mejor tiempo, y la tarjeta final te dice qué puesto tendría tu tiempo.</div>
    <div class="card daily"><h3>★ Retos del día</h3>Tres cada día: distancia en un nivel extra, contrarreloj en un nivel del juego y contrarreloj en un nivel de la tormenta. Los mismos para todos, cada uno con su clasificación. Intentos ilimitados hasta medianoche (hora de Canarias). Si juegas días seguidos sumas una racha: a los 3, 7 y 14 días ganas papeles y estelas para el taller.</div>
  </div>
  <div class="recs">
    <div class="card"><h3>Récords de tiempo <span class="tag" id="recState">en directo</span></h3><ol id="recList"><li class="empty">Cargando los récords…</li></ol></div>
    <div class="card daily"><h3>Reto de hoy <span class="tag" id="dayName"></span></h3><ol id="dayList" style="columns:1"><li class="empty">Cargando…</li></ol><p style="margin:10px 0 0;font-size:15px"><a href="./">Juega el reto de hoy →</a></p></div>
  </div>
</div></section>

<style>
.taller{{background:linear-gradient(180deg,transparent,rgba(255,232,190,.05) 30%,rgba(255,232,190,.05) 70%,transparent)}}
.taller figure{{margin:0 0 18px;border:1px solid var(--line);border-radius:6px;overflow:hidden}}
.taller figure img{{display:block;width:100%;height:auto}}
.wish{{border-color:rgba(255,232,190,.45);background:linear-gradient(90deg,rgba(255,232,190,.1),transparent)}}
.wish h3{{color:#ffe9c4}}
</style>
<section id="taller" class="taller"><div class="wrap">
  <h2>El taller</h2>
  <p class="lead">Una cueva tranquila donde cuelgan las grullas que has devuelto. Cada una te acerca a un papel o una estela nuevos para tu avión.</p>
  {('<figure>' + img('taller.png', 'El taller: el avión con papel de rayas y estela de pétalos, y el selector de colores', 1100) + '</figure>') if shots else ''}
  <div class="grid4">
    <div class="card"><h3>Papeles</h3>Colores y estampados que se abren cada 50 grullas, desde la primera a las 25.</div>
    <div class="card"><h3>Estelas</h3>De colores, chispas, pétalos, estrellas, confeti… Se abren entre medias: a las 75, 125, 175 grullas…</div>
    <div class="card"><h3>Logros</h3>Ocho retos —un rango S, la cima, las tres galerías, el contrarreloj…— con papeles y estelas que no se consiguen de otra forma.</div>
    <div class="card wish"><h3>✦ El deseo</h3>Con mil grullas se cumple: eliges libremente el color de tu avión y de su estela.</div>
  </div>
  <p style="color:var(--mist);font-size:15px;margin-top:14px">Cada nivel guarda solo su parte de las mil —más cuanto más difícil es—, y el taller te dice dónde quedan. Para devolverlas todas hay que recorrer la montaña entera.</p>
</div></section>

<section id="objetivo"><div class="wrap">
  <h2>Llega a la meta, entero y con puntos</h2>
  <p class="lead">Cada nivel empieza en la plataforma de <b>Salida</b> y termina bajo el arco de luz de la <b>Meta</b>. El cronómetro arranca con tu primer impulso.</p>
  <div class="steps">
    <div><b>Despega</b>Activa el propulsor para salir de la plataforma.</div>
    <div><b>Esquiva</b>Rozar la piedra no pasa nada; lo que brilla en ámbar rompe el avión.</div>
    <div><b>Recoge</b>Premios y grullas de papel suman puntos y te ayudan.</div>
    <div><b>Supera el mínimo</b>Al llegar, si tu puntuación alcanza el mínimo del nivel, se abre el siguiente.</div>
  </div>
</div></section>

<section id="controles"><div class="wrap">
  <h2>Controles</h2>
  <p class="lead">El avión apunta hacia donde le dices y el propulsor lo empuja en esa dirección. En móvil se juega con el teléfono en horizontal.</p>
  <div class="grid2">
    <div class="card"><h3>Ordenador</h3><ul>
      <li><b>Ratón</b>: el morro del avión apunta hacia el cursor.</li>
      <li><kbd>Espacio</kbd> mantenido (o clic izquierdo): propulsor.</li>
      <li><kbd>Espacio</kbd> dos veces seguidas o <kbd>Mayús</kbd>: Impulso (cuando lo tengas). El doble toque se puede desactivar en los ajustes.</li>
      <li><kbd>R</kbd>: reiniciar el nivel · <kbd>Enter</kbd>: siguiente nivel o reintentar.</li>
      <li><kbd>Esc</kbd> o <kbd>M</kbd>: menú de niveles.</li>
    </ul></div>
    <div class="card"><h3>Móvil y tableta</h3><ul>
      <li><b>Primer dedo</b>: toca cualquier punto libre y aparece un joystick flotante; deslízalo para orientar el avión.</li>
      <li><b>Segundo dedo</b> mantenido en cualquier parte: propulsor.</li>
      <li><b>Impulso</b>: toca dos veces con el dedo propulsor o pulsa el botón <b>»</b> de abajo a la derecha. Si se te dispara sin querer, desactiva el doble toque en los ajustes y usa solo el botón.</li>
      <li>Botones de arriba: <b>↻</b> reiniciar, <b>♪</b> sonido, <b>☰</b> niveles.</li>
      <li>Si pones el móvil en vertical, el juego se pausa hasta que lo gires.</li>
    </ul></div>
  </div>
</div></section>

<style>
.phys{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}}
.phys div{{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px 16px}}
.phys b{{display:block;font-family:"Cinzel",Georgia,serif;font-size:17px;margin-bottom:4px}}
.bar{{height:10px;border-radius:5px;background:rgba(219,230,255,.12);overflow:hidden;margin:10px 0 4px}}
.bar i{{display:block;height:100%;background:linear-gradient(90deg,#ff8f3f,#ffc08a 30%,#dbe6ff 60%)}}
</style>
<section id="vuelo"><div class="wrap">
  <h2>Así vuela el avión</h2>
  <p class="lead">La gravedad nunca se apaga. Entender la inercia y el planeo es la diferencia entre un vuelo limpio y un choque.</p>
  <div class="phys">
    <div><b>Propulsor</b>Mientras lo mantienes, el avión acelera hacia donde apunta el morro. Apuntando hacia arriba ganas altura; en horizontal ganas velocidad.</div>
    <div><b>Inercia</b>Al soltar, el avión conserva su velocidad y sigue avanzando mientras la gravedad lo baja poco a poco.</div>
    <div><b>Planeo</b>Como un avión de papel de verdad, cuanto más rápido vuela de frente, más despacio cae. Si sueltas los controles, el morro se alinea solo con la trayectoria.</div>
    <div><b>Velocidad máxima</b>Hay un tope de velocidad. Solo el Impulso lo supera durante un instante.</div>
    <div><b>Golpes</b>Puedes rozar y apoyarte en la piedra. Un choque fuerte daña el avión según la velocidad del impacto; uno de frente a toda velocidad lo rompe de golpe.
      <div class="bar" aria-hidden="true"><i></i></div><small style="color:var(--mist)">La barra de arriba a la derecha muestra el estado: blanca, anaranjada y ámbar al final.</small></div>
  </div>
</div></section>

<style>
.items{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}}
.item{{display:grid;grid-template-columns:64px minmax(0,1fr);gap:14px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px 16px}}
.item svg{{width:64px;height:64px}}
.item h3{{font-size:18px;margin:2px 0 4px}}
.item p{{margin:0;color:#c6d4f2}}
.item .pts{{display:inline-block;margin-top:6px;font-family:"Cinzel",Georgia,serif;font-size:15px;color:#fff}}
.item.bad{{border-color:rgba(255,143,63,.35)}}
.item.bad h3{{color:#ffc08a}}
</style>
<section id="peligros"><div class="wrap">
  <h2>Peligros de la caverna</h2>
  <p class="lead">La regla de oro: <b>la piedra azulada se puede tocar con cuidado; todo lo que brilla en ámbar rompe el avión al instante</b>, salvo que lleves escudo.</p>
  <div class="items">
    <div class="item">{ICON['rock']}<div><h3>Roca</h3><p>Pilares, túneles y paredes. Rozarlos es seguro; los golpes fuertes dañan.</p></div></div>
    <div class="item">{ICON['mover']}<div><h3>Bloques móviles</h3><p>Suben y bajan colgados de cadenas. Desde el nivel {first_door} tapan un hueco en un marco de piedra: espera a que se abra el paso, arriba o abajo.</p></div></div>
    <div class="item bad">{ICON['spikes']}<div><h3>Espinas</h3><p>En el suelo y, desde el nivel {first_top}, también en el techo. Rotura instantánea.</p></div></div>
    <div class="item bad">{ICON['orb']}<div><h3>Erizos</h3><p>Masas de espinas flotantes con núcleo incandescente. Desde el nivel {first_mov} algunos se mueven arriba y abajo.</p></div></div>
    <div class="item bad">{ICON['fan']}<div><h3>Aspas</h3><p>Cruces de espinas que giran. Pasa por encima o por debajo, o cuela el avión entre sus brazos.</p></div></div>
    <div class="item">{ICON['lamp']}<div><h3>Faroles</h3><p>Luces verdosas colgadas del techo. Son decoración: no hacen nada ni se recogen.</p></div></div>
  </div>
</div></section>

<section id="premios"><div class="wrap">
  <h2>Premios</h2>
  <p class="lead">Todos suman puntos. Vuelve a aparecer todo al reiniciar el nivel, también el Impulso.</p>
  <div class="items">
    <div class="item">{ICON['heal']}<div><h3>Esencia</h3><p>Repara 35 puntos del avión (hasta el 100%).</p><span class="pts">+150 puntos</span></div></div>
    <div class="item">{ICON['time']}<div><h3>Reloj de arena</h3><p>Resta 2 segundos al cronómetro, que también cuentan en la puntuación, pero nunca lo deja por debajo de la mitad de lo que llevas volado. Elige bien a cuáles merece la pena desviarse.</p><span class="pts">+50 puntos</span></div></div>
    <div class="item">{ICON['shield']}<div><h3>Escudo</h3><p>Te salva una vez de las espinas o de un choque que te rompería. El avión rebota y queda intocable un segundo. Mientras lo llevas, verás un anillo violeta.</p><span class="pts">+300 puntos</span></div></div>
    <div class="item">{ICON['dash']}<div><h3>Impulso</h3><p>Desbloquea una embestida hacia donde apunta el morro, más rápida que la velocidad máxima normal. Se recarga en 1,2 segundos.</p><span class="pts">+300 puntos</span></div></div>
    <div class="item">{ICON['relic']}<div><h3>Grulla de papel</h3><p>El premio especial y el corazón de la historia: las grullas perdidas de la plegadora. Tres por nivel, casi siempre en sitios arriesgados (junto a espinas, entre brazos de aspas, pegadas al techo). Las que llevas a la meta cuentan para <a href="#taller">el taller</a>.</p><span class="pts">+1.000 puntos</span></div></div>
  </div>
</div></section>

<style>
.score{{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:18px}}
@media(max-width:800px){{.score{{grid-template-columns:1fr}}}}
table{{width:100%;border-collapse:collapse;font-size:16px}}
th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{color:var(--mist);font-weight:500;font-size:14px}}
td.n{{font-family:"Cinzel",Georgia,serif;color:#fff}}
td.f{{color:#c6d4f2;font-size:15px}}
.tz{{display:block;font-size:13px;color:#cdb8ff}}
.ranks{{display:flex;gap:14px;flex-wrap:wrap;margin:8px 0 4px}}
.ranks div{{display:flex;align-items:center;gap:10px}}
.ranks i{{font:700 22px "Cinzel",Georgia,serif;font-style:normal;width:38px;height:38px;display:grid;place-items:center;border:1px solid rgba(219,230,255,.5);transform:rotate(45deg)}}
.ranks i span{{transform:rotate(-45deg)}}
.ranks .s i{{box-shadow:0 0 16px rgba(190,220,255,.6);color:#fff}}
.scroll{{overflow-x:auto}}
.callout{{border-left:3px solid var(--ember);padding:10px 16px;background:rgba(255,143,63,.07);margin-top:14px}}
</style>
<section id="puntos"><div class="wrap">
  <h2>La puntuación decide si avanzas</h2>
  <p class="lead">Llegar a la meta no basta: cada nivel pide una <b>puntuación mínima</b>. Si no la alcanzas, el juego te dice exactamente cuántos puntos te faltaron.</p>
  <div class="score">
    <div class="card"><h3>Cómo se suman los puntos</h3>
      <table>
        <tr><th>Concepto</th><th>Puntos</th></tr>
        <tr><td>Tiempo</td><td>100 por cada segundo por debajo del tiempo de referencia del nivel</td></tr>
        <tr><td>Esencia</td><td>150</td></tr><tr><td>Reloj de arena</td><td>50 (y 200 más por los 2 s que resta)</td></tr>
        <tr><td>Escudo e Impulso</td><td>300 cada uno</td></tr>
        <tr><td>Grulla de papel</td><td>1.000 cada una</td></tr>
        <tr><td>Estado del avión</td><td>10 por cada punto de vida al llegar (hasta 1.000)</td></tr>
        <tr><td>Colección completa</td><td>1.000 extra si recoges todos los premios y las tres grullas</td></tr>
      </table>
    </div>
    <div class="card"><h3>Rangos</h3>
      <p style="margin:0 0 6px;color:#c6d4f2">Al superar un nivel recibes un rango según el porcentaje de la puntuación máxima posible del nivel (la que harías cogiéndolo todo, intacto y en la mitad del tiempo de referencia).</p>
      <div class="ranks"><div class="s"><i><span>S</span></i>60 %</div><div><i><span>A</span></i>45 %</div><div><i><span>B</span></i>35 %</div><div><i><span>C</span></i>menos</div></div>
      <div class="callout">El menú guarda tu mejor rango, tu mejor puntuación y las grullas conseguidas en cada nivel.</div>
    </div>
  </div>
</div></section>

<section id="niveles"><div class="wrap">
  <h2>Los {n_levels} niveles</h2>
  <p class="lead">El <b>Tutorial</b> enseña los controles y los premios en un recorrido seguro, sin puntuación mínima. Después, cada nivel es más largo, con huecos más estrechos y obstáculos más rápidos. El <b>nivel 17, «Las tres galerías»</b>, se abre al superar el 16 y es el primero con varios caminos: arriba el rápido, en medio el de las grullas y abajo el seguro. Puedes cambiar de camino a mitad del nivel.</p>
  <div class="scroll"><table>
    <tr><th>#</th><th>Nivel</th><th>Mínimo</th><th>Tiempo de ref.</th><th>Premios</th><th>Grullas</th><th>Para rango S</th><th>Qué encontrarás</th></tr>
    {''.join(rows)}
  </table></div>
  <h3 class="gh">Galería de niveles</h3>
  <div class="gallery">{''.join(gallery)}</div>
  <p style="color:var(--mist);font-size:15px">Una partida correcta (la mayoría de premios, alguna grulla y el avión con buena vida) supera con holgura los primeros niveles. Los últimos exigen recoger casi todo y al menos una o dos grullas.</p>
</div></section>

<style>
.gh{{font-size:24px;margin:26px 0 12px}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}}
.shot{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden}}
.shot img,.storm .feat img,.stormhero img{{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}}
.shot figcaption{{padding:10px 14px 12px;font-size:15px;line-height:1.35}}
.shot figcaption b{{display:block;font-family:"Cinzel",Georgia,serif;font-size:16px}}
.shot figcaption span{{color:var(--mist)}}
.shot figcaption i{{display:block;font-style:normal;font-size:13px;color:#cdb8ff;margin-top:2px}}
.storm .feat{{padding:0!important;overflow:hidden}}
.storm .feat .tx{{padding:12px 16px 14px}}
.storm .feat .noimg{{aspect-ratio:16/9;display:grid;place-items:center;background:repeating-linear-gradient(135deg,rgba(205,184,255,.06) 0 14px,transparent 14px 28px);color:#cdb8ff;font-size:14px}}
.stormhero{{margin:0 0 16px;border:1px solid rgba(205,184,255,.3);border-radius:6px;overflow:hidden}}
.stormhero figcaption{{padding:8px 14px;font-size:15px;color:var(--mist)}}
.storm{{background:linear-gradient(180deg,transparent,rgba(80,60,150,.14) 30%,rgba(80,60,150,.14) 70%,transparent);padding-bottom:30px}}
.storm .feats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}}
.storm .feat{{background:var(--card);border:1px solid rgba(205,184,255,.25);border-radius:6px;padding:14px 16px}}
.storm .feat b{{display:block;font-family:"Cinzel",Georgia,serif;font-size:17px}}
.storm .feat i{{font-style:normal;font-size:13px;color:#cdb8ff}}
</style>
<section id="extras"><div class="wrap">
  <h2>Niveles extra y reto del día</h2>
  <p class="lead">Tres niveles sin meta que se generan mientras vuelas: llega lo más lejos que puedas antes de romper el avión. La distancia, los premios, las grullas y las acrobacias suman puntos.</p>
  <div class="grid2">
    <div class="card"><h3>» Velocidad</h3>Pisa a fondo por un corredor sin muros verticales. Los anillos te lanzan más allá del límite de velocidad y el viento a favor también.</div>
    <div class="card"><h3>» Acrobacia</h3>Encadena anillos para multiplicar el combo y haz loopings completos (una vuelta entera en menos de 3 segundos) para ganar puntos extra.</div>
    <div class="card"><h3>» Caída libre</h3>Lánzate en picado por un pozo vertical. Esquiva las cornisas con espinas y usa los anillos para caer aún más rápido.</div>
  </div>
  <div class="grid2" style="margin-top:16px">
    <div class="card"><h3>Cómo se abren</h3>Supera <b>3 niveles seguidos con rango A o S</b> y se abre un nivel extra con <b>3 vidas</b>; cada vuelo gasta una. Los tres se van turnando: cada racha abre el siguiente.</div>
    <div class="card daily"><h3>★ El reto del día, abierto a todos</h3>No hace falta racha: desde el menú juegas los tres retos del día sin gastar vidas y con intentos ilimitados: distancia en un extra, contrarreloj en un nivel del juego y contrarreloj en uno de la tormenta (aunque aún no lo hayas abierto). El recorrido es el mismo para todos, así que cada clasificación es una carrera de verdad.</div>
  </div>
</div></section>

<section id="tormenta" class="storm"><div class="wrap">
  <h2>Expansión «La tormenta»</h2>
  <p class="lead">Ya disponible en la beta, como regalo de Navidad: 20 niveles nuevos (T1 a T20) donde el avión deja las cuevas planas y sube, baja y vuela hacia la izquierda. Están en el menú, debajo de los niveles; cada uno se abre al superar el anterior. Algunas novedades asoman también en los niveles 10 a 16.</p>
  {('<figure class="stormhero">' + img('exp_tormenta.jpg', 'Tormenta: viento y lluvia a la vez en el nivel 14', 1100) + '<figcaption>Tormenta en el nivel 14: el viento empuja y la lluvia empapa el avión a la vez.</figcaption></figure>') if shots else ''}
  <div class="feats">
    <div class="feat">{img('exp_lluvia.jpg', 'Lluvia en el nivel 10', 640)}<div class="tx"><b>Lluvia</b>El papel mojado pesa más, cae más rápido y se tambalea.<br><i>Adelanto en el nivel 10</i></div></div>
    <div class="feat">{img('exp_turbina.jpg', 'Turbina en el nivel 11', 640)}<div class="tx"><b>Turbinas</b>Un chorro de aire que te lanza hacia donde apunta. Déjate llevar por él para superar muros altos.<br><i>Adelanto en el nivel 11</i></div></div>
    <div class="feat">{img('exp_viento.jpg', 'Viento en el nivel 12', 640)}<div class="tx"><b>Viento</b>Ráfagas en contra que te frenan, te empujan y hacen temblar el morro.<br><i>Adelanto en el nivel 12</i></div></div>
    <div class="feat">{img('exp_gravedad.jpg', 'Campo de gravedad invertida en el nivel 13', 640)}<div class="tx"><b>Gravedad invertida</b>Dentro del campo violeta caes hacia el techo. Propulsa hacia abajo para no rozar sus espinas.<br><i>Adelanto en el nivel 13</i></div></div>
    <div class="feat">{'<div class="noimg">En desarrollo</div>' if shots else ''}<div class="tx"><b>Portales de papel</b>Pliegues que te llevan a otra parte de la cueva sin perder velocidad.<br><i>Desde T13</i></div></div>
    <div class="feat">{'<div class="noimg">En desarrollo</div>' if shots else ''}<div class="tx"><b>Oscuridad</b>Galerías sin luz donde solo ves lo que alumbra tu farol, y un relámpago de vez en cuando.<br><i>Desde T9</i></div></div>
  </div>
  <p style="color:var(--mist);font-size:15px">Además: el agua que sube y te persigue (T4), compuertas que se abren con interruptores (T10), viento que cambia de sentido (T11) y una grulla que hay que llevar sana y salva hasta la meta (T12). Los últimos niveles lo combinan todo.</p>
</div></section>

<section id="consejos"><div class="wrap">
  <h2>Consejos de piloto</h2>
  <div class="grid2">
    <div class="card"><h3>Vuela con toques cortos</h3>Pulsos breves de propulsor dan más control que mantenerlo. Deja que el planeo haga el resto.</div>
    <div class="card"><h3>Apunta antes de propulsar</h3>El empuje sigue al morro. Orienta primero el avión y luego acelera.</div>
    <div class="card"><h3>Guarda el Impulso</h3>Úsalo para cruzar las aspas o una puerta móvil en el momento justo, no para ir más rápido en línea recta.</div>
    <div class="card"><h3>El escudo da segundas oportunidades</h3>Con escudo puedes arriesgar a por una grulla junto a las espinas. Sin él, piénsalo dos veces.</div>
    <div class="card"><h3>La vida también puntúa</h3>Llegar intacto vale hasta 1.000 puntos. Una esencia antes de la meta puede darte el mínimo.</div>
    <div class="card"><h3>Mira el contador</h3>Arriba a la izquierda ves el mínimo del nivel y los premios y grullas que llevas.</div>
    <div class="card"><h3>Corre contra tu fantasma</h3>Cuando ya domines un nivel, sigue a tu fantasma y busca dónde le ganas tiempo. Los parciales te dicen en qué tramo lo has conseguido.</div>
    <div class="card"><h3>Reintenta sin pensarlo</h3>Tras un choque, toca la pantalla o pulsa <kbd>Espacio</kbd> y vuelves a volar al momento. La tarjeta te dice hasta qué porcentaje del recorrido llegaste.</div>
  </div>
</div></section>

<section id="ajustes" style="padding-bottom:50px"><div class="wrap">
  <h2>Sonido, progreso y ajustes</h2>
  <div class="grid2">
    <div class="card"><h3>Sonido</h3>El juego tiene música ambiental y efectos generados en el propio navegador. Empiezan con tu primer toque o clic. El botón <b>♪</b> lo silencia todo, y el menú de niveles tiene volumen para música y efectos.</div>
    <div class="card"><h3>Progreso guardado</h3>Los niveles desbloqueados, tus mejores puntuaciones, tiempos, rangos, grullas, fantasmas y lo que abras en el taller se guardan en el navegador del dispositivo donde juegas. Si cambias de navegador o de dispositivo, empiezas de cero.</div>
    <div class="card"><h3>Fantasma y estadísticas</h3>En <b>Ajustes</b> (⚙ en el menú) puedes desactivar el fantasma y las estadísticas anónimas que nos ayudan a mejorar el juego. Más detalles en la <a href="privacidad.html">política de privacidad</a>.</div>
    <div class="card"><h3>Instálalo como app</h3><b>Android (Chrome)</b>: menú ⋮ → «Añadir a pantalla de inicio» o «Instalar aplicación». <b>iPhone (Safari)</b>: botón compartir → «Añadir a pantalla de inicio». Se abre a pantalla completa, y cuando haya una versión nueva el juego te mostrará un botón <b>Actualizar</b>.</div>
  </div>
</div></section>
</main>
<section style="padding:30px 0 40px;text-align:center"><div class="wrap">
  <h2 style="font-size:clamp(26px,4vw,34px)">Las grullas te esperan</h2>
  <p style="color:#c6d4f2;margin:8px 0 18px">Mil grullas esperan en la montaña. ¿Cuánto tardarás en traerlas de vuelta?</p>
  <div class="cta" style="justify-content:center"><a class="play" href="./">▶ Jugar ahora</a></div>
</div></section>
<footer style="border-top:1px solid var(--line);padding:18px 0;color:var(--mist);font-size:14px"><div class="wrap">Papiro (beta) · <a href="./">Jugar</a> · <a href="privacidad.html">Privacidad</a> · ¿Ideas o fallos? Cuéntanoslo desde «Ayúdanos a mejorar» en el menú del juego. Los datos de los niveles se generan a partir de los archivos del juego.</div></footer>
<script>
(() => {{
  // Récords de tiempo y reto de hoy, leídos de la clasificación mundial del juego (solo lectura)
  const URL_ = 'https://rabruebobzbbotpkariq.supabase.co/rest/v1/rpc/', KEY = 'sb_publishable_mEljZJ-1iCkDESLFnjp_vg_4ipxq2J1';
  const NAMES = {json.dumps([lv['name'] for lv in LEVELS], ensure_ascii=False)}, IDS = {json.dumps([lv.get('special', i) for i, lv in enumerate(LEVELS)])};
  const rpc = (fn, args) => fetch(URL_ + fn, {{ method: 'POST', headers: {{ apikey: KEY, 'Content-Type': 'application/json' }}, body: JSON.stringify(args) }}).then(r => r.ok ? r.json() : Promise.reject(r.status));
  const esc = t => String(t).replace(/[&<>"']/g, c => ({{ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }})[c]);
  const sec = t => t.toLocaleString('es-ES', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }}) + ' s';
  const recList = document.getElementById('recList');
  Promise.all(NAMES.map((n, i) => i ? rpc('get_leaderboard', {{ p_level: IDS[i], p_kind: 'time', p_limit: 1 }}).then(r => r && r[0]).catch(() => null) : null))
    .then(rows => {{
      const li = rows.map((r, i) => r && r.time_s != null ? '<li><span class="n">' + i + '</span><span>' + esc(NAMES[i]) + '<small>' + esc(r.name) + '</small></span><span class="t">' + sec(r.time_s) + '</span></li>' : '').join('');
      recList.innerHTML = li || '<li class="empty">Todavía no hay récords. ¡Sé el primero!</li>';
    }}).catch(() => {{ recList.innerHTML = '<li class="empty">No se han podido cargar los récords.</li>'; document.getElementById('recState').textContent = ''; }});
  // Reto de hoy: el mismo cálculo que el juego (hora de Canarias). Desde el 25-12-2026 alternan distancia (extra) y contrarreloj (nivel normal)
  let day; try {{ day = new Intl.DateTimeFormat('sv-SE', {{ timeZone: 'Atlantic/Canary' }}).format(new Date()); }} catch (e) {{ day = new Date().toISOString().slice(0, 10); }}
  const [y, m, d] = day.split('-').map(Number), n = Math.round(Date.UTC(y, m - 1, d) / 864e5), N0 = Math.round(Date.UTC(2026, 11, 25) / 864e5), LVS = [2, 4, 1, 5, 3, 6, 8, 7];
  const crono = n >= N0 && (n - N0) % 2 === 1, lvn = crono ? LVS[Math.floor((n - N0 - 1) / 2) % LVS.length] : 0;
  document.getElementById('dayName').textContent = crono ? 'Contrarreloj · Nivel ' + lvn + ' · ' + NAMES[lvn] : ['Velocidad', 'Acrobacia', 'Caída libre'][n % 3];
  const dayList = document.getElementById('dayList');
  rpc('get_daily', {{ p_day: day, p_limit: 5 }}).then(rows => {{
    dayList.innerHTML = rows && rows.length ? rows.map(r => '<li><span class="n">' + r.pos + '</span><span>' + esc(r.name) + (crono ? '' : r.dist != null ? '<small>' + r.dist.toLocaleString('es-ES') + ' m</small>' : '') + '</span><span class="t">' + (crono && r.time_s != null ? sec(r.time_s) : r.score.toLocaleString('es-ES')) + '</span></li>').join('')
      : '<li class="empty">Nadie ha publicado todavía. ¡Sé el primero de hoy!</li>';
  }}).catch(() => {{ dayList.innerHTML = '<li class="empty">No se ha podido cargar.</li>'; }});
}})();
</script>
</body>
</html>
'''
open(out, 'w', encoding='utf-8').write(page)
print('guía escrita:', out, len(page), 'bytes')
