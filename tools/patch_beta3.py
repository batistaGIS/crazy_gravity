"""Ajustes de la beta (22-12-2026, 3.ª ronda): primer tramo del nivel 1 más amplio y nivel 3 algo más suave,
según los choques tras la 2.ª ronda (12 de 16 en x≈500–1250 del nivel 1) y la primera opinión recibida."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
P = os.path.join(os.path.dirname(__file__), '..', 'levels.js')
s = open(P, encoding='utf-8').read()
m = re.search(r'window\.CG_LEVELS = (\[.*?\]);\n', s, re.S)
L = json.loads(m.group(1))
l1, l3 = L[1], L[3]
assert l1['name'] == 'La caverna' and l3['name'] == 'Raíces hundidas'
# Nivel 1: el pilar del techo baja menos (hueco inferior de 440 → 530) y el segundo pilar del suelo es más bajo
for b in l1['blocks']:
    if b == [950, 0, 80, 420]: b[3] = 330
    if b == [1300, 470, 80, 390]: b[1], b[3] = 560, 300
# Nivel 3: un poco de ayuda (gravedad 97 %, golpes al 90 %) y el túnel de la entrada más ancho (240 → 320)
l3['grav'], l3['dmg'] = .97, .9
for b in l3['blocks']:
    if b == [620, 0, 524, 178]: b[3] = 140
    if b == [620, 418, 524, 442]: b[1], b[3] = 460, 400
s = s[:m.start(1)] + json.dumps(L, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
open(P, 'w', encoding='utf-8').write(s)
import gen_levels
for i in (1, 3):
    ok = gen_levels.validate(L[i]); ok = ok[0] if isinstance(ok, tuple) else ok
    print(L[i]['name'], 'se puede pasar' if ok else 'NO SE PUEDE PASAR')
