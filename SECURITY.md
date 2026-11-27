# Seguridad y privacidad

## Reportar un problema

Si encuentras una credencial, un dato personal o información de un cliente en el repositorio o en su historial, **no abras un issue público**. Usa el aviso privado de GitHub (*Security → Report a vulnerability*) para que se pueda retirar sin difundirlo más.

## Qué hace la skill con los datos

- No usa credenciales ni llama a servicios externos. Lee archivos locales (exportes, CSV) y escribe archivos locales (PPTX, PNG, JSON).
- La cosecha de recursos de una web (`marca/scripts/cosechar_web.py`) descarga páginas públicas que el usuario indique.
- Los datasets normalizados no admiten datos personales; el validador rechaza correos y teléfonos.
- Los perfiles de marca y los datos de clientes reales se guardan fuera del repositorio (`<proyecto>/marcas/`, carpetas de clientes) y el `.gitignore` los excluye.

## Si aparece un secreto

1. Revócalo de inmediato en el servicio que lo emitió.
2. Avisa al autor.
3. Reescribir el historial de git es una acción destructiva: solo con autorización del autor.

`scripts/escanear_privacidad.py --historial` revisa el árbol y el historial; corre en cada CI.
