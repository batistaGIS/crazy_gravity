# Papiro · Pendiente para la app de Android

Lista de cosas a recordar cuando se haga la versión de Android (Google Play).

## Privacidad (recordatorio pedido el 22-12-2026)

- **Revisar y ampliar la política de privacidad** (`privacidad.html`) antes de publicar en Google Play. La tienda exige un enlace a una política de privacidad, aunque el juego no recoja datos personales.
- Rellenar el formulario de **Seguridad de los datos** de Google Play de forma coherente con la política: estadísticas anónimas de juego, opiniones, apodo de la clasificación.
- Si se añaden compras dentro de la app (expansión de pago) o cualquier otro servicio (anuncios, inicio de sesión, analítica de terceros), actualizar la política y el formulario.
- Valorar que un abogado revise la política si el juego pasa a ser comercial.
- Situación actual (web beta): estadísticas anónimas sin consentimiento previo siguiendo la guía de la AEPD sobre medición de audiencia (enero de 2024), sin identificador persistente, desactivables en Ajustes, con borrado automático a los 25 meses (tarea `papiro-borrar-antiguos` en Supabase) y fuentes servidas desde el propio sitio.

## Base de datos (anotado el 24-12-2026)

- **La app usa el mismo proyecto de Supabase que la web**: mismas tablas, misma clasificación y mismo reto del día para todos. Con Capacitor no hay que cambiar la conexión.
- **Añadir la plataforma** (`web` o `android`) a `runs`, `best`, `daily_best` y `feedback`, para separar estadísticas y marcas. Hoy `device` solo distingue táctil u ordenador, y un móvil en el navegador sale igual que la app.
- **Aviso de versión nueva**: en la app no funciona (compara con el `index.html` del propio paquete). Sustituirlo por un aviso de «hay una actualización en Google Play», por ejemplo leyendo la última versión desde Supabase.
- **Versión mínima en el servidor**: las actualizaciones por la tienda tardan días o semanas, así que cada cambio de reglas de puntos o tiempos debe ir acompañado de subir la versión mínima que aceptan `submit_score` y `submit_daily` (`version_at_least`, hoy 0.9.14).
- **Prueba cerrada de 14 días**: no hace falta otra base de datos; basta con filtrar por plataforma (y por versión) las partidas de los probadores.

## Juego (aplazado de la beta web)

- **Reloj con coste, pasos 2 y 3** (decidido el 24-12-2026): recolocar los relojes del nivel 1 y aplicar `tools/patch_clocks.py` a los niveles 2 a 16 al pasar a la app, para no cambiar los tiempos a los probadores de la beta. Detalle en `docs/PENDIENTE_JUEGO.md`. Al publicarlo, reiniciar o archivar los tiempos de los niveles afectados, como se hizo en la 0.9.14.

## Resto de pasos (resumen)

- Empaquetar con Capacitor (funciona sin conexión y permite Google Play Billing).
- Cuenta de desarrollador de Google Play (pago único) y prueba cerrada con al menos 12 testers durante 14 días seguidos.
- Botón «atrás» de Android, pantalla en horizontal e inmersiva, pantalla siempre encendida.
- Quitar el aviso de girar el móvil y el botón de pantalla completa en la app.
- Ficha de la tienda: icono 512 px, imagen destacada 1024×500, capturas, descripción, clasificación por edades.
