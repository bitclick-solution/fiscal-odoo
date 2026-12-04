---
name: fiscal-conciliacion
description: "Importa extractos bancarios en Odoo (Norma 43, CSV o Excel) y concilia cada movimiento con pagos, facturas o cuentas del PGC; resuelve gastos sin factura, pagos de socios, comisiones, devoluciones y diferencias de cambio, y verifica saldos al terminar. Úsala cuando el usuario pida conciliar el banco, importar un extracto, cuadrar el saldo o resolver errores de conciliación en Odoo."
argument-hint: "[ruta_extracto]"
user-invocable: true
license: MIT
metadata:
  version: "1.0.0"
  category: contabilidad
---

# Conciliación bancaria

El flujo es: extracto → importación → emparejado → cuentas → verificación.

## Requisitos previos

- Perfil de la empresa con `diarios.bancos`, `cuentas.pagos_pendientes` y `cuentas.partidas_pendientes`. Si falta, ejecuta `fiscal-perfil`.
- El extracto del banco del periodo, con el saldo inicial y el final.

## Importar el extracto

1. **Elige el formato** según `odoo.importacion_extractos` del perfil:
   - **Norma 43** (módulo `l10n_es_account_statement_import_n43`): el formato que dan casi todos los bancos españoles. Es la opción preferida: trae el saldo inicial y el final.
   - **CSV** (módulo `account_statement_import_sheet_file`): usa la plantilla `../../templates/extracto.csv`. Cabeceras sin tildes y delimitador coma: `Fecha,Descripcion,Contraparte,Importe,Saldo`. Una cabecera con tilde hace fallar la importación.
   - **Excel**: solo si está instalado el módulo de hojas de cálculo para XLSX.
2. **Comprueba el saldo inicial:** debe ser el saldo real del extracto antes de la primera línea.
3. **El usuario importa el fichero** en **Contabilidad > Banco > Importar extracto**, salvo que el servidor MCP permita adjuntar e importar.

## Emparejar cada línea

Para cada línea del extracto, busca su contrapartida en este orden:

1. **Pago registrado** en una factura (mismo importe y fecha cercana): empareja con el pago.
2. **Factura abierta del mismo importe:** empareja con la factura.
3. **Cargo y devolución del mismo importe:** se anulan por pares. Usa la cuenta de partidas pendientes (555) si no se sabe el motivo, o la de servicios bancarios (626) si son comisiones.
4. **Comisiones y cuotas bancarias:** 626.
5. **Diferencias de cambio** en pagos en otra moneda: 668 si es gasto, 768 si es ingreso.
6. **Aportación de un socio al capital:** 100. Confirma con el asesor si hay desembolso pendiente.

Reglas:

- **Un cargo, una factura.** Si hay dos cargos del mismo importe y una sola factura, compara fechas: uno puede ser de otro documento.
- **Pagos registrados sin línea de banco:** o los pagó un socio (consulta *Pagos de socios*) o hay cargos pendientes. No los dejes sin resolver.
- **Pagos duplicados:** cancela el pago sobrante. Si el importe de la factura cambió, corrige el pago con la fecha del cargo del banco.

## Gastos sin factura y cargos ajenos

- **Gasto sin factura todavía:** asiéntalo a partidas pendientes (555) y deja una nota. Cuando llegue la factura, regístrala y concilia contra ella.
- **Cargo ajeno a la empresa** (por ejemplo, un servicio contratado a nombre de otro negocio): 555 hasta que el gestor lo regularice. No lo imputes como gasto.

## Pagos de socios

Si un socio o administrador pagó una factura de la empresa de su bolsillo:

1. Crea un asiento en el diario de operaciones varias del perfil, con fecha del pago.
2. Debe: la cuenta de pagos pendientes del banco. Haber: 551, con el socio como contacto.
3. Concilia ese asiento con el pago registrado en la factura.

Resultado: la deuda con el socio queda en 551.

## Errores de conciliación

| Error | Causa | Solución |
|---|---|---|
| «Registro faltante» al conciliar | La pantalla guarda una propuesta antigua en la línea del extracto | Usa el botón de restablecer de la línea. Si no aparece, limpia la propuesta guardada en la línea, solo con permiso expreso del usuario |
| «Sólo se pueden conciliar asientos de la misma cuenta» | Se mezclan apuntes de cuentas distintas | Concilia solo apuntes de la misma cuenta: **Contabilidad > Apuntes contables**, filtra la cuenta, selecciona los apuntes y usa **Acción > Conciliar** |
| Una cuenta no admite conciliación (por ejemplo, 4751) | La cuenta no tiene activada la conciliación | Compruébala por saldo, no por conciliación |

## Verificar al terminar

| Comprobación | Esperado |
|---|---|
| Cuenta del banco | Igual al saldo final del extracto |
| Pagos pendientes | 0, salvo pagos aún no cargados en el banco |
| Cuenta transitoria del banco | Suma de las líneas sin conciliar |
| Líneas de extracto sin conciliar | Solo las pendientes de una decisión |
| Facturas abiertas | Solo las realmente impagadas |

Lee los saldos con `aggregate_records` sobre `account.move.line` (`parent_state = posted`, cuenta del perfil, hasta la fecha final). Presenta la tabla con el valor esperado, el de Odoo y la diferencia.

## Al terminar

Si el trabajo cumple las condiciones de *Pie para la comunidad* de `fiscal-odoo`, añade el pie.
