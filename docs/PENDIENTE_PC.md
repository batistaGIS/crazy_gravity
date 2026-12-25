# Papiro · Pendiente para la versión de PC (Steam)

Lista de cosas a recordar cuando se haga la versión de escritorio para Steam (anotado el 25-12-2026, a petición de jugadores de la beta).

## Orden acordado

Primero se termina la expansión «La tormenta» y la app de Android; Steam va después. El mando y el guardado en archivo sirven también para Android, así que no se trabaja dos veces.

## Técnico

- **Empaquetar** el juego web tal cual con Electron o Tauri: ventana propia sin navegador e instaladores para Windows, Mac y Linux. El código del juego no cambia (mismo enfoque que Capacitor en Android).
- **Mando** (casi imprescindible por la Steam Deck): con la Gamepad API del navegador. Joystick para apuntar, gatillo para propulsar, botón para el impulso; menús navegables con el mando. Es la parte más grande del trabajo.
- **Pantalla:** pantalla completa, varias resoluciones y la de la Steam Deck (1280×800). El juego ya se adapta a la ventana; sobre todo hay que comprobarlo.
- **Partidas guardadas** en un archivo en vez de en el almacenamiento del navegador, para que Steam Cloud las sincronice entre ordenadores.
- **Logros y clasificaciones:** decidir entre seguir con Supabase (necesita conexión) o pasar a los de Steamworks. Los 8 logros del taller encajan directamente como logros de Steam.
- **Base de datos:** si se sigue usando Supabase, añadir la plataforma `pc` (ver `PENDIENTE_ANDROID.md`) y subir la versión mínima del servidor con cada cambio de reglas, como en la app.

## Tienda y trámites

- Cuenta de Steamworks, tasa por juego (unos 100 dólares, recuperables con las primeras ventas; confirmar la cifra al darse de alta) y datos fiscales.
- Ficha de la tienda: imágenes en los tamaños que pide Steam, capturas, tráiler, descripción, etiquetas y clasificación por edades.
- Revisión de Valve antes de publicar.
- **Abrir pronto la página en «Próximamente»** para acumular listas de deseos antes del lanzamiento; es lo que más ayuda a vender en Steam.
- La expansión «La tormenta» puede venderse como contenido descargable (DLC) de pago dentro de Steam.
- Revisar la política de privacidad para la versión de PC, igual que para Google Play.
