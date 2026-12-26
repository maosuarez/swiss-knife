# Hoja de ruta

[English](ROADMAP.md) | **Español**

Swiss Knife crece cuando aparece una necesidad real. Esta lista reúne ideas, no promesas ni fechas.

## Disponible

- 14 herramientas de terminal
- Aplicación de escritorio con cinco tarjetas principales
- Skill de Claude Code y servidor MCP local

## Lo siguiente

- Comprobar el instalador de Windows en un computador limpio
- Probar la integración con Claude Desktop
- Corregir la conversión de video a webm, ogg y flac, y agregar CSV a YAML
- Corregir `clip` con segundos sueltos desde 60, como `--end 90`
- Mostrar los datos GPS en `img-info` y conservar la paleta de los PNG al borrar metadatos
- Avisar con claridad de los rangos de páginas inválidos en `merge-pdf`
- Agregar pantallas a la aplicación para `transform`, `merge-pdf`, `password` y `clip`

## Ideas para las herramientas actuales

| Herramienta | Ideas |
|---|---|
| `transcribe` | Exportar a SRT y JSON, barra de progreso |
| `rembg` | Cambiar el fondo por un color, un desenfoque u otra imagen |
| `crypto` | Análisis de frecuencia, ataque con texto conocido y entropía |
| `transform` | Más formatos, elección del conversor e informe de tamaño y tiempo |
| `clip` | Unir videos, transiciones, agregar audio y extraer un fotograma |
| `compress` | Carpetas completas, WEBP y un tamaño objetivo |
| `merge-pdf` | Rotar páginas |
| `fetch` | Markdown y JSON, opciones de enlaces y páginas que necesitan JavaScript |
| `find-dup` | Borrar copias con confirmación |
| `img-info` | Escribir metadatos, carpetas completas y soporte para video, PDF y DOCX |
| `qr` | SVG, un logo en el centro, otros estilos y creación desde un CSV |

## Posibles herramientas nuevas

| Herramienta | Qué haría |
|---|---|
| `rename` | Renombrar muchos archivos con vista previa |
| `ocr` | Extraer texto de imágenes y PDF escaneados |
| `diff` | Comparar dos archivos |
| `csv` | Filtrar, ordenar y unir tablas |
| `sort-files` | Organizar archivos por fecha o tipo |
| `watch` | Ejecutar un comando cuando cambia un archivo |
| `http` | Hacer peticiones a una API |
| `fake` | Generar datos de prueba |
| `strip-meta` | Quitar los metadatos de cualquier archivo |
| `summarize` | Resumir documentos |
| `translate` | Traducir textos |

## Más adelante

- Aplicación y comandos en inglés además de español
- Soporte completo para Linux y macOS
- Distribución en PyPI
- Herramientas y preferencias definidas por el usuario

¿Tienes otra idea? Abre un [issue](https://github.com/maosuarez/swiss-knife/issues).
