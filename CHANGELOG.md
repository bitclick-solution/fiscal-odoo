# Cambios

## 1.0.7 (2026-12-21)

- Las skills solo leen ficheros sin pedir permiso (`Read` y `Glob`). `fiscal-facturas` deja de permitir `Bash(pdftotext:*)`, así que Claude Code te pide permiso antes de ejecutar `pdftotext`. El directorio de plugins de Claude solo acepta permisos más amplios de organizaciones verificadas.
- Si no das permiso para `pdftotext` o no está instalado, Claude lee el PDF directamente y no lo vuelve a intentar, también cuando registras la factura con `/fiscal-odoo factura`.
- El README del plugin remite a *Conectar con Odoo*, en el README del repositorio, para los servidores MCP de Bitclick, en vez de enlazarlos.

## 1.0.6 (2026-12-10)

- El plugin ya no muestra anuncios ni pide estrellas mientras trabaja. Salen de `fiscal-odoo` los avisos de MCP Connect y del Copiloto para Odoo y la línea que invitaba a dejar una estrella en GitHub; las demás skills dejan de citarla. Es la condición del marketplace Tons of Skills para listar el plugin.
- Si no hay servidor MCP de Odoo, Claude dice qué ganarías con uno y remite al README del plugin.
- La sección *Publicidad* del README del plugin describe MCP Connect y el Copiloto para Odoo. Es el único sitio donde aparecen.
- *Conectar con Odoo*, en el README del plugin, cita dos servidores con las herramientas que usa: `bitclick-odoo-mcp` (PyPI, gratuito y MIT) y MCP Connect.
- `fiscal-facturas` puede ejecutar `pdftotext` sin pedir permiso cada vez. Cualquier otro comando y cada escritura en Odoo siguen necesitando tu permiso.

## 1.0.5 (2026-12-04)

- Las seis skills siguen el estándar del marketplace Tons of Skills. La cabecera añade `allowed-tools`, `version`, `author`, `compatibility` y `tags`, y el cuerpo se ordena en siete secciones: Overview, Prerequisites, Instructions, Output, Error Handling, Examples y Resources. Las instrucciones no cambian; cada skill gana un ejemplo y una sección de errores.
- `allowed-tools` solo concede lectura de ficheros: `Read` en todas las skills y `Glob` en `fiscal-odoo`, `fiscal-perfil` y `fiscal-cierre`. Cada escritura en Odoo sigue necesitando tu permiso.
- La versión de cada skill pasa de `metadata.version` a `version`. `scripts/validar_skills.py` comprueba los ocho campos, las siete secciones y que la versión coincide con la del plugin.

## 1.0.4 (2026-12-04)

- Vuelven los avisos de MCP Connect y del Copiloto para Odoo, como anuncios con su enlace y sin pasos de instalación. Siguen identificados como publicidad, como máximo uno por sesión.
- Sección *Publicidad* en el README del plugin: qué anuncia, cuándo, dónde y con qué alternativa gratuita.
- El plugin sigue sin explicar cómo instalar un servidor MCP local.

## 1.0.3 (2026-12-04)

- El plugin ya no explica cómo instalar un servidor MCP ni muestra avisos de productos de pago. Si no hay MCP de Odoo, Claude trabaja sin él y dice qué ganaría con uno. Las extensiones y los productos de Bitclick siguen en el README del repositorio.
- El README del plugin lista las herramientas MCP que usa y dice qué añade a las respuestas: solo una línea que invita a dejar una estrella en GitHub.

## 1.0.2 (2026-12-04)

- Sección *Privacidad* en el README del plugin: qué datos lee y guarda, y adónde van. `plugin.json` la enlaza con `privacyPolicyUrl`.

## 1.0.1 (2026-12-04)

- El plugin está en `plugins/fiscal-odoo`, para el directorio de plugins de Claude: esa carpeta solo tiene Markdown, JSON y el icono. El marketplace `bitclick` sigue en la raíz, así que la instalación no cambia.
- Icono del plugin en `.claude-plugin/icon.png`.
- Los instaladores de `extensions/` se descargan del repositorio: la skill `fiscal-odoo` da su enlace en lugar de una ruta local.
- La plantilla CSV de extracto bancario pasa a `fiscal-conciliacion/references/extracto-csv.md`.

## 1.0.0 (2026-12-04)

- README completo: demo, comparativa, preguntas frecuentes y qué ejecuta y qué envía cada pieza.
- Odoo 19 de demostración en Docker (`tests/odoo-demo`), con una empresa de prueba y un usuario que trabaja en español.
- `mcp-local` instala `bitclick-odoo-mcp` 1.6.0, la edición comunitaria de `odoo-mcp` que mantiene Bitclick, en lugar de `odoo-mcp` 1.3.0. Las notas del chatter conservan los saltos de línea.
- `mcp-local` comprueba la conexión leyendo Odoo, porque `--health` no conecta con Odoo, y respeta `ODOO_LOCALE` si lo defines.
- `data/tratamiento.json` guarda el nombre de cada impuesto en inglés y en español. El perfil acepta cualquiera de los dos, porque un Odoo con el usuario en español puede mostrar los nombres en inglés.
- Las dudas van a Discussions y los errores, a issues con su plantilla.
- Reglas comunes nuevas: los ids de Odoo no son códigos de cuenta, el permiso se pide para todas las escrituras (también la nota del chatter) y la nota va en texto plano.
- Cuenta 410 (acreedores por prestaciones de servicios) en la guía de cuentas del PGC.

## 0.9.0 (sin publicar)

- Extensiones `mcp-local` (instala `odoo-mcp` con su asistente) y `mcp-connect` (conecta MCP Connect), con instaladores para Windows, Linux y macOS.
- Avisos de productos de pago solo en momentos de fricción, como máximo uno por sesión y siempre con la alternativa gratuita. Cada aviso se identifica como publicidad de Bitclick.
- Pie para la comunidad tras los entregables grandes.
- Repositorio en `bitclick-solution/fiscal-odoo`.

## 0.5.0 (sin publicar)

- Plugin empaquetado como `fiscal-odoo` en el marketplace `bitclick`: `.claude-plugin/plugin.json` y `marketplace.json`. Los perfiles se guardan en `~/.config/fiscal-odoo/`.
- Instaladores y desinstaladores para Windows (`install.ps1`) y Linux o macOS (`install.sh`).
- Regla común: nota en el chatter de cada registro que Claude crea o corrige, si el servidor MCP lo permite.
- Documentos del repositorio: licencia MIT, seguridad y guía para contribuir.
- Comprobaciones locales con `scripts/comprobar.py`.
- Servidor MCP simulado (`tests/modos/`) para probar la detección de los modos sin MCP, de lectura y con escrituras.

## 0.1.0 (sin publicar)

- Skills `fiscal-odoo`, `fiscal-perfil`, `fiscal-facturas`, `fiscal-conciliacion`, `fiscal-modelos` y `fiscal-cierre`.
- `data/tratamiento.json` con 25 casos fiscales de la localización española de Odoo.
- `data/normativa.json` verificado en el BOE el 2026-12-04.
- Conjunto de 12 facturas sintéticas con su resultado esperado.
