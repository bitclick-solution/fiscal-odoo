# Cómo contribuir

Las contribuciones son bienvenidas: errores de criterio fiscal, casos que faltan, mejoras de las skills y compatibilidad con más versiones de Odoo.

## Por dónde empezar

Los [issues con la etiqueta `good first issue`](https://github.com/bitclick-solution/fiscal-odoo/labels/good%20first%20issue) son un buen primer paso. Muchos piden un caso de prueba para un caso fiscal que aún no tiene ninguno: una factura ficticia en `tests/golden/docs/` y su resultado en `tests/golden/esperado.json`, como `G01`.

Para dudas de criterio, abre una [discusión](https://github.com/bitclick-solution/fiscal-odoo/discussions).

## Antes de empezar

- **Nunca uses datos reales.** Ni NIF, ni importes, ni nombres de clientes o proveedores en issues, pull requests o casos de prueba. Usa los NIF de `tests/golden/nif_ficticios.txt` o añade uno ficticio con el dígito de control correcto.
- **Un error de criterio fiscal** necesita una fuente: el artículo de la ley o el reglamento, una consulta vinculante de la DGT o las instrucciones del modelo de la AEAT.

## Cambiar una regla fiscal

1. Cambia la regla en la skill o en `data/tratamiento.json`. El plugin está en `plugins/fiscal-odoo`.
2. Si cambia un tipo, un plazo o un umbral, actualiza `data/normativa.json` con `fuente`, `url` y `verificado_el`.
3. Añade o ajusta un caso en `tests/golden/`: el documento en `docs/` y el resultado en `esperado.json`.
4. Ejecuta las comprobaciones.

## Comprobaciones

Desde la raíz del repositorio, con Python 3:

```bash
python scripts/comprobar.py
```

El script ejecuta `validar_skills.py`, `validar_golden.py`, `check_privado.py` y, si tienes Claude Code instalado, `claude plugin validate --strict`.

## Probar la detección de modos

`tests/modos/mcp_simulado.py` es un servidor MCP de Odoo simulado, sin dependencias, que nunca escribe. Úsalo para comprobar que `/fiscal-odoo estado` detecta cada modo:

```bash
claude -p "/fiscal-odoo estado" --plugin-dir . --strict-mcp-config --mcp-config tests/modos/mcp-lectura.json
```

Cambia `mcp-lectura.json` por `mcp-escritura.json`, o quita `--mcp-config`, para los otros dos modos. `--strict-mcp-config` evita que la prueba cargue tus servidores MCP reales.

## Estilo

- Español, en segunda persona y con voz activa.
- Pasos numerados que empiezan por un verbo.
- Nombres técnicos de Odoo (`account_tax_template_p_iva21_sc`), nunca ids de una base de datos.
