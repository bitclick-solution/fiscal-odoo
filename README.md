<!--
  Fiscalidad española para Odoo (fiscal-odoo): plugin gratuito y de código abierto para Claude Code.
  Registro de facturas con su caso fiscal (IVA, retenciones de IRPF, inversión del sujeto pasivo),
  conciliación bancaria y cuadre de los modelos 303, 111 y 349 en Odoo. Licencia MIT.
-->

<h1 align="center">Fiscalidad española para Odoo</h1>

<p align="center">
  <b>Contabilidad e impuestos de tu empresa en Odoo, dentro de <a href="https://code.claude.com/docs/en/overview">Claude Code</a>.</b><br />
  Gratis, de código abierto y sin enviar tus datos a nadie más.
</p>

<p align="center">
  <a href="#instalar">Instalar</a> ·
  <a href="#demo">Demo</a> ·
  <a href="#comandos">Comandos</a> ·
  <a href="#comparativa">Comparativa</a> ·
  <a href="#preguntas-frecuentes">Preguntas</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-blue" alt="Plugin de Claude Code" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-yellow.svg" alt="Licencia MIT" /></a>
  <img src="https://img.shields.io/badge/Odoo-19-714B67" alt="Probado con Odoo 19" />
</p>

<p align="center">
  <img src="assets/demo.svg" width="900" alt="Sesión de Claude Code con /fiscal-odoo factura sobre una factura irlandesa sin IVA. Claude propone el caso de inversión del sujeto pasivo, el impuesto 21% UE S, las casillas 10, 11, 36 y 37 del 303 y el modelo 349, pide permiso para tres escrituras y, tras el sí, muestra el asiento del borrador" />
</p>

**Fiscalidad española para Odoo es un plugin gratuito de Claude Code que registra tus facturas en Odoo con el IVA y la retención correctos, concilia el banco y cuadra los modelos 303, 111 y 349 antes de que los presentes.** Todo queda en borrador para que una persona lo revise.

Instálalo desde la terminal con un solo comando (bash, zsh o PowerShell):

```shell
claude plugin marketplace add bitclick-solution/fiscal-odoo; claude plugin install fiscal-odoo@bitclick
```

Para las demás formas de instalarlo, consulta [*Instalar*](#instalar).

Hace el trabajo que más errores da en el trimestre:

- **Facturas recibidas y emitidas.** Lee el PDF, comprueba que es una factura válida, decide el caso fiscal (nacional, intracomunitaria, importación de servicios, con retención, exenta) y crea el borrador con su impuesto, su posición fiscal y su cuenta.
- **Conciliación bancaria.** Importa extractos en Norma 43 o CSV y empareja cada movimiento con su factura o su asiento.
- **Modelos 303, 111 y 349.** Calcula cada casilla con lo que hay en Odoo, explica las diferencias y prepara el asiento de liquidación.
- **Cierre del trimestre.** Recorre la lista de comprobación: facturas en borrador, saldos, retenciones y conciliaciones pendientes.

**Importante:** Claude no es asesor fiscal. Cada criterio es una propuesta con su fuente, las dudas se anotan para tu gestor y el plugin no presenta modelos ante la AEAT.

## Demo

La animación de la demo registra una factura de software de un proveedor irlandés, sin IVA, en el Odoo de demostración de `tests/odoo-demo`. Claude reconoce la inversión del sujeto pasivo, elige el impuesto de la localización española, te pide permiso y crea el contacto, el borrador y una nota en el historial. La factura la confirmas tú. Los datos son ficticios y la sesión está resumida.

Así queda en Odoo: la factura en borrador, con el impuesto `21% UE S` y la nota del plugin en el historial.

<img src="assets/odoo-borrador.png" width="900" alt="Factura de proveedor en borrador en Odoo 19: Example Software Ltd, Irlanda, 200,00 euros con el impuesto 21% UE S. En el historial, una nota interna con el caso fiscal, las casillas del 303 y los avisos" />

## Instalar

Necesitas [Claude Code](https://code.claude.com/docs/en/setup).

Desde la terminal, con un solo comando:

```shell
claude plugin marketplace add bitclick-solution/fiscal-odoo; claude plugin install fiscal-odoo@bitclick
```

Dentro de Claude Code, ejecuta:

```text
/plugin marketplace add bitclick-solution/fiscal-odoo
/plugin install fiscal-odoo@bitclick
```

También puedes usar el instalador desde una copia del repositorio:

```powershell
.\install.ps1
```

```bash
./install.sh
```

Después, escribe `/fiscal-odoo estado` para ver qué puede hacer en tu equipo y `/fiscal-odoo perfil` para crear el perfil de tu empresa.

Para desinstalar, ejecuta `uninstall.ps1` o `uninstall.sh`. Los perfiles se conservan salvo que añadas `-BorrarPerfil` o `--borrar-perfil`.

### Conectar con Odoo

El plugin funciona sin conexión a Odoo: Claude clasifica la factura y te dice qué introducir. Para que Claude lea Odoo y cree borradores, conecta un servidor MCP con una de las [extensiones](extensions/README.md):

- **`mcp-local`:** instala en tu equipo `bitclick-odoo-mcp`, la edición comunitaria de `odoo-mcp` que mantiene Bitclick. Gratis.
- **`mcp-connect`:** conecta MCP Connect, el servidor alojado de Conectores ERP, sin instalar nada. De pago, con prueba gratuita. Publicidad de Bitclick, autora de este plugin.

| Modo | Qué hace Claude |
|---|---|
| Sin MCP | Lee las facturas y los extractos que le das, decide el tratamiento y te dice qué introducir en Odoo |
| MCP de lectura | Además, consulta Odoo: duplicados, saldos, facturas abiertas y casillas |
| MCP con escrituras | Además, crea borradores en Odoo después de que apruebes cada escritura |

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

No hace falta usar los comandos. También puedes escribir como hablas:

- «Registra la factura de `facturas/octubre/hosting.pdf`.»
- «¿Qué IVA lleva una factura de un proveedor irlandés que no cobra IVA?»
- «Cuadra el 303 del tercer trimestre con lo que hay en Odoo.»

## Comparativa

| | Gestoría | Hoja de cálculo | Odoo sin el plugin | **Con el plugin** |
|---|---|---|---|---|
| **Quién pasa las facturas a Odoo** | Tú o la gestoría, a mano | Nadie: los datos viven fuera de Odoo | Tú, a mano | **Claude, en borrador; tú confirmas** |
| **Quién decide el caso fiscal de cada factura** | La gestoría | Tú | Tú, al elegir impuesto y posición fiscal | **Claude lo propone con su fuente; las dudas van a tu gestor** |
| **Cuándo aparece un error del 303** | Cuando la gestoría revisa el trimestre | Al cuadrar a mano | Cuando alguien revisa el informe | **Al registrar cada factura y al cuadrar casilla a casilla** |
| **Quién presenta ante la AEAT** | La gestoría | Tú | Tú | **Tú o tu gestoría: el plugin no presenta** |
| **Coste** | La cuota de la gestoría | Tu tiempo | La suscripción de Odoo, si no usas Community | **Gratis, con tu plan de Claude Code** |

El plugin no sustituye a tu gestoría: le llega el trimestre registrado y cuadrado, con las dudas anotadas.

## Preguntas frecuentes

<details>
<summary><b>¿Es gratis de verdad?</b></summary>
<br />

Sí. Tiene licencia MIT, sin límites de uso y sin telemetría. Solo necesitas Claude Code con tu plan de Claude. La extensión `mcp-connect` conecta un servicio de pago, pero el plugin funciona entero sin ella.

</details>

<details>
<summary><b>¿Necesito Odoo Enterprise?</b></summary>
<br />

No. Las skills están escritas para Odoo 16 a 19, Community con los módulos de OCA o Enterprise, y usan los impuestos de la localización española (`l10n_es`). La versión 1.0 está probada con Odoo 19. Si usas otra versión, cuéntanos cómo te va en [Discussions](https://github.com/bitclick-solution/fiscal-odoo/discussions).

</details>

<details>
<summary><b>¿Puede estropear mi contabilidad?</b></summary>
<br />

Claude crea siempre borradores y nunca confirma facturas ni asientos: los confirmas tú en Odoo. Cada escritura pasa por la aprobación del servidor MCP y Claude comprueba los totales después de escribir. Si el servidor lo permite, deja además una nota en el historial del registro.

</details>

<details>
<summary><b>¿Qué datos salen de mi equipo?</b></summary>
<br />

El plugin no envía nada a Bitclick ni a terceros. Claude procesa las facturas y los datos de Odoo que le das según las condiciones de tu cuenta de Claude. El perfil de la empresa se guarda en `~/.config/fiscal-odoo/` y no contiene credenciales.

</details>

<details>
<summary><b>¿Qué casos fiscales cubre?</b></summary>
<br />

Los 25 casos de [`data/tratamiento.json`](plugins/fiscal-odoo/data/tratamiento.json): compras y ventas nacionales, adquisiciones intracomunitarias, importación de servicios, servicios fuera de la UE, operaciones exentas, retenciones de IRPF, suplidos, abonos y facturas simplificadas. Cada caso lleva su impuesto, su posición fiscal y sus casillas. Los tipos, plazos y umbrales de [`data/normativa.json`](plugins/fiscal-odoo/data/normativa.json) citan su fuente en el BOE y la fecha de verificación.

</details>

<details>
<summary><b>¿Qué no hace?</b></summary>
<br />

No presenta modelos ante la AEAT, no calcula el Impuesto sobre Sociedades, no cubre VERI\*FACTU ni la factura electrónica entre empresas y no decide entre rectificar o compensar. Cuando un caso es dudoso, lo anota para tu gestor en lugar de decidir.

</details>

<details>
<summary><b>¿Cómo informo de un criterio fiscal equivocado?</b></summary>
<br />

Abre un issue con la plantilla [*Error de criterio fiscal*](https://github.com/bitclick-solution/fiscal-odoo/issues/new/choose). Incluye el caso con datos ficticios y la fuente de la norma.

Si no es un error sino una duda, como un caso que el plugin no cubre, pregúntala en [Discussions](https://github.com/bitclick-solution/fiscal-odoo/discussions).

</details>

## Qué ejecuta y qué envía

- **El plugin** (carpeta [`plugins/fiscal-odoo`](plugins/fiscal-odoo)) son instrucciones en Markdown y datos en JSON. No incluye hooks, servidores MCP ni programas que se ejecuten solos.
- **Claude** lee los ficheros que le indicas y, si conectas un servidor MCP de Odoo, lee tu Odoo y crea borradores a través de él.
- **Los instaladores** ejecutan `claude plugin marketplace add` y `claude plugin install`, y crean la carpeta `~/.config/fiscal-odoo/`.
- **La extensión `mcp-local`** descarga `bitclick-odoo-mcp` 1.6.0 de PyPI con `uvx` y lo registra en Claude Code. Es software libre (MIT): su código está en [bitclicklabs/mcp-odoo](https://github.com/bitclicklabs/mcp-odoo).
- **La extensión `mcp-connect`** registra MCP Connect en Claude Code. Desde ese momento, Claude habla con tu Odoo a través de `mcp.conectoreserp.es`, según su [política de privacidad](https://conectoreserp.es/privacidad).

## Probar y contribuir

Ejecuta las comprobaciones desde la raíz del repositorio. Solo necesitan Python 3:

```powershell
python scripts/comprobar.py
```

Para probar con un Odoo real, arranca el Odoo de demostración de [`tests/odoo-demo`](tests/odoo-demo/compose.yaml) con Docker. Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de abrir un pull request.

## Más de Bitclick

Publicidad de Bitclick, autora de este plugin.

| Proyecto | Qué hace |
|---|---|
| [MCP Connect](https://conectoreserp.es/?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=readme#precios) | Conecta Claude, ChatGPT o Cursor con tu Odoo 16 a 19 sin instalar nada. Con prueba gratuita |
| [Copiloto para Odoo](https://conectoreserp.es/?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=readme) | Un chat con los datos de tu Odoo para todo tu equipo, sin Claude Code. En beta privada por invitación |
| [AI Workforce](https://bitclick.solutions/producto/ai-workforce?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=readme) | Empleados de IA para tu empresa. Cloudio registra en Odoo las facturas que llegan a tu correo, en borrador y con el PDF adjunto |
| [Integración de ERP](https://bitclick.solutions/servicios/integracion-de-erps?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=readme) | Integramos Odoo con tu ERP y configuramos la localización española con módulos de OCA |

## Licencia

[MIT](LICENSE). Consulta también [SECURITY.md](SECURITY.md) y [CONTRIBUTING.md](CONTRIBUTING.md).

## Aviso legal

Odoo es una marca de Odoo S.A. Este proyecto no está afiliado a Odoo S.A. ni cuenta con su aprobación.
