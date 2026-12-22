# Papiro · Diseño de la expansión «La tormenta»

Documento vivo con las decisiones de diseño de la expansión de pago. Se actualiza a medida que se decide algo nuevo.

## Mecánicas nuevas (ya adelantadas en los niveles 10–16)

| Mecánica | Efecto | Adelanto en |
|---|---|---|
| Lluvia | Empuja el avión hacia abajo y lo vuelve más pesado | Nivel 10 |
| Turbinas | Corrientes que impulsan el avión hacia un punto concreto | Nivel 11 |
| Viento | Ráfagas laterales que desestabilizan el vuelo | Nivel 12 |
| Gravedad invertida | Zonas donde el avión «cae» hacia arriba | Nivel 13 |
| Combinaciones | Viento + lluvia, turbinas + viento, gravedad + lluvia | Niveles 14–16 |
| Portales y oscuridad | Ideas pendientes de desarrollar | — |

## Estructura de los niveles (petición del 22-12-2026)

- **Más altos.** Los niveles de la expansión ocupan más espacio en vertical que los del juego base, con la cámara siguiendo al avión también arriba y abajo.
- **Varios caminos.** Cada nivel tiene varias rutas posibles hasta la meta. Las rutas se distinguen en dificultad y en recompensa: el camino arriesgado tiene más premios y grullas, el seguro es más lento.
- **Volver atrás.** En los niveles más avanzados, alguno de los caminos obliga a retroceder: por ejemplo, una llave o un interruptor al fondo de una galería que abre la ruta principal, o un callejón que solo se resuelve volviendo por otra corriente de aire.

## Consecuencias técnicas a tener en cuenta

- El generador de niveles (`tools/gen_levels.py`) y su validador deben pasar de «un recorrido de izquierda a derecha» a un **mapa con varias ramas**: el validador tiene que comprobar que existe al menos un camino completo y que cada rama lleva a algún sitio.
- El **progreso** que mide la telemetría (`progress`, de 0 a 1) ya no puede ser solo la distancia en horizontal: habrá que medirlo por tramos del mapa.
- La **cámara** y el **minimapa o indicador de meta** tienen que ayudar a orientarse cuando el nivel deja de ser lineal.
- Las puntuaciones mínimas deben contar con que no todos los jugadores elegirán el mismo camino.

## Pendiente de decidir

- Número de niveles de la expansión y su precio (idea inicial: unos 2 €).
- Si «volver atrás» usa llaves, interruptores o corrientes reversibles.
- Ajustar la dificultad con los datos de la beta (tabla `runs` en Supabase).
