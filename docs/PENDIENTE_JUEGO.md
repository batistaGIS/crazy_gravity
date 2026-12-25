# Pendiente: ideas aprobadas para más adelante

Lista de mejoras acordadas en la beta (diciembre de 2026), por orden de prioridad.

## Tiempos (los jugadores se pican más con el tiempo que con los puntos)
- [x] Parciales en directo contra tu mejor vuelo (25, 50, 75 % y meta).
- [x] Tiempo en primer plano en la tarjeta final: «¡−0,42 s! Nuevo mejor tiempo», «A 0,31 s de tu mejor tiempo» y el puesto mundial en tiempo.
- [x] Clasificación mundial con el tiempo primero (24-12).
- [x] Reto del día contrarreloj (24-12): desde el 25-12 se alternan días de distancia (25, 27…) y de contrarreloj en un nivel normal (26, 28…: niveles 2, 4, 1, 5, 3, 6, 8, 7). Función `daily_kind` en Supabase.
- [x] Tiempo real y relojes en las estadísticas (24-12, 0.9.13-beta): columnas `runs.real_s` (vuelo sin descontar relojes) y `runs.clocks` (relojes de arena recogidos). Solo para medir; el jugador no lo ve.
- [x] Reloj con coste, paso 1 (24-12, 0.9.14-beta): los relojes no bajan el cronómetro de la mitad del vuelo real (`TIME_FLOOR`) y dan 50 puntos en vez de 150. Tiempos de los niveles 1 a 5 archivados en `best_time_archive` y quitados de la clasificación; el servidor solo acepta tiempos de la 0.9.14 en adelante.
- [ ] Reloj con coste, paso 2 (aplazado a la app de Android para no cambiar los tiempos durante la beta): nivel 1 con el reloj de (2660, 560) bajado a (2660, 760) y el de (4660, 330) cambiado por una esencia. Probar en el modo pruebas.
- [ ] Reloj con coste, paso 3 (aplazado a la app de Android): `tools/patch_clocks.py` para los niveles 2 a 16 (relojes en puntos con desvío o riesgo, uno por tramo, sin tocar la geometría).
- [ ] Reloj con coste, paso 4: medir con `real_s` y `clocks` (coste por reloj entre 0,6 y 1 s) y después ajustar el tiempo de referencia de los niveles 1, 4 y 5.

## Fantasma
- [x] Fantasma en el reto del día (24-12): en los días de distancia, el de ese día; en los de contrarreloj, el del nivel.
- [ ] Fantasma del líder de cada nivel: guardar recorridos en Supabase (tabla nueva y política de acceso) y avisarlo en la privacidad.

## Revisar
- [x] Opinión del 23-12 (4★): «coloca correctamente la hitbox de los powerups». Arreglado el 24-12: cuenta todo el avión (cola a morro), sigue la oscilación del premio y el alcance se ajusta al dibujo. Vigilar si suben mucho puntos y rangos.
- [x] Columna `runs.daily` para las partidas del reto (24-12).
- [x] Tarjeta de fin de nivel en el iPhone SE: botones más compactos y «» Acrobacia» en vez de «» Jugar Acrobacia» (24-12).

## Taller (24-12)
- [x] Grullas devueltas, 22 papeles, 19 estelas y el deseo (color libre) con 1000.
- [x] Mil grullas repartidas por niveles (cupos) y 150 en extras y reto (5 al día).
- [x] Logros en las hornacinas: Rango S, La cima, Tres galerías, Coleccionista, Contrarreloj, Sin un rasguño, Constancia y En racha; cada uno abre un papel o una estela propios.
- [x] Nivel 17: un reloj de arena menos en la ruta de arriba (ahora una esencia).
- [ ] Contar el taller, las estelas, los logros y el contrarreloj en la web (`tools/build_guide.py`).

## Seguimiento
- [ ] Vigilar puntos y rangos tras el cambio de la recogida de premios (24-12) y recalibrar los cortes si suben mucho.
- [ ] Confirmar con más días el efecto del nuevo inicio del nivel 1 (23-12: 29 % de éxito y ningún choque al principio, con pocas partidas).

## Mercado (25-12)
- [x] **Medallas de tiempo por nivel** (hecho en 0.9.16; umbrales sacados de los tiempos reales de la beta porque el tiempo de referencia está muy por encima de lo que se vuela: recalibrar con más datos, sobre todo niveles 9–16, y añadirlas a la expansión): bronce, plata y oro a partir del tiempo de referencia de cada nivel, para dar un objetivo a quien no aspira al récord mundial (lo que hace repetir en Trials o Trackmania). Mostrarlas en la tarjeta final y en el menú de niveles; valen también para la expansión.
- [ ] **Tráiler corto** (30-45 s) para Steam y Google Play con lo más vistoso de la tormenta: el agua que sube, un relámpago en la oscuridad, las turbinas y la grulla que te sigue. Grabar en horizontal, sin texto encima del juego, y una versión vertical para redes.

## Peticiones de los probadores (25-12)
- [x] **Impulso solo con el botón (opción)** (hecho en 0.9.16, «Impulso con doble toque» en los ajustes): un ajuste en el menú para que el impulso no salte con dos toques rápidos y solo se active con su botón. Por defecto, como ahora. Lo pidió un probador en una opinión del 24-12 (5 estrellas): a algunos se les dispara sin querer.
- **Modo carreras:** pedido en una opinión del 24-12 (5 estrellas). Idea a valorar: correr un nivel contra los fantasmas de otros jugadores (por ejemplo, los tres primeros de la clasificación) o contra amigos con un código, con salida a la vez y posición en vivo. Es un proyecto grande; mejor después de las medallas de tiempo.

## La tormenta: fallos vistos al jugar (25-12)
- [x] **T3 · A contraluz (de derecha a izquierda): los iconos de impulso apuntan al revés** (corregido en 0.9.18: el premio y el botón apuntan en el sentido del nivel). El premio de impulso dibuja sus dos flechas (») siempre hacia la derecha, también en los niveles que se vuelan hacia la izquierda; se nota sobre todo en el del inicio del nivel. Deben apuntar en el sentido del juego (LV.dir = -1 → «). Revisar también los demás niveles de derecha a izquierda (T6, T11, T19) y cualquier otro icono con sentido (flechas de cintas o turbinas, el texto «Impulso · botón »»).
- [x] **T14, T15 y T16 demasiado fáciles** (0.9.18): T14 con más pilares, pinchos, esferas y un bloque móvil entre las islas; T15 con el pliegue en el segundo piso, en un hueco estrecho entre esferas y sobre pinchos, ahorrando dos pisos en vez de cuatro; T16 con una esfera sobre el pliegue y salida antes de la compuerta, con viento en contra.

## Retos del día (25-12)
- [x] Tres retos al día (0.9.19): distancia en un extra, contrarreloj del juego base (rotación de 16 niveles) y contrarreloj de la tormenta (rotación de 20), cada uno con su clasificación; racha de días con premios a los 3, 7 y 14 días (Amanecer, Relámpago, Pergamino).
- [ ] **Más niveles extra:** solo hay tres (Velocidad, Acrobacia, Caída libre), así que el reto de distancia se repite cada tres días. Pensar extras nuevos, por ejemplo uno con lluvia y viento, uno a oscuras, uno con el agua subiendo o uno de la tormenta hacia la izquierda.
