# Seguridad

## Informar de una vulnerabilidad

Si encuentras un fallo de seguridad, no abras un issue público. Usa **Security > Report a vulnerability** en este repositorio para enviar un informe privado.

Incluye:

- Qué parte del plugin afecta: una skill, un script o un instalador.
- Cómo reproducirlo, sin datos reales de ninguna empresa.
- Qué impacto tiene.

## Alcance

Entran en el alcance:

- Instrucciones de una skill que lleven a Claude a escribir en Odoo sin aprobación, a confirmar facturas o a usar ids de otra empresa.
- Scripts de instalación que toquen algo fuera de Claude Code y de `~/.config/fiscal-odoo/`.
- Datos privados en el repositorio.

Los fallos de un servidor MCP o de Odoo se comunican a su proyecto.
