"""Ajustes de la beta (23-12-2026, 4.ª ronda): inicio del nivel 1 más amable.
Según los datos del 22 y 23 de diciembre, de los intentos de las sesiones que nunca superan el nivel 1,
algo más de la mitad acaba contra el primer pilar del suelo (x≈720, a unos 3 s de la salida).
El pilar se retrasa y se baja para dejar un tramo de vuelo libre, y se añade un letrero de ayuda."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
P = os.path.join(os.path.dirname(__file__), '..', 'levels.js')
s = open(P, encoding='utf-8').read()
m = re.search(r'window\.CG_LEVELS = (\[.*?\]);\n', s, re.S)
L = json.loads(m.group(1))
l1 = L[1]
assert l1['name'] == 'La caverna'
# Primer pilar: de x=720 (cima a 620, 240 de alto) a x=860 (cima a 720, 140 de alto)
n = 0
for b in l1['blocks']:
    if b == [720, 620, 80, 240]: b[0], b[1], b[3] = 860, 720, 140; n += 1
assert n == 1, 'no se encontró el primer pilar'
# Letrero al empezar (se oculta al pasar x=1250 o a los 7 s)
l1['signs'] = [{'x': 300, 'x2': 1250, 'tmax': 7,
                'd': 'Vuela con toques cortos de ESPACIO: apunta un poco hacia arriba para saltar los pilares y deja que el avión planee.',
                't': 'Vuela con toques cortos del dedo propulsor: apunta un poco hacia arriba para saltar los pilares y deja que el avión planee.'}]
s = s[:m.start(1)] + json.dumps(L, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
open(P, 'w', encoding='utf-8').write(s)
import gen_levels
ok = gen_levels.validate(L[1]); ok = ok[0] if isinstance(ok, tuple) else ok
print(L[1]['name'], 'se puede pasar' if ok else 'NO SE PUEDE PASAR')
