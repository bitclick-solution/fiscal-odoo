---
name: fiscal-cierre
description: "Recorre la lista de comprobación del cierre de un trimestre en Odoo para una empresa española: facturas del periodo registradas y sin borradores, banco conciliado, retenciones, saldos de IVA, modelos 303, 111 y 349 preparados y documentos guardados. Úsala cuando el usuario pida cerrar el trimestre, revisar si está todo antes de presentar o preparar la documentación para el gestor."
argument-hint: "[AAAA-NT]"
user-invocable: true
license: MIT
metadata:
  version: "1.0.2"
  category: contabilidad
---

# Cierre del trimestre

Recorre la lista en orden. Cada punto se comprueba en Odoo si hay MCP, o con los datos que aporte el usuario si no lo hay. Al final, presenta una tabla con el estado de cada punto: correcto, pendiente o problema.

## Requisitos previos

- Perfil de la empresa.
- El periodo, como `AAAA-NT` (por ejemplo, `2026-3T`).

## Lista de comprobación

1. **Borradores.** No quedan facturas ni asientos en borrador con fecha del periodo. Lee `account.move` con `state = draft` y fecha en el periodo.
2. **Facturas recibidas.** Todas las del periodo están registradas. Pide al usuario la carpeta o el listado del gestor y compara por proveedor, número e importe.
3. **Facturas emitidas.** La numeración es correlativa y no hay huecos.
4. **Retenciones.** Cada factura de profesional lleva su retención y está en las casillas 08 y 09 del 111.
5. **Banco.** Conciliado hasta el último día del periodo, con las verificaciones de `fiscal-conciliacion`.
6. **Partidas pendientes.** El saldo de 555 está explicado línea a línea.
7. **Saldos de IVA.** Los saldos de 472 y 477 del periodo coinciden con las casillas que calcula `fiscal-modelos`.
8. **Modelos.** 303, 111 y, si aplica, 349 preparados con `fiscal-modelos`.
9. **Fechas límite.** Indica el plazo de cada modelo según `../../data/normativa.json` y el calendario del contribuyente.
10. **Documentos.** Facturas en PDF adjuntas o guardadas en la carpeta del periodo. Los plazos de conservación los fija la normativa mercantil y tributaria: confírmalos con el gestor.
11. **Dudas para el gestor.** Lista de los casos escalados del periodo y de los criterios pendientes.

## Al cerrar el último trimestre del año

Recuerda al usuario los modelos anuales que tenga en `fiscal.modelos` (347, 390, 190 u otros) y que esta versión del plugin no los prepara: los revisa con su gestor.

## Al terminar

Si el trabajo cumple las condiciones de *Pie para la comunidad* de `fiscal-odoo`, añade el pie.
