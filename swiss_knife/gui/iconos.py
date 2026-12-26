"""Iconos de línea (24×24) dibujados en SVG, sin archivos ni fuentes externas."""

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

TRAZOS = {
    "inicio": "M4 11l8-7 8 7M6 9.5V20h12V9.5M10 20v-6h4v6",
    "qr": "M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2v2h-2zM18 14h2M14 20h2M20 17v3h-1",
    "conteo": "M4 6h16M4 11h16M4 16h7M15 18l2 2 4-5",
    "editar": "M4 20l1-4L16 5l3 3L8 19zM13.5 7.5l3 3",
    "codigo": "M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14",
    "comprimir": "M12 3v6M9 6.5L12 9.500l3-3M12 21v-6M9 17.500l3-3 3 3M4 12h16",
    "convertir": "M4 8h14M15 5l3 3-3 3M20 16H6M9 13l-3 3 3 3",
    "pdf": "M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6",
    "clave": "M12 15a4 4 0 1 1-1.500-4.800L20 4M17 6.500l2 2M14.500 8.500l1.500 1.500",
    "recortar": "M6 9a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5zM6 20a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5zM8 8l12 10M8 16L20 6",
    "foto": "M4 5h16v14H4zM4 16l5-5 4 4 2-2 5 5M15.500 9.500h.01",
    "verificar": "M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6zM8.500 12l2.500 2.500 4.500-5",
    "web": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3 12h18M12 3c5 5 5 13 0 18M12 3c-5 5-5 13 0 18",
    "duplicados": "M8 8h12v12H8zM16 8V4H4v12h4",
    "fondo": "M12 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM5 20c0-4 3-6 7-6s7 2 7 6",
    "voz": "M12 14a3 3 0 0 0 3-3V6a3 3 0 0 0-6 0v5a3 3 0 0 0 3 3zM6 11a6 6 0 0 0 12 0M12 17v4",
    "componentes": "M12 3l8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9",
    "tema": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 3v18M12 8l6-1M12 13h8M12 18l5-1",
    "buscar": "M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13zM15.500 15.500L20 20",
}


def pintar_icono(nombre: str, color: str, lado: int = 20, chip: int = 0) -> QPixmap:
    """Dibuja el icono; con `chip` lo centra sobre un cuadro redondeado del mismo tono."""
    escala = 2  # nitidez en pantallas de alta densidad
    total = chip or lado
    pixmap = QPixmap(total * escala, total * escala)
    pixmap.setDevicePixelRatio(escala)
    pixmap.fill(Qt.GlobalColor.transparent)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{TRAZOS[nombre]}" '
        f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
        'stroke-linejoin="round"/></svg>'
    )
    pintor = QPainter(pixmap)
    pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
    if chip:
        tono = QColor(color)
        tono.setAlpha(34)
        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(tono)
        pintor.drawRoundedRect(QRectF(0, 0, chip, chip), chip * 0.28, chip * 0.28)
    margen = (total - lado) / 2
    QSvgRenderer(QByteArray(svg.encode())).render(pintor, QRectF(margen, margen, lado, lado))
    pintor.end()
    return pixmap


def icono(nombre: str, color: str) -> QIcon:
    return QIcon(pintar_icono(nombre, color))
