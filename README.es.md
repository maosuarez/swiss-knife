# Swiss Knife

[English](README.md) | **Español**

**No quiero depender de la nube para tareas sencillas que mi propio computador puede hacer.**

Generar un QR, contar las palabras de un texto o comprimir una foto no debería exigir una página con publicidad, tiempos de carga y archivos subidos a un servidor ajeno.

Sé que cada una de estas cosas se puede resolver con código o en la terminal. Pero escribir ese código o recordar esos comandos cada vez es más trabajo del que estoy dispuesto a pagar.

Por eso existe esta mini aplicación: me hace la vida más fácil en lo que yo necesito, y crece cuando necesito algo más.

![Pantalla de inicio de Swiss Knife](docs/inicio.png)

## Qué hace

**Con ventanas y sin internet:**

- Crear códigos QR
- Contar palabras y revisar la ortografía en inglés y español
- Editar y limpiar textos
- Codificar y decodificar Base64, URL y HTML, y leer JWT
- Comprimir imágenes y videos

**Desde la terminal, además:** convertir archivos, editar páginas de PDF, recortar audio y video, generar contraseñas, ver o borrar los datos de una foto, verificar archivos, buscar duplicados, quitar fondos, transcribir audio y extraer el texto de una web.

## Instalación

Necesitas Python 3.11 o superior.

```bash
git clone https://github.com/maosuarez/swiss-knife.git
cd swiss-knife
pip install -e ".[gui,crypto]"
```

Para abrir la aplicación:

```bash
knife gui
```

### En WSL

Si la instalaste dentro de WSL 2, la ventana se abre en tu escritorio de Windows. Para agregarla también al menú Inicio de Windows:

```bash
knife gui --install
```

Pide tu contraseña de `sudo` porque Windows solo ve los accesos guardados en carpetas del sistema. La aplicación sigue ejecutándose en WSL, con las herramientas que tengas ahí. Repite el comando si mueves o vuelves a crear tu entorno de Python.

Algunas funciones usan programas aparte, como ffmpeg para los videos. La sección **Componentes** de la aplicación muestra qué falta y cómo instalarlo.

## En la terminal

```bash
knife qr "https://ejemplo.com" -o qr.png
knife texts ensayo.txt --count
knife compress foto.jpg --quality 70
```

`knife --list` muestra todas las herramientas y `knife <herramienta> --help` explica cada una. Ningún comando sobrescribe un archivo existente si no añades `--force`.

## Con Claude

También puedes pedirle a Claude que use estas herramientas con tus archivos, desde Claude Code o Claude Desktop. [Cómo configurarlo](MCP.es.md).

## Qué usa internet

Casi todo funciona sin conexión. Las excepciones son:

- `fetch`, porque descarga páginas web.
- `rembg` y `transcribe`, que descargan su modelo la primera vez.
- `transcribe --engine google`, que es opcional y envía el audio a Google.
- Claude, que recibe el texto o las imágenes que le devuelva cada herramienta.

## Agregar una herramienta

Cada herramienta es un archivo independiente, así que sumar otra no afecta a las demás. La [guía para contribuir](CONTRIBUTING.es.md) explica cómo hacerlo.

## Licencia

[MIT](LICENSE). Creado por [Mao Suárez](https://github.com/maosuarez).
