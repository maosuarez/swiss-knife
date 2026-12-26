"""Temas y hoja de estilos de la interfaz."""

from pathlib import Path

FLECHA = (Path(__file__).parent / "recursos" / "flecha.svg").as_posix()
MARCA = (Path(__file__).parent / "recursos" / "marca.svg").as_posix()

CLARO = {
    "fondo": "#F3F5F8", "lateral": "#FAFBFC", "papel": "#FFFFFF", "borde": "#E1E6EB",
    "campo": "#FFFFFF", "borde_campo": "#CBD3DA", "tinta": "#17212B", "suave": "#5A6875",
    "sutil": "#EAEEF2", "acento": "#CC2F3A", "acento_hover": "#B32530", "foco": "#CC2F3A",
    "alerta": "#9A4B00", "bien": "#1C7048", "sombra": "#26384A",
}
OSCURO = {
    "fondo": "#12171D", "lateral": "#161C23", "papel": "#1C232B", "borde": "#2B343E",
    "campo": "#151B21", "borde_campo": "#3B4753", "tinta": "#E9EEF2", "suave": "#9DABB8",
    "sutil": "#252E37", "acento": "#D13A45", "acento_hover": "#DD4A54", "foco": "#F0717A",
    "alerta": "#F0A75B", "bien": "#5CC492", "sombra": "#000000",
}


def hoja(t: dict[str, str]) -> str:
    """Genera la hoja QSS completa para un tema."""
    return f"""
* {{ color: {t['tinta']}; font-size: 14px; outline: none; }}
QMainWindow, QDialog, QWidget#pagina, QWidget#lienzo, QScrollArea {{ background: {t['fondo']}; border: none; }}
QLabel {{ background: transparent; }}
QToolTip {{ background: {t['papel']}; border: 1px solid {t['borde_campo']}; padding: 6px; }}

QFrame#lateral {{ background: {t['lateral']}; border: none; border-right: 1px solid {t['borde']}; }}
QLabel#marca {{ font-size: 17px; font-weight: 700; }}
QPushButton#nav {{ background: transparent; border: 2px solid transparent; border-radius: 9px; padding: 9px 10px; text-align: left; color: {t['suave']}; }}
QPushButton#nav:hover {{ background: {t['sutil']}; color: {t['tinta']}; }}
QPushButton#nav:checked {{ background: {t['sutil']}; color: {t['tinta']}; font-weight: 600; }}
QPushButton#nav:focus {{ border-color: {t['foco']}; }}

QLabel#titulo {{ font-size: 26px; font-weight: 700; }}
QLabel#seccion {{ font-size: 15px; font-weight: 600; }}
QLabel#suave {{ color: {t['suave']}; }}
QLabel#alerta {{ color: {t['alerta']}; font-weight: 600; }}
QLabel#cifra {{ font-size: 76px; font-weight: 700; }}
QLabel#dato {{ font-size: 18px; font-weight: 600; }}

QPushButton#tarjeta, QPushButton#principal {{ background: {t['papel']}; border: 1px solid {t['borde']}; border-radius: 14px; text-align: left; }}
QPushButton#tarjeta:hover, QPushButton#principal:hover {{ border-color: {t['borde_campo']}; }}
QPushButton#tarjeta:focus, QPushButton#principal:focus {{ border: 2px solid {t['foco']}; }}
QPushButton#tarjeta:pressed, QPushButton#principal:pressed {{ background: {t['sutil']}; }}
QLabel#nombre {{ font-size: 15px; font-weight: 600; }}
QPushButton#principal QLabel#nombre {{ font-size: 22px; font-weight: 700; }}

QPushButton#accion {{ background: {t['acento']}; color: white; border: 2px solid {t['acento']}; border-radius: 9px; padding: 10px 18px; font-weight: 600; }}
QPushButton#accion:hover {{ background: {t['acento_hover']}; border-color: {t['acento_hover']}; }}
QPushButton#accion:focus {{ border-color: {t['tinta']}; }}
QPushButton#accion:disabled {{ background: {t['sutil']}; border-color: {t['sutil']}; color: {t['suave']}; }}
QPushButton#normal {{ background: {t['papel']}; border: 1px solid {t['borde_campo']}; border-radius: 9px; padding: 11px 17px; }}
QPushButton#normal:hover {{ background: {t['sutil']}; }}
QPushButton#normal:focus {{ border: 2px solid {t['foco']}; padding: 10px 16px; }}
QPushButton#normal:disabled {{ color: {t['suave']}; border-color: {t['borde']}; }}
QPushButton#mini {{ background: {t['sutil']}; border: 2px solid transparent; border-radius: 7px; padding: 4px 8px; margin: 5px; }}
QPushButton#mini:hover, QPushButton#mini:focus {{ border-color: {t['foco']}; }}

QLineEdit, QPlainTextEdit, QComboBox {{ background: {t['campo']}; border: 1px solid {t['borde_campo']}; border-radius: 9px; padding: 10px; selection-background-color: {t['acento']}; selection-color: white; }}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{ border: 2px solid {t['foco']}; padding: 9px; }}
QPlainTextEdit#lectura {{ font-size: 15px; }}
QComboBox::drop-down {{ border: none; width: 34px; }}
QComboBox::down-arrow {{ image: url("{FLECHA}"); width: 16px; height: 16px; }}
QComboBox QAbstractItemView {{ background: {t['papel']}; border: 1px solid {t['borde_campo']}; padding: 4px; selection-background-color: {t['sutil']}; selection-color: {t['tinta']}; }}

QPushButton#zona {{ background: {t['papel']}; border: 2px dashed {t['borde_campo']}; border-radius: 14px; font-size: 16px; }}
QPushButton#zona:hover {{ background: {t['sutil']}; }}
QPushButton#zona:focus {{ border-color: {t['foco']}; }}
QCheckBox {{ spacing: 9px; padding: 4px 2px; }}
QCheckBox::indicator {{ width: 18px; height: 18px; border: 1px solid {t['borde_campo']}; border-radius: 5px; background: {t['campo']}; }}
QCheckBox::indicator:checked {{ background: {t['acento']}; border-color: {t['acento']}; image: url("{MARCA}"); }}
QCheckBox::indicator:focus {{ border: 2px solid {t['foco']}; }}
QSlider {{ min-height: 26px; }}
QSlider::groove:horizontal {{ height: 6px; border-radius: 3px; background: {t['borde_campo']}; }}
QSlider::sub-page:horizontal {{ border-radius: 3px; background: {t['acento']}; }}
QSlider::sub-page:horizontal:disabled {{ background: {t['borde_campo']}; }}
QSlider::handle:horizontal {{ width: 18px; height: 18px; margin: -7px 0; border-radius: 10px; background: {t['papel']}; border: 2px solid {t['acento']}; }}
QSlider::handle:horizontal:focus {{ background: {t['acento']}; }}
QSlider::handle:horizontal:disabled {{ border-color: {t['borde_campo']}; }}
QProgressBar {{ background: {t['sutil']}; border: none; border-radius: 4px; max-height: 8px; }}
QProgressBar::chunk {{ background: {t['acento']}; border-radius: 4px; }}

QFrame#panel {{ background: {t['papel']}; border: 1px solid {t['borde']}; border-radius: 14px; }}
QTableWidget {{ background: {t['papel']}; border: 1px solid {t['borde']}; border-radius: 14px; }}
QTableWidget::item {{ padding: 0 10px; border-bottom: 1px solid {t['borde']}; }}
QHeaderView {{ background: transparent; border: none; }}
QHeaderView::section {{ background: transparent; border: none; border-bottom: 1px solid {t['borde']}; color: {t['suave']}; padding: 9px 10px; font-weight: 600; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {t['borde_campo']}; border-radius: 3px; min-height: 44px; }}
QScrollBar::handle:vertical:hover {{ background: {t['suave']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
"""
