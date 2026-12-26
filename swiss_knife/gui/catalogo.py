"""
Catálogo de tarjetas y estado de dependencias. No depende de Qt.
"""

import importlib
import importlib.util
import shutil
import sys
from dataclasses import dataclass

from swiss_knife.cli import TOOLS


@dataclass(frozen=True)
class Tarjeta:
    clave: str        # nombre en `knife <clave>`
    titulo: str
    descripcion: str
    ejemplo: str
    icono: str
    color: str = "#7888A0"
    principal: bool = False


PRINCIPALES = [
    Tarjeta("qr", "Código QR", "Escribe un enlace o texto y guarda la imagen",
            'knife qr "https://ejemplo.com" -o qr.png', "qr", "#DB4550", True),
    Tarjeta("texts", "Contar palabras", "Palabras, caracteres y tiempo de lectura",
            "knife texts ensayo.txt --count", "conteo", "#2F86C9", True),
    Tarjeta("texts", "Editar texto", "Mayúsculas, limpieza, reemplazos y duplicados",
            'knife texts "Mi Título" --slug', "editar", "#8562C9", True),
    Tarjeta("crypto", "Base64", "Codifica y decodifica; también URL, HTML y JWT",
            'knife crypto "hola" --option base64:enc', "codigo", "#1F937F", True),
    Tarjeta("compress", "Comprimir", "Reduce el peso de imágenes y videos",
            "knife compress foto.jpg --quality 70", "comprimir", "#C77A1C", True),
]

SECUNDARIAS = [
    Tarjeta("transform", "Convertir archivos", "Audio, video, documentos y datos",
            "knife transform documento.pdf --to docx", "convertir"),
    Tarjeta("merge-pdf", "Páginas de PDF", "Unir, dividir, extraer y eliminar",
            "knife merge-pdf a.pdf b.pdf -o unido.pdf", "pdf"),
    Tarjeta("password", "Contraseñas", "Contraseñas, frases y UUID",
            "knife password --length 24", "clave"),
    Tarjeta("clip", "Recortar", "Un tramo de audio o video",
            "knife clip video.mp4 --start 0:10 --end 0:20", "recortar"),
    Tarjeta("img-info", "Datos de una foto", "Ver o borrar los metadatos",
            "knife img-info foto.jpg --strip", "foto"),
    Tarjeta("hash", "Verificar archivos", "MD5, SHA y BLAKE2",
            "knife hash archivo.iso --all", "verificar"),
    Tarjeta("fetch", "Texto de una web", "Necesita conexión a internet",
            "knife fetch https://ejemplo.com", "web"),
    Tarjeta("find-dup", "Buscar duplicados", "Archivos repetidos en una carpeta",
            "knife find-dup ./carpeta", "duplicados"),
    Tarjeta("rembg", "Quitar fondo", "Recorta el sujeto de una imagen",
            "knife rembg foto.jpg", "fondo"),
    Tarjeta("transcribe", "Transcribir", "Audio o video a texto",
            "knife transcribe audio.mp3 -o acta.md", "voz"),
]

# Para qué sirve cada componente, en palabras del usuario
PROPOSITOS = {
    "PIL": "Abrir y guardar imágenes",
    "bs4": "Extraer el texto de una web",
    "ffmpeg": "Convertir, recortar y comprimir audio y video",
    "jwt": "Leer tokens JWT",
    "libreoffice": "Convertir documentos de Office",
    "oxipng": "Comprimir mejor los PNG",
    "pandoc": "Convertir entre Markdown y HTML",
    "pdf2docx": "Convertir PDF a Word",
    "pdfminer.high_level": "Extraer texto de un PDF",
    "pyannote.audio": "Distinguir quién habla en una transcripción",
    "pydub": "Transcribir con el motor de Google",
    "pypdf": "Editar páginas de PDF",
    "qrcode": "Generar códigos QR",
    "rembg": "Quitar el fondo de imágenes",
    "requests": "Descargar páginas web",
    "speech_recognition": "Transcribir con el motor de Google",
    "spellchecker": "Revisar ortografía",
    "tomli_w": "Escribir archivos TOML",
    "torch": "Avisar si falta GPU al transcribir",
    "trafilatura": "Extraer solo el artículo de una web",
    "whisper": "Transcribir audio y video",
    "yaml": "Leer y escribir YAML",
}

# La versión empaquetada no puede instalar paquetes de Python ni asume conda
COMANDOS_EMPAQUETADA = {
    "ffmpeg": "winget install Gyan.FFmpeg",
    "pandoc": "winget install JohnMacFarlane.Pandoc",
    "libreoffice": "winget install TheDocumentFoundation.LibreOffice",
}

INTERNAS = {"rich"}  # solo dan formato a la terminal


@dataclass(frozen=True)
class Componente:
    nombre: str
    proposito: str
    instalado: bool
    comando: str


def _paquete_instalado(modulo: str) -> bool:
    """Comprueba si un paquete existe sin cargarlo por completo."""
    try:
        return importlib.util.find_spec(modulo) is not None
    except (ImportError, ValueError):
        return False


def listar_componentes() -> list[Componente]:
    """Reúne DEPENDENCIAS y BINARIOS de todas las herramientas; primero lo que falta."""
    empaquetada = getattr(sys, "frozen", False)
    encontrados: dict[str, Componente] = {}
    for ruta_modulo, _ in TOOLS.values():
        modulo = importlib.import_module(ruta_modulo)
        for paquete, pip in getattr(modulo, "DEPENDENCIAS", {}).items():
            if paquete not in INTERNAS:
                encontrados[paquete] = Componente(
                    pip, PROPOSITOS.get(paquete, ""), _paquete_instalado(paquete),
                    "" if empaquetada else f'pip install "{pip}"',
                )
        for binario, comando in getattr(modulo, "BINARIOS", {}).items():
            encontrados[binario] = Componente(
                binario, PROPOSITOS.get(binario, ""), shutil.which(binario) is not None,
                COMANDOS_EMPAQUETADA.get(binario, "") if empaquetada else comando,
            )
    return sorted(encontrados.values(), key=lambda c: (c.instalado, c.nombre.lower()))
