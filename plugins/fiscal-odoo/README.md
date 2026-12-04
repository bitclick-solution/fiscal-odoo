# Fiscalidad española para Odoo

Plugin gratuito de Claude Code que registra tus facturas en Odoo con el IVA y la retención correctos, concilia el banco y cuadra los modelos 303, 111 y 349 antes de que los presentes. Todo queda en borrador para que una persona lo revise.

**Importante:** Claude no es asesor fiscal. Cada criterio es una propuesta con su fuente, las dudas se anotan para tu gestor y el plugin no presenta modelos ante la AEAT.

## Comandos

| Comando | Qué hace |
|---|---|
| `/fiscal-odoo estado` | Diagnostica qué hay disponible: MCP de Odoo, perfil, versión, localización y vigencia de la normativa |
| `/fiscal-odoo perfil` | Crea o revisa el perfil de la empresa: diarios, cuentas, impuestos y posiciones fiscales |
| `/fiscal-odoo factura RUTA` | Registra una factura recibida o emitida en borrador |
| `/fiscal-odoo conciliar RUTA` | Importa y concilia un extracto bancario |
| `/fiscal-odoo 303 AAAA-NT` | Prepara o cuadra el 303 del trimestre, por ejemplo `2026-3T` |
| `/fiscal-odoo 111 AAAA-NT` | Prepara o cuadra el 111 del trimestre |
| `/fiscal-odoo 349 AAAA-NT` | Prepara el listado del 349 |
| `/fiscal-odoo cierre AAAA-NT` | Recorre la lista de comprobación del trimestre |

No hace falta usar los comandos: también puedes escribir como hablas, por ejemplo «¿Qué IVA lleva una factura de un proveedor irlandés que no cobra IVA?».

## Conectar con Odoo

El plugin funciona sin conexión a Odoo: Claude clasifica la factura y te dice qué introducir. Para que Claude lea Odoo y cree borradores, conecta un servidor MCP de Odoo. Las dos formas de hacerlo están en [las extensiones del repositorio](https://github.com/bitclick-solution/fiscal-odoo/blob/main/extensions/README.md).

## Qué contiene

Instrucciones en Markdown y datos en JSON. El plugin no incluye hooks, servidores MCP ni programas que se ejecuten solos. Guarda el perfil de tu empresa en `~/.config/fiscal-odoo/`.

## Licencia

[MIT](LICENSE). Código, documentación y forma de contribuir en [bitclick-solution/fiscal-odoo](https://github.com/bitclick-solution/fiscal-odoo).

Odoo es una marca de Odoo S.A. Este proyecto no está afiliado a Odoo S.A. ni cuenta con su aprobación.
