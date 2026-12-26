# Usar Swiss Knife con Claude

[English](MCP.md) | **Español**

| Cliente | Usa | Por qué |
|---|---|---|
| Claude Code | [Skill](skills/swiss-knife/SKILL.md) + CLI | Ya puede ejecutar `knife`, y el skill se carga solo cuando hace falta |
| Chat de Claude Desktop | Servidor MCP local (`knife-mcp`) | El chat no puede ejecutar comandos locales desde un skill |

## Skill de Claude Code

Copia la carpeta a tus skills personales:

```powershell
Copy-Item -Recurse skills\swiss-knife "$HOME\.claude\skills\swiss-knife"
```

```bash
mkdir -p ~/.claude/skills && cp -r skills/swiss-knife ~/.claude/skills/
```

`knife` debe estar disponible en la terminal donde se ejecuta Claude Code.

## Claude Desktop

1. Busca la ruta completa del servidor. El instalador de Windows lo deja en `%LOCALAPPDATA%\Programs\Swiss Knife\knife-mcp.exe`. En un entorno de Python, ejecuta `where.exe knife-mcp` (Windows) o `which knife-mcp`.
2. En Claude Desktop, abre **Settings → Developer → Edit Config**.
3. Agrega la entrada `swiss-knife` de [`mcp-config.json`](mcp-config.json) con tus propias rutas. Conserva los servidores que ya tengas.
4. Cierra Claude Desktop por completo y vuelve a abrirlo.

`KNIFE_ALLOWED_DIRS` indica las carpetas que el servidor puede leer y escribir, separadas por `;` en Windows y por `:` en Linux y macOS. Es mejor una carpeta de trabajo que toda tu carpeta de usuario. **Sin esta variable, las herramientas de archivos no funcionan**; las de texto y los códigos QR sí.

Después pide, por ejemplo: *Comprime `C:\Users\YOUR_USER\Pictures\photo.jpg`*.

## Herramientas

| Herramienta | Qué hace | Devuelve |
|---|---|---|
| `knife_qr` | Genera un código QR | Texto e imagen |
| `knife_texts` | Cuenta, analiza, edita o revisa la ortografía de un texto | Texto |
| `knife_crypto` | Base64, URL, HTML, JWT y cifrados clásicos | Texto |
| `knife_compress` | Comprime una imagen o un video | Ruta y tamaños |
| `knife_transform` | Convierte un archivo | Ruta y tamaño |
| `knife_pdf_merge`, `knife_pdf_split`, `knife_pdf_extract` | Editan páginas de PDF | Rutas y número de páginas |
| `knife_clip_trim` | Recorta audio o video | Ruta y tamaño |
| `knife_clip_frame` | Extrae un fotograma de un video | Texto e imagen |
| `knife_img_info` | Lee los metadatos de una imagen | Tabla |
| `knife_rembg` | Quita el fondo de una imagen | Texto e imagen |
| `knife_transcribe` | Transcribe con Whisper | Texto con marcas de tiempo |
| `knife_hash` | Calcula el hash de un texto o archivo | Texto |
| `knife_password` | Genera contraseñas, frases o UUID | Texto |

`fetch` y `find-dup` solo están disponibles en el CLI.

`knife_rembg` y `knife_transcribe` necesitan los extras `rembg` y `transcribe` en una instalación de Python; el instalador de Windows no los incluye. La primera vez descargan un modelo.

## Seguridad y privacidad

- **Los archivos se procesan en tu computador, pero lo que devuelve una herramienta se envía a Claude** como parte de la conversación: textos, transcripciones, metadatos, contraseñas, códigos QR y fotogramas extraídos.
- Las rutas deben ser absolutas y quedar dentro de `KNIFE_ALLOWED_DIRS` después de resolver `..` y los enlaces simbólicos.
- Los archivos existentes se conservan salvo que `overwrite` sea verdadero. La entrada nunca puede ser la salida.
- El servidor se comunica por stdin/stdout, no abre puertos de red y no ofrece una terminal.
- Un documento puede contener texto pensado para manipular al modelo. Revisa cada acción antes de permitirla, sobre todo si sobrescribe archivos.
