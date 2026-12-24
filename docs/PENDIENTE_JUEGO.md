# Pendiente: ideas aprobadas para más adelante

Lista de mejoras acordadas en la beta (diciembre de 2026), por orden de prioridad.

## Tiempos (los jugadores se pican más con el tiempo que con los puntos)
- [x] Parciales en directo contra tu mejor vuelo (25, 50, 75 % y meta).
- [x] Tiempo en primer plano en la tarjeta final: «¡−0,42 s! Nuevo mejor tiempo», «A 0,31 s de tu mejor tiempo» y el puesto mundial en tiempo.
- [x] Clasificación mundial con el tiempo primero (24-12).
- [x] Reto del día contrarreloj (24-12): desde el 25-12 se alternan días de distancia (25, 27…) y de contrarreloj en un nivel normal (26, 28…: niveles 2, 4, 1, 5, 3, 6, 8, 7). Función `daily_kind` en Supabase.
- [x] Tiempo real y relojes en las estadísticas (24-12, 0.9.13-beta): columnas `runs.real_s` (vuelo sin descontar relojes) y `runs.clocks` (relojes de arena recogidos). Solo para medir; el jugador no lo ve.
- [ ] Reloj con coste: que cada reloj de arena exija desviarse o arriesgar (fuera de la línea rápida, junto a un peligro…) para que correr y coger relojes sean decisiones distintas. Decidir con `real_s` y `clocks`: si quien coge relojes tarda en realidad lo mismo que quien no, salen gratis y hay que moverlos; si tarda bastante más, el equilibrio ya funciona. (El 24-12 aparecieron tiempos oficiales de 0,23–1,6 s en los niveles 1 y 4 con recorridos reales de unos 7–10 s.)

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
