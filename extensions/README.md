# Conectar Claude Code con Odoo

El plugin funciona sin conexión a Odoo. Para que Claude lea Odoo y cree borradores, conecta un servidor MCP con una de estas dos extensiones. Las dos registran el servidor en Claude Code con el nombre `odoo`.

| Extensión | Qué instala | Necesitas |
|---|---|---|
| `mcp-local` | `bitclick-odoo-mcp`, la edición comunitaria de `odoo-mcp`, en tu equipo. Gratis | [uv](https://docs.astral.sh/uv/getting-started/installation/) y un usuario de Odoo con clave de API |
| `mcp-connect` | Nada: conecta MCP Connect, el servidor alojado de Conectores ERP. De pago, con prueba gratuita. Publicidad de Bitclick, autora de este plugin. | Una cuenta de [MCP Connect](https://conectoreserp.es/?utm_source=github&utm_medium=plugin&utm_campaign=fiscal-odoo&utm_content=extensiones#precios), con la URL de tu organización y su clave |

## Descargar los instaladores

Los instaladores están en el repositorio del plugin, no en el plugin instalado. Clona el repositorio y entra en la carpeta de la extensión que elijas:

```bash
git clone https://github.com/bitclick-solution/fiscal-odoo.git
cd fiscal-odoo/extensions/mcp-local
```

Si no usas Git, descarga el ZIP desde **Code > Download ZIP** en [la página del repositorio](https://github.com/bitclick-solution/fiscal-odoo) y descomprímelo.

## Instalar

Ejecuta el instalador en tu terminal, desde la carpeta de la extensión. Los dos piden credenciales: no se los pases a Claude.

En Windows:

```powershell
.\install.ps1
```

En Linux o macOS:

```bash
./install.sh
```

Si tu Odoo está en español, define antes la variable `ODOO_LOCALE` con `mcp-local`. Así Claude ve los impuestos, las cuentas y las posiciones fiscales con los nombres que ves tú, por ejemplo `21% UE S` en lugar de `21% EU S`. Sin ella, el plugin funciona igual, porque reconoce los dos nombres. El instalador comprueba la conexión con ese idioma, y falla si no está instalado en Odoo.

```powershell
$env:ODOO_LOCALE = "es_ES"
.\install.ps1 -Escrituras
```

```bash
ODOO_LOCALE=es_ES ./install.sh --escrituras
```

`mcp-local` deja el servidor en solo lectura. Para que Claude cree borradores, añade `-Escrituras` en Windows o `--escrituras` en Linux y macOS. Claude siempre crea borradores: las facturas y los asientos los confirmas tú en Odoo.

Después, abre una sesión nueva de Claude Code y escribe `/fiscal-odoo estado`.

## Dónde quedan las credenciales

Las dos extensiones guardan las credenciales en texto plano en tu equipo. El plugin no las pide ni las lee.

- `mcp-local`: en `~/.config/odoo/config.json`, que crea el asistente de `bitclick-odoo-mcp`. En Linux y macOS, el asistente le da permisos solo para tu usuario.
- `mcp-connect`: en `~/.claude.json`, la configuración de usuario de Claude Code, como cabecera `Authorization` del servidor `odoo`.

## Desinstalar

Ejecuta `uninstall.ps1` o `uninstall.sh` en la carpeta de la extensión. `mcp-local` no borra `~/.config/odoo/config.json`: bórralo tú si ya no lo necesitas.
