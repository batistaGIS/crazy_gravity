"""Ajustes de la beta (22-12-2026, 2.ª ronda): niveles 1 y 2 más amables para principiantes, según las estadísticas
(nivel 1: 130 intentos, 117 choques; zonas peores: el túnel de x≈2050 y el bloque móvil de x≈2780)."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
P = os.path.join(os.path.dirname(__file__), '..', 'levels.js')
s = open(P, encoding='utf-8').read()
m = re.search(r'window\.CG_LEVELS = (\[.*?\]);\n', s, re.S)
L = json.loads(m.group(1))
l1, l2 = L[1], L[2]
assert l1['name'] == 'La caverna' and l2['name'] == 'Galería de los ecos'
# Gravedad y daño por golpes: continúan la rampa del tutorial (que termina en el 88 %)
l1['grav'], l1['dmg'] = .85, .6
l2['grav'], l2['dmg'] = .93, .8
# Nivel 1: túnel más ancho (hueco de 180 → 290), bloque móvil más lento y con menos recorrido, esferas algo más pequeñas
for b in l1['blocks']:
    if b == [2050, 0, 480, 320]: b[3] = 270
    if b == [2050, 500, 480, 360]: b[1], b[3] = 560, 300
for mv in l1['movers']:
    if mv['x'] == 2780: mv['amp'], mv['speed'] = 110, .9
for o, r in zip(l1['orbs'], (34, 38, 32)): o['r'] = r
# Nivel 2: el ventilador del principio gira más despacio
for f in l2['fans']:
    if f['x'] == 785: f['speed'] = -1.2
s = s[:m.start(1)] + json.dumps(L, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
open(P, 'w', encoding='utf-8').write(s)
import gen_levels
for i in (1, 2):
    ok = gen_levels.validate(L[i]); ok = ok[0] if isinstance(ok, tuple) else ok
    print(L[i]['name'], 'se puede pasar' if ok else 'NO SE PUEDE PASAR')
