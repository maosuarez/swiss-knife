"""
knife-gui — Interfaz de escritorio de Swiss Knife
═══════════════════════════════════════════════════════════════
Pantallas propias: Código QR, Contar palabras, Editar texto, Base64,
Comprimir y Componentes. Las demás tarjetas muestran su comando.
═══════════════════════════════════════════════════════════════
"""

import io
import shutil
import sys
import threading
from argparse import Namespace
from pathlib import Path

from swiss_knife.core.deps import require

require("PySide6", "PySide6-Essentials", install_cmd='pip install -e ".[gui]"')

from PySide6.QtCore import QPropertyAnimation, QSize, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QKeySequence, QPainter, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QCheckBox, QColorDialog, QComboBox, QFileDialog, QFrame,
    QGraphicsDropShadowEffect, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPlainTextEdit, QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSlider, QStackedWidget,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from swiss_knife.core.respuesta import errores_como_excepcion
from swiss_knife.gui import estilo
from swiss_knife.gui.comando import ICONO
from swiss_knife.gui.iconos import icono, pintar_icono
from swiss_knife.gui.catalogo import PRINCIPALES, SECUNDARIAS, Tarjeta, listar_componentes
from swiss_knife.tools.compress import CompresionCancelada, comprimir_archivo
from swiss_knife.tools.encryption import do_something as cifrar
from swiss_knife.tools.qr import crear_qr
from swiss_knife.tools.texts import (
    _formatear_lectura, aplicar_transformaciones, calcular_metricas, quitar_acentos,
    revisar_ortografia,
)

QR_INICIO = "https://github.com/maosuarez/swiss-knife"


# ─── Piezas comunes ───────────────────────────────────────────────────────────

def etiqueta(texto: str, nombre: str = "", ajustar: bool = False) -> QLabel:
    """Crea un texto plano (nunca interpreta HTML) con el estilo indicado."""
    lbl = QLabel(texto)
    lbl.setTextFormat(Qt.TextFormat.PlainText)
    lbl.setObjectName(nombre)
    lbl.setWordWrap(ajustar)
    return lbl


def boton(texto: str, accion, nombre: str = "normal") -> QPushButton:
    btn = QPushButton(texto)
    btn.setObjectName(nombre)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.clicked.connect(lambda: accion())
    return btn


def imagen_qr(texto: str, frente: str = "black", fondo: str = "white",
              ecc: str = "M", modulo: int = 10) -> QPixmap:
    """Genera el QR en memoria con la misma función que usa el CLI."""
    buffer = io.BytesIO()
    crear_qr(texto, ecc, modulo).make_image(fill_color=frente, back_color=fondo).save(buffer, "PNG")
    pixmap = QPixmap()
    pixmap.loadFromData(buffer.getvalue(), "PNG")
    return pixmap


def luminancia(color: QColor) -> float:
    """Luminancia relativa WCAG, para avisar de colores que un lector no distinguirá."""
    canales = [
        c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        for c in (color.redF(), color.greenF(), color.blueF())
    ]
    return 0.2126 * canales[0] + 0.7152 * canales[1] + 0.0722 * canales[2]


def dar_sombra(widget: QWidget, desenfoque: int = 18) -> QGraphicsDropShadowEffect:
    """QSS no admite box-shadow: la elevación se dibuja con un efecto de Qt."""
    sombra = QGraphicsDropShadowEffect(widget)
    sombra.setBlurRadius(desenfoque)
    sombra.setOffset(0, 3)
    sombra.setColor(QColor(38, 56, 74, 26))
    widget.setGraphicsEffect(sombra)
    return sombra


def editor(nombre: str, pista: str = "", lectura: bool = False) -> QPlainTextEdit:
    """Área de texto con nombre accesible; Tab pasa al siguiente control."""
    area = QPlainTextEdit()
    area.setObjectName("lectura")
    area.setAccessibleName(nombre)
    area.setPlaceholderText(pista)
    area.setTabChangesFocus(True)
    area.setReadOnly(lectura)
    return area


def columna(titulo: str, contenido: QWidget) -> QVBoxLayout:
    caja = QVBoxLayout()
    caja.setSpacing(8)
    caja.addWidget(etiqueta(titulo, "seccion"))
    caja.addWidget(contenido, 1)
    return caja


class BotonCopiar(QPushButton):
    """Copia un texto y lo confirma un momento en el propio botón."""

    def __init__(self, texto: str, obtener, nombre: str = "accion"):
        super().__init__(texto)
        self.setObjectName(nombre)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.original = texto
        self.regreso = QTimer(self, singleShot=True, interval=1600)
        self.regreso.timeout.connect(lambda: self.setText(self.original))
        self.clicked.connect(lambda: self._copiar(obtener()))

    def _copiar(self, texto: str) -> None:
        QApplication.clipboard().setText(texto)
        self.setText("Copiado")
        self.regreso.start()


def guardar_texto(padre: QWidget, contenido: str, sugerido: str) -> None:
    """Pide destino (el sistema confirma si ya existe) y guarda en UTF-8."""
    ruta, _ = QFileDialog.getSaveFileName(padre, "Guardar texto", sugerido, "Texto (*.txt);;Todos (*)")
    if ruta:
        try:
            Path(ruta).write_text(contenido, encoding="utf-8")
        except OSError as e:
            QMessageBox.warning(padre, "No se guardó", f"No se pudo escribir en:\n{ruta}\n\n{e.strerror}")


class Tarea(QThread):
    """Ejecuta una función fuera del hilo de la interfaz."""

    lista = Signal(object)
    fallo = Signal(str)

    def __init__(self, funcion, padre: QWidget):
        super().__init__(padre)
        self.funcion = funcion

    def run(self) -> None:
        try:
            with errores_como_excepcion():
                resultado = self.funcion()
        except Exception as e:
            self.fallo.emit(str(e) or type(e).__name__)
        else:
            self.lista.emit(resultado)


class BotonTarjeta(QPushButton):
    """Tarjeta completa pulsable: funciona con ratón, tabulador y Enter."""

    def __init__(self, tarjeta: Tarjeta, abrir, principal: bool = False):
        super().__init__()
        self.tarjeta = tarjeta
        self.setObjectName("principal" if principal else "tarjeta")
        self.setAccessibleName(tarjeta.titulo)
        self.setAccessibleDescription(tarjeta.descripcion)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.clicked.connect(lambda: abrir(tarjeta))

        self.animacion = None
        if tarjeta.principal:
            self.animacion = QPropertyAnimation(dar_sombra(self), b"blurRadius", self)
            self.animacion.setDuration(140)

        textos = QVBoxLayout()
        textos.setSpacing(3)
        textos.addWidget(etiqueta(tarjeta.titulo, "nombre"))
        textos.addWidget(etiqueta(tarjeta.descripcion, "suave", ajustar=True))
        imagen = QLabel()
        if principal:
            caja = QVBoxLayout(self)
            caja.setContentsMargins(22, 22, 22, 20)
            # El QR conserva su fondo blanco en ambos temas para que siga siendo legible
            imagen.setPixmap(imagen_qr(QR_INICIO, modulo=5))
            caja.addWidget(imagen)
            caja.addStretch()
            caja.addLayout(textos)
            self.setMinimumSize(230, 322)
        elif tarjeta.principal:
            caja = QVBoxLayout(self)
            caja.setContentsMargins(18, 18, 18, 16)
            imagen.setPixmap(pintar_icono(tarjeta.icono, tarjeta.color, 22, chip=42))
            caja.addWidget(imagen)
            caja.addStretch()
            caja.addLayout(textos)
            self.setMinimumSize(190, 154)
        else:
            caja = QHBoxLayout(self)
            caja.setContentsMargins(14, 12, 12, 12)
            caja.setSpacing(12)
            imagen.setPixmap(pintar_icono(tarjeta.icono, tarjeta.color, 20, chip=38))
            caja.addWidget(imagen, 0, Qt.AlignmentFlag.AlignTop)
            textos.addStretch()
            caja.addLayout(textos, 1)
            self.setMinimumSize(190, 80)
        for hijo in self.findChildren(QLabel):
            hijo.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def _elevar(self, desenfoque: int) -> None:
        if self.animacion:
            self.animacion.stop()
            self.animacion.setEndValue(desenfoque)
            self.animacion.start()

    def enterEvent(self, evento) -> None:
        self._elevar(34)
        super().enterEvent(evento)

    def leaveEvent(self, evento) -> None:
        self._elevar(18)
        super().leaveEvent(evento)

    def coincide(self, busqueda: str) -> bool:
        contenido = f"{self.tarjeta.titulo} {self.tarjeta.descripcion} {self.tarjeta.clave}"
        return busqueda in quitar_acentos(contenido).lower()


class Pagina(QWidget):
    """Página interior con título y descripción."""

    def __init__(self, titulo: str, descripcion: str):
        super().__init__()
        self.setObjectName("pagina")
        self.caja = QVBoxLayout(self)
        self.caja.setContentsMargins(32, 28, 32, 28)
        self.caja.setSpacing(18)
        cabecera = QVBoxLayout()
        cabecera.setSpacing(2)
        cabecera.addWidget(etiqueta(titulo, "titulo"))
        cabecera.addWidget(etiqueta(descripcion, "suave"))
        self.caja.addLayout(cabecera)


# ─── Inicio ───────────────────────────────────────────────────────────────────

class Inicio(QWidget):
    def __init__(self, abrir):
        super().__init__()
        self.setObjectName("pagina")
        exterior = QVBoxLayout(self)
        exterior.setContentsMargins(32, 28, 20, 0)
        exterior.setSpacing(16)

        cabecera = QHBoxLayout()
        cabecera.setSpacing(12)
        self.buscador = QLineEdit()
        self.buscador.setPlaceholderText("Buscar una herramienta (Ctrl+F)")
        self.buscador.setClearButtonEnabled(True)
        self.buscador.addAction(icono("buscar", "#7F8E9B"), QLineEdit.ActionPosition.LeadingPosition)
        self.buscador.setMaximumWidth(340)
        self.buscador.textChanged.connect(self.filtrar)
        cabecera.addWidget(etiqueta("¿Qué necesitas hacer?", "titulo"))
        cabecera.addStretch()
        cabecera.addWidget(self.buscador, 1)
        cabecera.addSpacing(12)
        exterior.addLayout(cabecera)

        lienzo = QWidget()
        lienzo.setObjectName("lienzo")
        caja = QVBoxLayout(lienzo)
        caja.setContentsMargins(2, 6, 14, 28)
        caja.setSpacing(14)

        self.rejilla = QGridLayout()
        self.rejilla.setSpacing(16)
        self.destacadas = [BotonTarjeta(t, abrir, principal=i == 0) for i, t in enumerate(PRINCIPALES)]
        caja.addLayout(self.rejilla)

        self.titulo_mas = etiqueta("Más herramientas", "seccion")
        self.titulo_mas.setContentsMargins(0, 12, 0, 0)
        caja.addWidget(self.titulo_mas)
        self.rejilla_mas = QGridLayout()
        self.rejilla_mas.setSpacing(16)
        self.otras = [BotonTarjeta(t, abrir) for t in SECUNDARIAS]
        caja.addLayout(self.rejilla_mas)
        self.vacio = etiqueta("Ninguna herramienta coincide con la búsqueda.", "suave")
        caja.addWidget(self.vacio)
        caja.addStretch(1)

        zona = QScrollArea()
        zona.setWidgetResizable(True)
        zona.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        zona.setWidget(lienzo)
        exterior.addWidget(zona)
        self.filtrar("")

    def filtrar(self, texto: str) -> None:
        """Muestra las tarjetas que coinciden y recompone las rejillas."""
        busqueda = quitar_acentos(texto).lower().strip()
        for tarjeta in self.destacadas + self.otras:
            self.rejilla.removeWidget(tarjeta)
            self.rejilla_mas.removeWidget(tarjeta)
            tarjeta.setVisible(tarjeta.coincide(busqueda))

        if busqueda:
            visibles = [t for t in self.destacadas if t.coincide(busqueda)]
            for i, tarjeta in enumerate(visibles):
                self.rejilla.addWidget(tarjeta, i // 3, i % 3)
        else:
            self.rejilla.addWidget(self.destacadas[0], 0, 0, 2, 1)
            for i, tarjeta in enumerate(self.destacadas[1:]):
                self.rejilla.addWidget(tarjeta, i // 2, 1 + i % 2)
        for columna in range(3):
            self.rejilla.setColumnStretch(columna, 1)
            self.rejilla_mas.setColumnStretch(columna, 1)

        otras = [t for t in self.otras if t.coincide(busqueda)]
        for i, tarjeta in enumerate(otras):
            self.rejilla_mas.addWidget(tarjeta, i // 3, i % 3)
        self.titulo_mas.setVisible(bool(otras))
        self.vacio.setVisible(not otras and not any(t.coincide(busqueda) for t in self.destacadas))


# ─── Código QR ────────────────────────────────────────────────────────────────

class PaginaQR(Pagina):
    TAMANOS = {"Pequeño": 5, "Mediano": 10, "Grande": 20}
    RESISTENCIAS = {"Normal": "M", "Alta": "Q", "Máxima (para poner un logo)": "H"}

    def __init__(self):
        super().__init__("Código QR", "Se genera en tu equipo mientras escribes.")
        self.frente, self.fondo = QColor("#000000"), QColor("#FFFFFF")
        self.pixmap: QPixmap | None = None

        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(24)
        controles = QVBoxLayout()
        controles.setSpacing(8)

        self.texto = QPlainTextEdit()
        self.texto.setPlaceholderText("https://…")
        self.texto.setTabChangesFocus(True)
        rotulo = etiqueta("Enlace o texto", "seccion")
        rotulo.setBuddy(self.texto)
        controles.addWidget(rotulo)
        self.texto.setMaximumHeight(200)
        controles.addWidget(self.texto, 1)

        opciones = QGridLayout()
        opciones.setHorizontalSpacing(12)
        opciones.setVerticalSpacing(8)
        self.tamano = QComboBox()
        self.tamano.addItems(list(self.TAMANOS))
        self.tamano.setCurrentText("Mediano")
        self.resistencia = QComboBox()
        self.resistencia.addItems(list(self.RESISTENCIAS))
        self.btn_frente = boton("", lambda: self.elegir_color("frente"))
        self.btn_fondo = boton("", lambda: self.elegir_color("fondo"))
        for i, (nombre, control) in enumerate([
            ("Tamaño", self.tamano), ("Resistencia a daños", self.resistencia),
            ("Color del código", self.btn_frente), ("Color del fondo", self.btn_fondo),
        ]):
            lbl = etiqueta(nombre)
            lbl.setBuddy(control)
            control.setAccessibleName(nombre)
            opciones.addWidget(lbl, (i // 2) * 2, i % 2)
            opciones.addWidget(control, (i // 2) * 2 + 1, i % 2)
        controles.addSpacing(8)
        controles.addLayout(opciones)
        controles.addStretch()
        cuerpo.addLayout(controles, 1)

        panel = QFrame()
        panel.setObjectName("panel")
        dar_sombra(panel)
        vista = QVBoxLayout(panel)
        vista.setContentsMargins(20, 20, 20, 20)
        vista.setSpacing(12)
        self.muestra = etiqueta("", "suave", ajustar=True)
        self.muestra.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.muestra.setFixedSize(340, 340)
        self.aviso = etiqueta("", "alerta", ajustar=True)
        self.aviso.setFixedWidth(340)
        self.btn_guardar = boton("Guardar PNG", self.guardar, "accion")
        self.btn_copiar = boton("Copiar imagen", self.copiar)
        acciones = QHBoxLayout()
        acciones.addWidget(self.btn_guardar, 1)
        acciones.addWidget(self.btn_copiar, 1)
        vista.addWidget(self.muestra)
        vista.addWidget(self.aviso)
        vista.addLayout(acciones)
        cuerpo.addWidget(panel, 0, Qt.AlignmentFlag.AlignTop)
        self.caja.addLayout(cuerpo, 1)

        # Espera breve para no regenerar el QR en cada tecla
        self.espera = QTimer(self, singleShot=True, interval=120)
        self.espera.timeout.connect(self.actualizar)
        self.texto.textChanged.connect(self.espera.start)
        self.tamano.currentIndexChanged.connect(self.actualizar)
        self.resistencia.currentIndexChanged.connect(self.actualizar)
        self.actualizar()

    def elegir_color(self, cual: str) -> None:
        color = QColorDialog.getColor(getattr(self, cual), self, "Elegir color")
        if color.isValid():
            setattr(self, cual, color)
            self.actualizar()

    def actualizar(self) -> None:
        """Regenera la vista previa y habilita las acciones si hay un QR válido."""
        self.espera.stop()
        self.btn_copiar.setText("Copiar imagen")
        for btn, color in ((self.btn_frente, self.frente), (self.btn_fondo, self.fondo)):
            muestra = QPixmap(18, 18)
            muestra.fill(QColor("#7F8E9B"))
            pintor = QPainter(muestra)
            pintor.fillRect(1, 1, 16, 16, color)
            pintor.end()
            btn.setIcon(muestra)
            btn.setText(color.name().upper())

        contenido = self.texto.toPlainText().strip()
        self.pixmap, aviso = None, ""
        if contenido:
            try:
                self.pixmap = imagen_qr(
                    contenido, self.frente.name(), self.fondo.name(),
                    self.RESISTENCIAS[self.resistencia.currentText()],
                    self.TAMANOS[self.tamano.currentText()],
                )
            except Exception:  # qrcode lanza tipos distintos según la versión al exceder la capacidad
                aviso = "El texto no cabe en un código QR. Acórtalo o baja la resistencia a daños."
        if self.pixmap:
            self.muestra.setPixmap(self.pixmap.scaled(
                self.muestra.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
            claro, oscuro = luminancia(self.fondo), luminancia(self.frente)
            if oscuro >= claro:
                aviso = "El código debe ser más oscuro que el fondo. Muchos lectores no leerán este."
            elif (claro + 0.05) / (oscuro + 0.05) < 4:
                aviso = "Los colores se parecen demasiado. Algunos lectores pueden fallar."
        else:
            self.muestra.clear()
            self.muestra.setText("" if aviso else "Escribe algo y el código aparecerá aquí.")
        self.aviso.setText(aviso)
        self.btn_guardar.setEnabled(self.pixmap is not None)
        self.btn_copiar.setEnabled(self.pixmap is not None)

    def _vigente(self) -> QPixmap | None:
        """Aplica un cambio pendiente antes de copiar o guardar."""
        if self.espera.isActive():
            self.actualizar()
        return self.pixmap

    def copiar(self) -> None:
        if pixmap := self._vigente():
            QApplication.clipboard().setPixmap(pixmap)
            self.btn_copiar.setText("Imagen copiada")

    def guardar(self) -> None:
        pixmap = self._vigente()
        if not pixmap:
            return
        # El diálogo del sistema pide confirmación si el archivo ya existe
        dialogo = QFileDialog(self, "Guardar código QR", "qr.png", "Imagen PNG (*.png)")
        dialogo.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialogo.setDefaultSuffix("png")
        if dialogo.exec():
            ruta = dialogo.selectedFiles()[0]
            if not pixmap.save(ruta, "PNG"):
                QMessageBox.warning(self, "No se guardó",
                                    f"No se pudo escribir en:\n{ruta}\n\nElige otra carpeta.")


# ─── Contar palabras ──────────────────────────────────────────────────────────

class PaginaConteo(Pagina):
    DATOS = [
        ("Caracteres", "caracteres"), ("Sin espacios", "caracteres_sin_espacios"),
        ("Oraciones", "oraciones"), ("Párrafos", "parrafos"), ("Palabras únicas", "palabras_unicas"),
    ]

    def __init__(self):
        super().__init__("Contar palabras", "Cuenta como un procesador de texto: don’t y well-known son una palabra.")
        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(24)
        self.texto = editor("Texto para contar", "Pega o escribe tu texto aquí.")
        izquierda = QVBoxLayout()
        izquierda.setSpacing(12)
        izquierda.addWidget(self.texto, 3)

        self.idioma = QComboBox()
        self.idioma.addItem("Inglés", "en")
        self.idioma.addItem("Español", "es")
        self.idioma.setAccessibleName("Idioma de la revisión")
        self.btn_revisar = boton("Revisar ortografía", self.revisar)
        self.estado = etiqueta("", "suave", ajustar=True)
        fila = QHBoxLayout()
        fila.addWidget(self.idioma)
        fila.addWidget(self.btn_revisar)
        fila.addWidget(self.estado, 1)
        izquierda.addLayout(fila)
        self.hallazgos = editor("Posibles errores de ortografía", lectura=True)
        self.hallazgos.hide()
        izquierda.addWidget(self.hallazgos, 2)
        cuerpo.addLayout(izquierda, 1)
        self.tarea: Tarea | None = None

        panel = QFrame()
        panel.setObjectName("panel")
        dar_sombra(panel)
        panel.setFixedWidth(300)
        lado = QVBoxLayout(panel)
        lado.setContentsMargins(22, 14, 22, 20)
        lado.setSpacing(4)
        self.total = etiqueta("0", "cifra")
        self.unidad = etiqueta("palabras", "suave")
        lado.addWidget(self.total)
        lado.addWidget(self.unidad)
        lado.addSpacing(16)

        rejilla = QGridLayout()
        rejilla.setVerticalSpacing(8)
        self.valores: dict[str, QLabel] = {}
        for fila, (nombre, clave) in enumerate(self.DATOS + [("Lectura", "lectura")]):
            valor = etiqueta("0", "dato")
            valor.setAlignment(Qt.AlignmentFlag.AlignRight)
            self.valores[clave] = valor
            rejilla.addWidget(etiqueta(nombre), fila, 0)
            rejilla.addWidget(valor, fila, 1)
        lado.addLayout(rejilla)
        lado.addStretch()
        cuerpo.addWidget(panel)
        self.caja.addLayout(cuerpo, 1)

        self.espera = QTimer(self, singleShot=True, interval=120)
        self.espera.timeout.connect(self.actualizar)
        self.texto.textChanged.connect(self.espera.start)
        self.actualizar()

    def revisar(self) -> None:
        """Busca errores en segundo plano: las sugerencias pueden tardar unos segundos."""
        texto, idioma = self.texto.toPlainText(), self.idioma.currentData()
        self.hallazgos.hide()
        if not texto.strip():
            self.estado.setText("Escribe un texto para revisarlo.")
            return
        self.btn_revisar.setEnabled(False)
        self.estado.setText("Revisando…")
        self.tarea = Tarea(lambda: revisar_ortografia(texto, idioma), self)
        self.tarea.lista.connect(self._mostrar_hallazgos)
        self.tarea.fallo.connect(self.estado.setText)
        self.tarea.finished.connect(lambda: self.btn_revisar.setEnabled(True))
        self.tarea.start()

    def _mostrar_hallazgos(self, errores: list[dict]) -> None:
        if not errores:
            self.estado.setText("No se encontraron errores.")
            return
        self.estado.setText("1 posible error" if len(errores) == 1 else f"{len(errores)} posibles errores")
        self.hallazgos.setPlainText("\n".join(
            f"{e['palabra']}  →  {', '.join(e['sugerencias']) or 'sin sugerencias'}"
            f"   (línea {', '.join(map(str, e['lineas'][:5]))})"
            for e in errores))
        self.hallazgos.show()

    def actualizar(self) -> None:
        metricas = calcular_metricas(self.texto.toPlainText())
        self.total.setText(str(metricas["palabras"]))
        self.unidad.setText("palabra" if metricas["palabras"] == 1 else "palabras")
        for _, clave in self.DATOS:
            self.valores[clave].setText(str(metricas[clave]))
        self.valores["lectura"].setText(_formatear_lectura(metricas["minutos_lectura"]))


# ─── Editar texto ─────────────────────────────────────────────────────────────

class PaginaEditar(Pagina):
    CASOS = [("Sin cambios", ""), ("MAYÚSCULAS", "up"), ("minúsculas", "low"),
             ("Formato Título", "title"), ("texto-para-url", "slug")]
    AJUSTES = [("Limpiar espacios", "clean"), ("Quitar acentos", "no_accents"),
               ("Quitar líneas repetidas", "dedup_lines"), ("Ordenar de la A a la Z", "sort_lines"),
               ("Ocultar datos personales", "redact")]

    def __init__(self):
        super().__init__("Editar texto", "Combina varios cambios a la vez. El original no se modifica.")
        areas = QHBoxLayout()
        areas.setSpacing(16)
        self.texto = editor("Texto original", "Pega o escribe tu texto aquí.")
        self.salida = editor("Resultado", lectura=True)
        areas.addLayout(columna("Original", self.texto), 1)
        areas.addLayout(columna("Resultado", self.salida), 1)
        self.caja.addLayout(areas, 1)

        panel = QFrame()
        panel.setObjectName("panel")
        dar_sombra(panel)
        opciones = QGridLayout(panel)
        opciones.setContentsMargins(20, 16, 20, 16)
        opciones.setHorizontalSpacing(24)
        opciones.setVerticalSpacing(10)
        self.caso = QComboBox()
        self.caso.setAccessibleName("Mayúsculas y minúsculas")
        for nombre, clave in self.CASOS:
            self.caso.addItem(nombre, clave)
        self.viejo, self.nuevo = QLineEdit(), QLineEdit()
        for campo, nombre in ((self.viejo, "Buscar"), (self.nuevo, "Reemplazar por")):
            campo.setPlaceholderText(nombre)
            campo.setAccessibleName(nombre)
            campo.textChanged.connect(lambda: self.espera.start())
        for i, control in enumerate((self.caso, self.viejo, self.nuevo)):
            opciones.addWidget(control, 0, i)
            opciones.setColumnStretch(i, 1)
        self.ajustes: dict[str, QCheckBox] = {}
        for i, (nombre, clave) in enumerate(self.AJUSTES):
            casilla = QCheckBox(nombre)
            casilla.toggled.connect(lambda: self.actualizar())
            self.ajustes[clave] = casilla
            if clave == "redact":
                casilla.setToolTip("Cambia correos, teléfonos y enlaces por [EMAIL], [TEL] y [URL]")
            opciones.addWidget(casilla, 1 + i // 3, i % 3)
        self.caja.addWidget(panel)

        acciones = QHBoxLayout()
        self.btn_copiar = BotonCopiar("Copiar resultado", self.resultado)
        self.btn_guardar = boton("Guardar como…", lambda: guardar_texto(self, self.resultado(), "texto.txt"))
        acciones.addWidget(self.btn_copiar)
        acciones.addWidget(self.btn_guardar)
        acciones.addStretch()
        self.caja.addLayout(acciones)

        self.espera = QTimer(self, singleShot=True, interval=150)
        self.espera.timeout.connect(self.actualizar)
        self.texto.textChanged.connect(self.espera.start)
        self.caso.currentIndexChanged.connect(self.actualizar)
        self.actualizar()

    def actualizar(self) -> None:
        self.espera.stop()
        elegido = self.caso.currentData()
        opciones = Namespace(
            replace=[self.viejo.text(), self.nuevo.text()] if self.viejo.text() else None,
            regex=False, wrap=None,
            **{clave: casilla.isChecked() for clave, casilla in self.ajustes.items()},
            **{clave: clave == elegido for _, clave in self.CASOS if clave},
        )
        self.salida.setPlainText(aplicar_transformaciones(self.texto.toPlainText(), opciones))
        hay_texto = bool(self.salida.toPlainText())
        self.btn_copiar.setEnabled(hay_texto)
        self.btn_guardar.setEnabled(hay_texto)

    def resultado(self) -> str:
        if self.espera.isActive():
            self.actualizar()
        return self.salida.toPlainText()


# ─── Base64 y otras codificaciones ────────────────────────────────────────────

class PaginaCodificar(Pagina):
    FORMATOS = [("Base64", "base64"), ("URL", "url"), ("HTML", "html"), ("JWT (solo leer)", "jwt")]

    def __init__(self):
        super().__init__("Base64", "Codifica o decodifica. JWT muestra el contenido sin comprobar la firma.")
        barra = QHBoxLayout()
        barra.setSpacing(12)
        self.formato = QComboBox()
        self.formato.setAccessibleName("Formato")
        for nombre, clave in self.FORMATOS:
            self.formato.addItem(nombre, clave)
        self.accion = QComboBox()
        self.accion.setAccessibleName("Acción")
        self.accion.addItem("Codificar", "enc")
        self.accion.addItem("Decodificar", "dec")
        self.btn_invertir = boton("Usar resultado como entrada", self.invertir)
        for control in (self.formato, self.accion, self.btn_invertir):
            barra.addWidget(control)
        barra.addStretch()
        self.caja.addLayout(barra)

        areas = QHBoxLayout()
        areas.setSpacing(16)
        self.texto = editor("Entrada", "Pega o escribe aquí.")
        self.salida = editor("Resultado", lectura=True)
        areas.addLayout(columna("Entrada", self.texto), 1)
        areas.addLayout(columna("Resultado", self.salida), 1)
        self.caja.addLayout(areas, 1)

        pie = QHBoxLayout()
        self.btn_copiar = BotonCopiar("Copiar resultado", self.resultado)
        self.aviso = etiqueta("", "alerta", ajustar=True)
        pie.addWidget(self.btn_copiar)
        pie.addWidget(self.aviso, 1)
        self.caja.addLayout(pie)

        self.espera = QTimer(self, singleShot=True, interval=150)
        self.espera.timeout.connect(self.actualizar)
        self.texto.textChanged.connect(self.espera.start)
        self.formato.currentIndexChanged.connect(self.actualizar)
        self.accion.currentIndexChanged.connect(self.actualizar)
        self.actualizar()

    def actualizar(self) -> None:
        self.espera.stop()
        formato, contenido = self.formato.currentData(), self.texto.toPlainText()
        es_jwt = formato == "jwt"
        self.accion.setEnabled(not es_jwt)
        resultado, aviso = "", ""
        if contenido.strip():
            try:
                with errores_como_excepcion():
                    resultado = cifrar(
                        contenido.strip() if es_jwt else contenido,
                        f"{formato}:{'dec' if es_jwt else self.accion.currentData()}")
            except ValueError as e:
                aviso = f"No se pudo procesar: {e}."
        self.salida.setPlainText(resultado)
        self.aviso.setText(aviso)
        self.btn_copiar.setEnabled(bool(resultado))
        self.btn_invertir.setEnabled(bool(resultado) and not es_jwt)

    def resultado(self) -> str:
        if self.espera.isActive():
            self.actualizar()
        return self.salida.toPlainText()

    def invertir(self) -> None:
        """Pasa el resultado a la entrada y cambia el sentido de la conversión."""
        texto = self.resultado()
        self.accion.setCurrentIndex(1 - self.accion.currentIndex())
        self.texto.setPlainText(texto)
        self.actualizar()


# ─── Comprimir ────────────────────────────────────────────────────────────────

def formatear_peso(bytes_: int) -> str:
    return f"{bytes_ / 1_048_576:.2f} MB" if bytes_ >= 1_048_576 else f"{bytes_ / 1024:.1f} KB"


def ruta_libre(origen: Path) -> Path:
    """Propone nombre_compressed.ext y numera si ya existe: nunca sobrescribe."""
    candidata = origen.with_name(f"{origen.stem}_compressed{origen.suffix}")
    numero = 2
    while candidata.exists():
        candidata = origen.with_name(f"{origen.stem}_compressed_{numero}{origen.suffix}")
        numero += 1
    return candidata


class ZonaArchivo(QPushButton):
    """Recibe un archivo arrastrado o abre el selector al pulsarla."""

    recibido = Signal(str)

    def __init__(self, elegir):
        super().__init__("Arrastra aquí una imagen o un video\no pulsa para elegirlo")
        self.setObjectName("zona")
        self.setAcceptDrops(True)
        self.setMinimumHeight(170)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clicked.connect(lambda: elegir())

    def dragEnterEvent(self, evento) -> None:
        urls = evento.mimeData().urls()
        if len(urls) == 1 and urls[0].isLocalFile():
            evento.acceptProposedAction()

    def dropEvent(self, evento) -> None:
        evento.acceptProposedAction()
        self.recibido.emit(evento.mimeData().urls()[0].toLocalFile())


class PaginaComprimir(Pagina):
    IMAGENES = {".jpg", ".jpeg", ".png"}
    VIDEOS = {".mp4", ".mov", ".mkv"}

    def __init__(self):
        super().__init__("Comprimir", "Guarda una copia más ligera junto al original.")
        self.origen: Path | None = None
        self.destino: Path | None = None
        self.tarea: Tarea | None = None
        self.cancelar = threading.Event()

        self.zona = ZonaArchivo(self.elegir)
        self.zona.recibido.connect(self.cargar)
        self.caja.addWidget(self.zona)

        fila = QHBoxLayout()
        fila.setSpacing(14)
        self.calidad = QSlider(Qt.Orientation.Horizontal)
        self.calidad.setRange(1, 100)
        self.calidad.setValue(80)
        self.calidad.setAccessibleName("Calidad")
        self.valor = etiqueta("80", "dato")
        self.valor.setMinimumWidth(40)
        self.calidad.valueChanged.connect(lambda v: self.valor.setText(str(v)))
        fila.addWidget(etiqueta("Calidad", "seccion"))
        fila.addWidget(self.calidad, 1)
        fila.addWidget(self.valor)
        self.caja.addLayout(fila)
        self.nota = etiqueta("", "suave", ajustar=True)
        self.caja.addWidget(self.nota)

        acciones = QHBoxLayout()
        self.btn_comprimir = boton("Comprimir", self.comprimir, "accion")
        self.btn_cancelar = boton("Cancelar", self.detener)
        self.progreso = QProgressBar()
        self.progreso.setRange(0, 0)
        self.progreso.setTextVisible(False)
        self.progreso.setAccessibleName("Comprimiendo")
        acciones.addWidget(self.btn_comprimir)
        acciones.addWidget(self.btn_cancelar)
        acciones.addWidget(self.progreso, 1)
        acciones.addStretch()
        self.caja.addLayout(acciones)

        self.panel = QFrame()
        self.panel.setObjectName("panel")
        dar_sombra(self.panel)
        resumen = QGridLayout(self.panel)
        resumen.setContentsMargins(24, 18, 24, 20)
        resumen.setHorizontalSpacing(32)
        self.cifras = {}
        for i, nombre in enumerate(("Antes", "Después", "Ahorro")):
            self.cifras[nombre] = etiqueta("", "titulo")
            resumen.addWidget(etiqueta(nombre, "suave"), 0, i)
            resumen.addWidget(self.cifras[nombre], 1, i)
            resumen.setColumnStretch(i, 1)
        self.guardado = etiqueta("", ajustar=True)
        resumen.addWidget(self.guardado, 2, 0, 1, 2)
        resumen.addWidget(boton("Abrir carpeta", self.abrir_carpeta), 2, 2)
        self.caja.addWidget(self.panel)
        self.mensaje = etiqueta("", "alerta", ajustar=True)
        self.caja.addWidget(self.mensaje)
        self.caja.addStretch()
        self._trabajando(False)
        self.panel.hide()

    def elegir(self) -> None:
        patrones = " ".join(f"*{e}" for e in sorted(self.IMAGENES | self.VIDEOS))
        ruta, _ = QFileDialog.getOpenFileName(self, "Elegir archivo", "", f"Imágenes y videos ({patrones})")
        if ruta:
            self.cargar(ruta)

    def cargar(self, ruta: str) -> None:
        """Valida el archivo y ajusta las opciones a su formato."""
        archivo = Path(ruta)
        extension = archivo.suffix.lower()
        self.panel.hide()
        self.mensaje.setText("")
        self.nota.setText("")
        self.origen = None
        if not archivo.is_file() or extension not in self.IMAGENES | self.VIDEOS:
            self.mensaje.setText("Ese archivo no se puede comprimir. Usa JPG, PNG, MP4, MOV o MKV.")
        elif extension in self.VIDEOS and not shutil.which("ffmpeg"):
            self.mensaje.setText("Para comprimir videos falta ffmpeg. En Componentes verás cómo instalarlo.")
        else:
            self.origen = archivo
            self.zona.setText(f"{archivo.name}\n{formatear_peso(archivo.stat().st_size)}")
            self.nota.setText({
                ".png": "Los PNG se comprimen sin perder calidad, así que este ajuste no se aplica.",
            }.get(extension, "Un valor menor pesa menos y pierde más detalle."
                  + (" Un video puede tardar varios minutos." if extension in self.VIDEOS else "")))
        if not self.origen:
            self.zona.setText("Arrastra aquí una imagen o un video\no pulsa para elegirlo")
        self._trabajando(False)

    def _trabajando(self, activo: bool) -> None:
        self.zona.setEnabled(not activo)
        self.calidad.setEnabled(not activo and not (self.origen and self.origen.suffix.lower() == ".png"))
        self.btn_comprimir.setEnabled(not activo and self.origen is not None)
        self.btn_cancelar.setVisible(activo)
        self.btn_cancelar.setEnabled(activo)
        self.progreso.setVisible(activo)

    def comprimir(self) -> None:
        origen, destino, calidad = self.origen, ruta_libre(self.origen), self.calidad.value()
        self.destino = destino
        self.cancelar.clear()
        self.panel.hide()
        self.mensaje.setText("")

        def trabajo():
            try:
                return "listo" if comprimir_archivo(origen, destino, calidad, self.cancelar) else "igual"
            except CompresionCancelada:
                return "cancelado"

        self.tarea = Tarea(trabajo, self)
        self.tarea.lista.connect(self._terminar)
        self.tarea.fallo.connect(lambda e: self._terminar("error", e))
        self._trabajando(True)
        self.tarea.start()

    def detener(self) -> None:
        self.btn_cancelar.setEnabled(False)
        self.cancelar.set()

    def _terminar(self, estado: str, detalle: str = "") -> None:
        self._trabajando(False)
        if estado == "listo":
            antes, despues = self.origen.stat().st_size, self.destino.stat().st_size
            self.cifras["Antes"].setText(formatear_peso(antes))
            self.cifras["Después"].setText(formatear_peso(despues))
            self.cifras["Ahorro"].setText(f"{(1 - despues / antes) * 100:.0f} %")
            self.guardado.setText(f"Guardado como {self.destino.name}")
            self.panel.show()
        elif estado == "igual":
            consejo = "" if self.origen.suffix.lower() == ".png" else " Prueba con una calidad menor."
            self.mensaje.setText(f"El archivo ya estaba bien comprimido, así que no se guardó una copia.{consejo}")
        elif estado == "cancelado":
            self.mensaje.setText("Compresión cancelada. No se guardó nada.")
        else:
            self.mensaje.setText(f"No se pudo comprimir: {detalle}")

    def abrir_carpeta(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.destino.parent)))


# ─── Componentes ──────────────────────────────────────────────────────────────

class PaginaComponentes(Pagina):
    def __init__(self):
        super().__init__("Componentes", "Lo que usa cada herramienta y lo que falta en este equipo.")
        self.tema = estilo.CLARO
        self.resumen = etiqueta("", "seccion", ajustar=True)
        self.tabla = QTableWidget(0, 4)
        self.tabla.setHorizontalHeaderLabels(["Estado", "Sirve para", "Componente", "Cómo instalarlo"])
        self.tabla.verticalHeader().hide()
        self.tabla.verticalHeader().setDefaultSectionSize(46)
        self.tabla.setShowGrid(False)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        cabecera = self.tabla.horizontalHeader()
        cabecera.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
        cabecera.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        cabecera.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        cabecera.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.tabla.setColumnWidth(3, 176)
        cabecera.setFixedHeight(44)
        fila = QHBoxLayout()
        fila.addWidget(self.resumen, 1)
        fila.addWidget(boton("Volver a comprobar", self.actualizar))
        self.caja.addLayout(fila)
        self.caja.addWidget(self.tabla, 1)

    def actualizar(self) -> None:
        componentes = listar_componentes()
        faltan = sum(not c.instalado for c in componentes)
        self.resumen.setText(
            f"Faltan {faltan} de {len(componentes)}. Solo necesitas los de las herramientas que uses."
            if faltan else "Tienes todos los componentes instalados.")
        self.tabla.setRowCount(len(componentes))
        for fila, comp in enumerate(componentes):
            estado = QTableWidgetItem("Instalado" if comp.instalado else "Falta")
            estado.setForeground(QColor(self.tema["bien" if comp.instalado else "alerta"]))
            self.tabla.setItem(fila, 0, estado)
            self.tabla.setItem(fila, 1, QTableWidgetItem(comp.proposito))
            self.tabla.setItem(fila, 2, QTableWidgetItem(comp.nombre))
            self.tabla.removeCellWidget(fila, 3)
            self.tabla.setItem(fila, 3, QTableWidgetItem(""))
            if not comp.instalado:
                if not comp.comando:
                    self.tabla.setItem(fila, 3, QTableWidgetItem("No incluido"))
                    continue
                btn = BotonCopiar("Copiar comando", lambda c=comp: c.comando, "mini")
                btn.setToolTip(comp.comando)
                self.tabla.setCellWidget(fila, 3, btn)


# ─── Herramientas que aún no tienen pantalla ──────────────────────────────────

class PaginaPendiente(Pagina):
    def __init__(self, tarjeta: Tarjeta):
        super().__init__(tarjeta.titulo, tarjeta.descripcion + ".")
        self.caja.addWidget(etiqueta(
            "Esta herramienta se usa desde la terminal. Cambia los nombres del ejemplo por los tuyos:",
            "suave", ajustar=True))
        comando = QLineEdit(tarjeta.ejemplo)
        comando.setReadOnly(True)
        comando.setAccessibleName("Comando equivalente")
        fila = QHBoxLayout()
        fila.addWidget(comando, 1)
        fila.addWidget(BotonCopiar("Copiar comando", lambda: tarjeta.ejemplo))
        self.caja.addLayout(fila)
        self.caja.addStretch()


# ─── Ventana ──────────────────────────────────────────────────────────────────

class Ventana(QMainWindow):
    def __init__(self, oscuro: bool = False):
        super().__init__()
        self.setWindowTitle("Swiss Knife")
        self.resize(1160, 780)
        self.setMinimumSize(960, 640)
        self.paginas: dict[str, Pagina] = {}

        self.pila = QStackedWidget()
        self.inicio = Inicio(self.abrir)
        self.pila.addWidget(self.inicio)

        centro = QWidget()
        fila = QHBoxLayout(centro)
        fila.setContentsMargins(0, 0, 0, 0)
        fila.setSpacing(0)
        fila.addWidget(self._crear_lateral())
        fila.addWidget(self.pila, 1)
        self.setCentralWidget(centro)

        self.aplicar_tema(oscuro)
        self.volver()
        QShortcut(QKeySequence("Esc"), self, activated=self.volver)
        QShortcut(QKeySequence.StandardKey.Find, self, activated=self.buscar)

    def _crear_lateral(self) -> QFrame:
        """Navegación fija: permite saltar entre herramientas sin volver al inicio."""
        lateral = QFrame()
        lateral.setObjectName("lateral")
        lateral.setFixedWidth(216)
        caja = QVBoxLayout(lateral)
        caja.setContentsMargins(14, 24, 14, 18)
        caja.setSpacing(4)
        marca = etiqueta("Swiss Knife", "marca")
        marca.setContentsMargins(10, 0, 0, 14)
        caja.addWidget(marca)

        self.grupo = QButtonGroup(self)
        self.nav: dict[str, QPushButton] = {}

        def agregar(clave: str, nombre_icono: str, color: str, accion) -> None:
            btn = boton(clave, accion, "nav")
            btn.setIcon(icono(nombre_icono, color))
            btn.setIconSize(QSize(20, 20))
            btn.setCheckable(True)
            self.grupo.addButton(btn)
            self.nav[clave] = btn
            caja.addWidget(btn)

        agregar("Inicio", "inicio", "#7F8E9B", self.volver)
        for tarjeta in PRINCIPALES:
            agregar(tarjeta.titulo, tarjeta.icono, tarjeta.color, lambda t=tarjeta: self.abrir(t))
        caja.addStretch()
        agregar("Componentes", "componentes", "#7F8E9B", self.abrir_componentes)
        self.btn_tema = boton("", lambda: self.aplicar_tema(not self.oscuro), "nav")
        self.btn_tema.setIcon(icono("tema", "#7F8E9B"))
        self.btn_tema.setIconSize(QSize(20, 20))
        caja.addWidget(self.btn_tema)
        return lateral

    def aplicar_tema(self, oscuro: bool) -> None:
        self.oscuro = oscuro
        self.tema = estilo.OSCURO if oscuro else estilo.CLARO
        QApplication.instance().setStyleSheet(estilo.hoja(self.tema))
        self.btn_tema.setText("Usar tema claro" if oscuro else "Usar tema oscuro")
        if pagina := self.paginas.get("Componentes"):
            pagina.tema = self.tema
            pagina.actualizar()

    def _marcar(self, clave: str) -> None:
        """Resalta la sección actual; las herramientas secundarias no resaltan ninguna."""
        self.grupo.setExclusive(False)
        for nombre, btn in self.nav.items():
            btn.setChecked(nombre == clave)
        self.grupo.setExclusive(True)

    def _mostrar(self, clave: str, crear) -> Pagina:
        """Crea cada página una sola vez para conservar lo que el usuario escribió."""
        if clave not in self.paginas:
            self.paginas[clave] = crear()
            self.pila.addWidget(self.paginas[clave])
        self.pila.setCurrentWidget(self.paginas[clave])
        self._marcar(clave)
        return self.paginas[clave]

    def abrir(self, tarjeta: Tarjeta) -> None:
        reales = {
            "Código QR": PaginaQR, "Contar palabras": PaginaConteo, "Editar texto": PaginaEditar,
            "Base64": PaginaCodificar, "Comprimir": PaginaComprimir,
        }
        if tarjeta.titulo in reales:
            pagina = self._mostrar(tarjeta.titulo, reales[tarjeta.titulo])
            (pagina.zona if isinstance(pagina, PaginaComprimir) else pagina.texto).setFocus()
        else:
            self._mostrar(tarjeta.titulo, lambda: PaginaPendiente(tarjeta))

    def abrir_componentes(self) -> None:
        pagina = self._mostrar("Componentes", PaginaComponentes)
        pagina.tema = self.tema
        pagina.actualizar()

    def volver(self) -> None:
        self.pila.setCurrentWidget(self.inicio)
        self._marcar("Inicio")

    def closeEvent(self, evento) -> None:
        """Detiene los trabajos en curso para no dejar ffmpeg ni archivos a medias."""
        for pagina in self.paginas.values():
            if isinstance(pagina, PaginaComprimir):
                pagina.cancelar.set()
            tarea = getattr(pagina, "tarea", None)
            if tarea is not None and tarea.isRunning():
                tarea.wait()
        super().closeEvent(evento)

    def buscar(self) -> None:
        self.volver()
        self.inicio.buscador.setFocus()


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Swiss Knife")
    app.setDesktopFileName("swiss-knife")  # enlaza la ventana con su .desktop
    app.setWindowIcon(QIcon(str(ICONO)))
    app.setStyle("Fusion")
    ventana = Ventana(oscuro=app.styleHints().colorScheme() == Qt.ColorScheme.Dark)
    ventana.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
