"""
📝 texts — Asistente de transformación y análisis de texto
═══════════════════════════════════════════════════════════════
Transforma, limpia, analiza y revisa ortografía en textos o archivos.

Entrada:      texto directo, ruta de archivo o entrada estándar (stdin)
Salida:       consola o --output FILE

Transformación:
    --up / --low / --title / --slug
    --clean · --no-accents · --dedup-lines · --sort-lines · --wrap N
    --replace VIEJO NUEVO [--regex] · --redact

Análisis:
    --count                  Conteo de palabras, caracteres, oraciones y líneas
    --stats                  Reporte completo: lectura, riqueza léxica y top palabras
    --extract TIPO           Extrae emails, urls o numbers
    --check [--lang es|en]   Revisión ortográfica local (requiere pyspellchecker)

Ejemplos:
    knife texts "hola mundo" --up
    knife texts notas.txt --count
    knife texts ensayo.txt --stats
    knife texts borrador.txt --check --lang es
    knife texts "Mi Título con Acentos!" --slug
    knife texts log.txt --redact -o log_limpio.txt
═══════════════════════════════════════════════════════════════
"""

import argparse
import re
import sys
import textwrap
import unicodedata
from collections import Counter
from pathlib import Path

from swiss_knife.core.deps import require
from swiss_knife.core.respuesta import AYUDA_JSON, respuesta_json
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS = {
    "spellchecker": "pyspellchecker",
    "rich": "rich",
}


# ─── Constantes de análisis ───────────────────────────────────────────────────

PALABRAS_VACIAS = {
    "es": {
        "a", "al", "algo", "ante", "con", "como", "de", "del", "desde", "e",
        "el", "ella", "ellas", "ellos", "en", "entre", "era", "es", "esa",
        "ese", "eso", "esta", "este", "esto", "fue", "ha", "hay", "la", "las",
        "le", "les", "lo", "los", "mas", "más", "me", "mi", "muy", "no", "o",
        "para", "pero", "por", "que", "qué", "se", "si", "sí", "sin", "sobre",
        "su", "sus", "te", "tu", "un", "una", "uno", "unos", "y", "ya",
    },
    "en": {
        "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
        "has", "have", "he", "in", "is", "it", "its", "of", "on", "or", "that",
        "the", "their", "there", "this", "to", "was", "were", "will", "with",
    },
}

PATRON_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PATRON_URL = re.compile(r"https?://[^\s<>\"'()]*[^\s<>\"'().,;:!?]")
PATRON_TELEFONO = re.compile(r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3,4}[\s.-]?\d{3,4}(?!\w)")
PATRON_NUMERO = re.compile(r"-?\d+(?:[.,]\d+)?")
PATRON_PALABRA = re.compile(r"[^\W\d_]+(?:['-][^\W\d_]+)*")
PATRON_BORDES = re.compile(r"^[\W_]+|[\W_]+$")


# ─── Lectura de entrada ───────────────────────────────────────────────────────

def leer_entrada(entrada: str | None) -> tuple[str, str]:
    """Obtiene el texto desde archivo, argumento directo o stdin."""
    if entrada is None or entrada == "-":
        if sys.stdin.isatty():
            raise ValueError("Debes indicar un texto, un archivo o enviar contenido por stdin.")
        return sys.stdin.read(), "stdin"

    ruta = Path(entrada)
    try:
        if ruta.exists() and ruta.is_file():
            return ruta.read_text(encoding="utf-8", errors="replace"), ruta.name
    except OSError:
        pass

    return entrada, "texto directo"


# ─── Funciones de transformación ──────────────────────────────────────────────

def quitar_acentos(texto: str) -> str:
    """Elimina signos diacríticos preservando los caracteres base."""
    normalizado = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in normalizado if not unicodedata.combining(c))


def generar_slug(texto: str) -> str:
    """Convierte un texto en slug URL-friendly en minúsculas."""
    sin_acentos = quitar_acentos(texto).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", sin_acentos)
    return slug.strip("-")


def limpiar_texto(texto: str) -> str:
    """Normaliza espacios múltiples por línea y colapsa líneas vacías repetidas."""
    lineas_limpias: list[str] = []
    linea_vacia_previa = False

    for linea in texto.splitlines():
        compacta = re.sub(r"[ \t]+", " ", linea).strip()
        if not compacta:
            if not linea_vacia_previa and lineas_limpias:
                lineas_limpias.append("")
            linea_vacia_previa = True
        else:
            lineas_limpias.append(compacta)
            linea_vacia_previa = False

    while lineas_limpias and not lineas_limpias[-1]:
        lineas_limpias.pop()

    return "\n".join(lineas_limpias)


def reemplazar_texto(texto: str, viejo: str, nuevo: str, usar_regex: bool) -> str:
    """Reemplaza ocurrencias literales o mediante expresión regular."""
    if usar_regex:
        try:
            return re.sub(viejo, nuevo, texto)
        except re.error as exc:
            raise ValueError(f"Expresión regular inválida: {exc}") from exc
    return texto.replace(viejo, nuevo)


def _parece_telefono(candidato: str) -> bool:
    """Descarta cantidades, fechas e identificadores que no tienen forma de teléfono."""
    digitos = re.sub(r"\D", "", candidato)
    if candidato.startswith("+"):
        return True
    if candidato.isdigit():
        return len(digitos) >= 10
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", candidato):
        return False  # miles: 1.500.000
    if re.fullmatch(r"(?:19|20)\d{2}[\s-](?:19|20)\d{2}", candidato):
        return False  # rango de años: 2010-2015
    return len(digitos) >= 7


def redactar_sensibles(texto: str) -> str:
    """Oculta URLs, correos electrónicos y teléfonos con marcadores genéricos."""
    resultado = PATRON_URL.sub("[URL]", texto)
    resultado = PATRON_EMAIL.sub("[EMAIL]", resultado)
    resultado = PATRON_TELEFONO.sub(
        lambda m: "[TEL]" if _parece_telefono(m.group()) else m.group(), resultado
    )
    return resultado


def deduplicar_lineas(texto: str) -> str:
    """Elimina líneas duplicadas conservando el orden original."""
    vistas: set[str] = set()
    resultado: list[str] = []
    for linea in texto.splitlines():
        if linea not in vistas:
            vistas.add(linea)
            resultado.append(linea)
    return "\n".join(resultado)


def ordenar_lineas(texto: str) -> str:
    """Ordena las líneas alfabéticamente sin distinguir mayúsculas."""
    return "\n".join(sorted(texto.splitlines(), key=str.casefold))


def ajustar_ancho(texto: str, ancho: int) -> str:
    """Ajusta el ancho máximo de línea por párrafo usando textwrap."""
    if ancho < 1:
        raise ValueError("El valor de --wrap debe ser mayor o igual a 1.")
    parrafos = texto.split("\n\n")
    envueltos = [
        textwrap.fill(p, width=ancho) if p.strip() else ""
        for p in parrafos
    ]
    return "\n\n".join(envueltos)


def aplicar_transformaciones(texto: str, args: argparse.Namespace) -> str:
    """Aplica en cadena todas las transformaciones solicitadas."""
    resultado = texto

    if args.replace:
        resultado = reemplazar_texto(resultado, args.replace[0], args.replace[1], args.regex)
    if args.redact:
        resultado = redactar_sensibles(resultado)
    if args.clean:
        resultado = limpiar_texto(resultado)
    if args.no_accents:
        resultado = quitar_acentos(resultado)
    if args.dedup_lines:
        resultado = deduplicar_lineas(resultado)
    if args.sort_lines:
        resultado = ordenar_lineas(resultado)
    if args.wrap is not None:
        resultado = ajustar_ancho(resultado, args.wrap)

    if args.up:
        resultado = resultado.upper()
    elif args.low:
        resultado = resultado.lower()
    elif args.title:
        resultado = resultado.title()
    elif args.slug:
        resultado = generar_slug(resultado)

    return resultado


# ─── Funciones de análisis y extracción ───────────────────────────────────────

def _normalizar(texto: str) -> str:
    """Unifica acentos compuestos y apóstrofos tipográficos (’ → ')."""
    return unicodedata.normalize("NFC", texto).replace("’", "'").replace("ʼ", "'")


def extraer_palabras(texto: str) -> list[str]:
    """Separa por espacios y rayas (—), como un procesador de texto.

    Cuenta números, contracciones y compuestos con guion como una palabra;
    ignora los fragmentos que solo tienen signos.
    """
    fragmentos = re.split(r"[\s—]+", _normalizar(texto))
    return [p for f in fragmentos if (p := PATRON_BORDES.sub("", f))]


def calcular_metricas(texto: str, idioma: str = "es") -> dict:
    """Calcula conteos, tiempo de lectura, riqueza léxica y palabras frecuentes."""
    palabras = extraer_palabras(texto)
    palabras_min = [p.lower() for p in palabras]
    unicas = set(palabras_min)

    lineas = texto.splitlines() if texto else []
    parrafos = [p for p in re.split(r"\n\s*\n", texto.strip()) if p.strip()] if texto.strip() else []
    oraciones = [o for o in re.split(r"[.!?]+(?:\s+|$)", texto.strip()) if o.strip()] if texto.strip() else []

    vacias = PALABRAS_VACIAS.get(idioma, PALABRAS_VACIAS["es"])
    filtradas = [p for p in palabras_min if len(p) > 1 and p not in vacias and not p.isdigit()]
    frecuencias = Counter(filtradas).most_common(10)

    total_palabras = len(palabras)
    riqueza = (len(unicas) / total_palabras * 100.0) if total_palabras else 0.0
    minutos_lectura = total_palabras / 200.0

    return {
        "palabras": total_palabras,
        "palabras_unicas": len(unicas),
        "riqueza_lexica": riqueza,
        "caracteres": len(texto),
        "caracteres_sin_espacios": len(re.sub(r"\s+", "", texto)),
        "lineas": len(lineas),
        "oraciones": len(oraciones),
        "parrafos": len(parrafos),
        "minutos_lectura": minutos_lectura,
        "top_palabras": frecuencias,
    }


def extraer_entidades(texto: str, tipo: str) -> list[str]:
    """Extrae elementos únicos manteniendo el orden de aparición."""
    patrones = {
        "emails": PATRON_EMAIL,
        "urls": PATRON_URL,
        "numbers": PATRON_NUMERO,
    }
    encontrados = patrones[tipo].findall(texto)
    vistos: set[str] = set()
    unicos: list[str] = []
    for item in encontrados:
        if item not in vistos:
            vistos.add(item)
            unicos.append(item)
    return unicos


def revisar_ortografia(texto: str, idioma: str) -> list[dict]:
    """Detecta posibles errores ortográficos y sugiere correcciones con pyspellchecker."""
    spellchecker_mod = require("spellchecker", DEPENDENCIAS["spellchecker"])
    corrector = spellchecker_mod.SpellChecker(language=idioma)

    hallazgos: dict[str, dict] = {}
    for num_linea, linea in enumerate(texto.splitlines(), start=1):
        # Omitir URLs y correos para no reportarlos como faltas ortográficas
        linea_limpia = PATRON_URL.sub(" ", _normalizar(linea))
        linea_limpia = PATRON_EMAIL.sub(" ", linea_limpia)

        for palabra in PATRON_PALABRA.findall(linea_limpia):
            if palabra.isupper() and len(palabra) > 1:
                continue  # Ignorar siglas en mayúsculas
            clave = palabra.lower()
            # Un compuesto (well-known) es válido si lo son todas sus partes
            if clave in corrector or all(parte in corrector for parte in clave.split("-")):
                continue
            if clave not in hallazgos:
                candidatos = corrector.candidates(clave) or set()
                mejor = corrector.correction(clave)
                sugerencias: list[str] = []
                if mejor and mejor != clave:
                    sugerencias.append(mejor)
                for cand in sorted(candidatos):
                    if cand != clave and cand not in sugerencias:
                        sugerencias.append(cand)
                    if len(sugerencias) >= 3:
                        break
                hallazgos[clave] = {
                    "palabra": palabra,
                    "lineas": [num_linea],
                    "sugerencias": sugerencias,
                }
            elif num_linea not in hallazgos[clave]["lineas"]:
                hallazgos[clave]["lineas"].append(num_linea)

    return list(hallazgos.values())


# ─── Presentación en Rich ─────────────────────────────────────────────────────

def _formatear_lectura(minutos: float) -> str:
    """Formatea el tiempo estimado de lectura en segundos o minutos."""
    if minutos <= 0:
        return "0 s"
    segundos = round(minutos * 60)
    if segundos < 60:
        return f"{segundos} s"
    mins, segs = divmod(segundos, 60)
    return f"{mins} min {segs} s" if segs else f"{mins} min"


def mostrar_conteo(metricas: dict, fuente: str) -> None:
    """Imprime el resumen rápido de conteo con Rich."""
    from rich.console import Console
    from rich.table import Table

    consola = Console()
    tabla = Table(title=f"[cyan]Conteo — {fuente}[/cyan]", show_header=True, header_style="bold cyan")
    tabla.add_column("Métrica", style="bold")
    tabla.add_column("Valor", justify="right", style="green")

    tabla.add_row("Palabras", str(metricas["palabras"]))
    tabla.add_row("Caracteres (con espacios)", str(metricas["caracteres"]))
    tabla.add_row("Caracteres (sin espacios)", str(metricas["caracteres_sin_espacios"]))
    tabla.add_row("Oraciones", str(metricas["oraciones"]))
    tabla.add_row("Líneas", str(metricas["lineas"]))

    consola.print(tabla)


def mostrar_estadisticas(metricas: dict, fuente: str) -> None:
    """Imprime un reporte detallado del texto y las palabras más frecuentes."""
    from rich.console import Console
    from rich.table import Table

    consola = Console()
    tabla = Table(title=f"[cyan]Estadísticas — {fuente}[/cyan]", show_header=True, header_style="bold cyan")
    tabla.add_column("Métrica", style="bold")
    tabla.add_column("Valor", justify="right", style="green")

    tabla.add_row("Palabras totales", str(metricas["palabras"]))
    tabla.add_row("Palabras únicas", str(metricas["palabras_unicas"]))
    tabla.add_row("Riqueza léxica", f"{metricas['riqueza_lexica']:.1f}%")
    tabla.add_row("Caracteres (con espacios)", str(metricas["caracteres"]))
    tabla.add_row("Caracteres (sin espacios)", str(metricas["caracteres_sin_espacios"]))
    tabla.add_row("Oraciones", str(metricas["oraciones"]))
    tabla.add_row("Párrafos", str(metricas["parrafos"]))
    tabla.add_row("Líneas", str(metricas["lineas"]))
    tabla.add_row("Tiempo estimado de lectura", _formatear_lectura(metricas["minutos_lectura"]))

    consola.print(tabla)

    if metricas["top_palabras"]:
        tabla_top = Table(title="[cyan]Top palabras frecuentes[/cyan]", show_header=True, header_style="bold cyan")
        tabla_top.add_column("#", justify="right", style="dim")
        tabla_top.add_column("Palabra", style="bold")
        tabla_top.add_column("Frecuencia", justify="right", style="yellow")

        for idx, (palabra, conteo) in enumerate(metricas["top_palabras"], start=1):
            tabla_top.add_row(str(idx), palabra, str(conteo))

        consola.print()
        consola.print(tabla_top)


def mostrar_ortografia(errores: list[dict], fuente: str, idioma: str) -> None:
    """Imprime los hallazgos ortográficos o confirmación de texto limpio."""
    from rich.console import Console
    from rich.table import Table

    consola = Console()
    if not errores:
        consola.print(f"[green]✓ Sin errores ortográficos detectados en {fuente} ({idioma}).[/green]")
        return

    tabla = Table(
        title=f"[yellow]Revisión ortográfica ({idioma}) — {fuente}[/yellow]",
        show_header=True,
        header_style="bold cyan",
    )
    tabla.add_column("Palabra", style="red")
    tabla.add_column("Líneas", style="cyan")
    tabla.add_column("Sugerencias", style="green")

    for err in errores:
        lineas_str = ", ".join(str(n) for n in err["lineas"][:5])
        if len(err["lineas"]) > 5:
            lineas_str += ", …"
        sugerencias_str = ", ".join(err["sugerencias"]) if err["sugerencias"] else "—"
        tabla.add_row(err["palabra"], lineas_str, sugerencias_str)

    consola.print(tabla)


# ─── Punto de entrada CLI ─────────────────────────────────────────────────────

def _hay_transformacion(args: argparse.Namespace) -> bool:
    """Indica si el usuario activó al menos un flag de transformación."""
    return any([
        args.up,
        args.low,
        args.title,
        args.slug,
        args.clean,
        args.no_accents,
        args.dedup_lines,
        args.sort_lines,
        args.wrap is not None,
        args.replace is not None,
        args.redact,
    ])


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife texts",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "input",
        nargs="?",
        help="Texto directo, ruta de archivo o '-' para leer desde stdin",
    )
    parser.add_argument(
        "-o", "--output",
        metavar="FILE",
        help="Guardar la salida en archivo",
    )

    # Transformaciones de formato/caso (mutuamente excluyentes entre sí)
    grupo_caso = parser.add_mutually_exclusive_group()
    grupo_caso.add_argument("--up", action="store_true", help="Convertir todo a MAYÚSCULAS")
    grupo_caso.add_argument("--low", action="store_true", help="Convertir todo a minúsculas")
    grupo_caso.add_argument("--title", action="store_true", help="Convertir a Formato Título")
    grupo_caso.add_argument("--slug", action="store_true", help="Convertir a slug URL-friendly")

    # Limpieza y edición
    parser.add_argument("--clean", action="store_true", help="Normalizar espacios y líneas vacías")
    parser.add_argument("--no-accents", action="store_true", help="Eliminar acentos y diacríticos")
    parser.add_argument("--dedup-lines", action="store_true", help="Eliminar líneas duplicadas")
    parser.add_argument("--sort-lines", action="store_true", help="Ordenar líneas alfabéticamente")
    parser.add_argument("--wrap", type=int, metavar="N", help="Ajustar ancho de línea a N caracteres")
    parser.add_argument(
        "--replace",
        nargs=2,
        metavar=("VIEJO", "NUEVO"),
        help="Reemplazar ocurrencias de VIEJO por NUEVO",
    )
    parser.add_argument(
        "--regex",
        action="store_true",
        help="Interpretar VIEJO de --replace como expresión regular",
    )
    parser.add_argument(
        "--redact",
        action="store_true",
        help="Ocultar emails, teléfonos y URLs ([EMAIL], [TEL], [URL])",
    )

    # Análisis y ortografía
    grupo_analisis = parser.add_mutually_exclusive_group()
    grupo_analisis.add_argument("--count", action="store_true", help="Contar palabras, caracteres, oraciones y líneas")
    grupo_analisis.add_argument("--stats", action="store_true", help="Mostrar estadísticas completas y top palabras")
    grupo_analisis.add_argument(
        "--extract",
        choices=["emails", "urls", "numbers"],
        help="Extraer entidades únicas del texto",
    )
    grupo_analisis.add_argument(
        "--check",
        action="store_true",
        help="Revisar ortografía del texto (requiere pyspellchecker)",
    )
    parser.add_argument(
        "--lang",
        choices=["es", "en"],
        default="es",
        help="Idioma para --check y stopwords de --stats (default: es)",
    )

    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)
    parser.add_argument("--json", action="store_true", help=AYUDA_JSON)

    args = parser.parse_args()

    with respuesta_json(args.json) as datos:
        _ejecutar(args, datos)


def _ejecutar(args: argparse.Namespace, datos: dict) -> None:
    """Ejecuta la operación y anota en `datos` el resultado para --json."""
    from rich.console import Console

    consola = Console()
    try:
        texto, fuente = leer_entrada(args.input)
    except ValueError as exc:
        consola.print(f"[red]✗ {exc}[/red]")
        sys.exit(1)

    hay_analisis = any([args.count, args.stats, args.extract is not None, args.check])
    hay_transf = _hay_transformacion(args)

    if args.output:
        verificar_salida(args.output, args.force)

    if hay_transf:
        try:
            texto = aplicar_transformaciones(texto, args)
        except ValueError as exc:
            consola.print(f"[red]✗ {exc}[/red]")
            sys.exit(1)

    if args.extract:
        items = extraer_entidades(texto, args.extract)
        salida_texto = "\n".join(items)
        datos["items"] = items
        if args.output:
            out = Path(args.output)
            out.write_text(salida_texto + ("\n" if salida_texto else ""), encoding="utf-8")
            datos["output"] = str(out.resolve())
            consola.print(f"[green]✓ {len(items)} elemento(s) guardados en:[/green] [cyan]{out.resolve()}[/cyan]")
        elif items:
            print(salida_texto)
        else:
            consola.print(f"[yellow]⚠ No se encontraron {args.extract} en {fuente}.[/yellow]")
        return

    if args.check:
        errores = revisar_ortografia(texto, args.lang)
        datos["errors"] = errores
        mostrar_ortografia(errores, fuente, args.lang)
        return

    if args.stats:
        metricas = calcular_metricas(texto, args.lang)
        datos.update(metricas)
        mostrar_estadisticas(metricas, fuente)
        return

    if args.count or (not hay_analisis and not hay_transf):
        metricas = calcular_metricas(texto, args.lang)
        datos.update(metricas)
        mostrar_conteo(metricas, fuente)
        return

    # Resultado de transformación
    if args.output:
        out = Path(args.output)
        out.write_text(texto, encoding="utf-8")
        datos["output"] = str(out.resolve())
        consola.print(f"[green]✓ Guardado en:[/green] [cyan]{out.resolve()}[/cyan]")
    else:
        datos["text"] = texto
        print(texto)
