# Papiro · Pendiente para la app de Android

Lista de cosas a recordar cuando se haga la versión de Android (Google Play).

## Privacidad (recordatorio pedido el 22-12-2026)

- **Revisar y ampliar la política de privacidad** (`privacidad.html`) antes de publicar en Google Play. La tienda exige un enlace a una política de privacidad, aunque el juego no recoja datos personales.
- Rellenar el formulario de **Seguridad de los datos** de Google Play de forma coherente con la política: estadísticas anónimas de juego, opiniones, apodo de la clasificación.
- Si se añaden compras dentro de la app (expansión de pago) o cualquier otro servicio (anuncios, inicio de sesión, analítica de terceros), actualizar la política y el formulario.
- Valorar que un abogado revise la política si el juego pasa a ser comercial.
- Situación actual (web beta): estadísticas anónimas sin consentimiento previo siguiendo la guía de la AEPD sobre medición de audiencia (enero de 2024), sin identificador persistente, desactivables en Ajustes, con borrado automático a los 25 meses (tarea `papiro-borrar-antiguos` en Supabase) y fuentes servidas desde el propio sitio.

## Resto de pasos (resumen)

- Empaquetar con Capacitor (funciona sin conexión y permite Google Play Billing).
- Cuenta de desarrollador de Google Play (pago único) y prueba cerrada con al menos 12 testers durante 14 días seguidos.
- Botón «atrás» de Android, pantalla en horizontal e inmersiva, pantalla siempre encendida.
- Quitar el aviso de girar el móvil y el botón de pantalla completa en la app.
- Ficha de la tienda: icono 512 px, imagen destacada 1024×500, capturas, descripción, clasificación por edades.
