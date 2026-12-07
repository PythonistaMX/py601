"""Genera las presentaciones de py601 (una por bloque) con python-pptx.

Basado en el generador de py611 (mismo estilo); copia propia, no modifica py611.

Uso: python herramientas/clase/generador.py [contenido.bNN ...]
Los diagramas se dibujan con formas (sin texto dentro de imágenes).
Cada diapositiva lleva notas del presentador.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent.parent  # raíz del repositorio
VERSION = "v3"
ACENTO = RGBColor(0x0F, 0x76, 0x6E)
ACENTO_CLARO = RGBColor(0xE3, 0xF1, 0xEF)
TEXTO = RGBColor(0x1F, 0x29, 0x37)
GRIS = RGBColor(0x6B, 0x72, 0x80)
LINEA = RGBColor(0xD1, 0xD5, 0xDB)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
TITULAR, CUERPO, MONO = "Inter", "Open Sans", "Roboto Mono"
CURSO = "py601 · PySpark para ingeniería de datos: de DataFrames a Spark SQL"
PIE = "© Pythonista® 2017-2027"
W, H = 13.333, 7.5
M = 0.6


def _texto(sl, x, y, w, h, texto, tam=16, color=TEXTO, negrita=False, fuente=CUERPO, alin=PP_ALIGN.LEFT,
           ancla=MSO_ANCHOR.TOP):
    caja = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = caja.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancla
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    lineas = texto if isinstance(texto, list) else [texto]
    for i, linea in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alin
        p.space_after = Pt(8)
        r = p.add_run()
        r.text = linea
        r.font.size, r.font.bold, r.font.name = Pt(tam), negrita, fuente
        r.font.color.rgb = color
    return caja


def _caja(sl, x, y, w, h, titulo, sub="", relleno=ACENTO_CLARO, color=TEXTO, borde=None, tam=16):
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.08
    s.fill.solid()
    s.fill.fore_color.rgb = relleno
    if borde:
        s.line.color.rgb = borde
        s.line.width = Pt(1.5)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for m in ("margin_left", "margin_right"):
        setattr(tf, m, Inches(0.12))
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = titulo
    r.font.size, r.font.bold, r.font.name = Pt(tam), True, TITULAR
    r.font.color.rgb = color
    if sub:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = sub
        r2.font.size, r2.font.name = Pt(max(tam - 2, 13)), CUERPO
        r2.font.color.rgb = color if color == BLANCO else GRIS
    return s


def _flecha(sl, x1, y1, x2, y2, color=GRIS):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(2)
    ln = c.line._get_or_add_ln()
    from lxml import etree
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    tail.set("type", "triangle")
    return c


def _titulo(sl, titulo, num):
    _texto(sl, M, 0.45, W - 2 * M, 0.9, titulo, tam=30, negrita=True, fuente=TITULAR)
    _texto(sl, M, H - 0.45, 10, 0.3, f"{CURSO} · {PIE}", tam=10, color=GRIS)
    _texto(sl, W - M - 1, H - 0.45, 1, 0.3, str(num), tam=10, color=GRIS, alin=PP_ALIGN.RIGHT)


# --- diagramas --------------------------------------------------------------
def d_flujo(sl, items, y=2.6, h=1.6, resaltar=()):
    n = len(items)
    hueco = 0.45
    w = (W - 2 * M - hueco * (n - 1)) / n
    for i, it in enumerate(items):
        x = M + i * (w + hueco)
        t, s = (it if isinstance(it, tuple) else (it, ""))
        on = i in resaltar
        _caja(sl, x, y, w, h, t, s, relleno=ACENTO if on else ACENTO_CLARO, color=BLANCO if on else TEXTO,
              tam=16 if n <= 4 else 14)
        if i < n - 1:
            _flecha(sl, x + w + 0.05, y + h / 2, x + w + hueco - 0.05, y + h / 2)


def d_capas(sl, items, y=1.7, resaltar=()):
    n = len(items)
    alto = min(1.0, (H - y - 1.0) / n - 0.12)
    for i, it in enumerate(items):
        t, s = (it if isinstance(it, tuple) else (it, ""))
        on = i in resaltar
        _caja(sl, 2.2, y + i * (alto + 0.12), W - 4.4, alto, t, s, relleno=ACENTO if on else ACENTO_CLARO,
              color=BLANCO if on else TEXTO, tam=15)


def d_linea(sl, items, marca=None, y=3.6):
    x0, x1 = M + 0.4, W - M - 0.4
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y), Inches(x1), Inches(y))
    c.line.color.rgb = GRIS
    c.line.width = Pt(2.5)
    n = len(items)
    for i, it in enumerate(items):
        t, s = (it if isinstance(it, tuple) else (it, ""))
        x = x0 + (x1 - x0) * (i + 0.5) / n
        p = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - 0.13), Inches(y - 0.13), Inches(0.26), Inches(0.26))
        p.fill.solid()
        p.fill.fore_color.rgb = ACENTO
        p.line.fill.background()
        arriba = i % 2 == 0
        _texto(sl, x - 1.1, y - 1.25 if arriba else y + 0.35, 2.2, 0.9, [t] + ([s] if s else []), tam=13,
               alin=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.BOTTOM if arriba else MSO_ANCHOR.TOP)
    if marca:
        pos, etiqueta = marca
        x = x0 + (x1 - x0) * pos
        m = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y - 1.6), Inches(x), Inches(y + 1.6))
        m.line.color.rgb = ACENTO
        m.line.width = Pt(3)
        m.line.dash_style = 4
        _texto(sl, x - 1.5, y + 1.7, 3, 0.4, etiqueta, tam=13, color=ACENTO, negrita=True, alin=PP_ALIGN.CENTER)


def d_dos(sl, izq, der, y=1.8):
    w = (W - 2 * M - 0.6) / 2
    for k, (tit, items) in enumerate((izq, der)):
        x = M + k * (w + 0.6)
        _caja(sl, x, y, w, 0.7, tit, relleno=ACENTO if k == 0 else TEXTO, color=BLANCO, tam=18)
        _texto(sl, x + 0.2, y + 1.0, w - 0.4, H - y - 2.7, items, tam=16)


def d_cuadricula(sl, items, cols=None, y=1.8):
    n = len(items)
    cols = cols or (n if n <= 4 else (n + 1) // 2)
    filas = (n + cols - 1) // cols
    hueco = 0.3
    w = (W - 2 * M - hueco * (cols - 1)) / cols
    h = min(2.2, (H - y - 1.7 - hueco * (filas - 1)) / filas)
    for i, it in enumerate(items):
        t, s = (it if isinstance(it, tuple) else (it, ""))
        _caja(sl, M + (i % cols) * (w + hueco), y + (i // cols) * (h + hueco), w, h, t, s, tam=18)


def d_tabla(sl, filas, y=1.7):
    nf, nc = len(filas), len(filas[0])
    alto = min(0.55 * nf, H - y - 1.0)
    t = sl.shapes.add_table(nf, nc, Inches(M), Inches(y), Inches(W - 2 * M), Inches(alto)).table
    for i, fila in enumerate(filas):
        for j, val in enumerate(fila):
            celda = t.cell(i, j)
            celda.text = val
            celda.fill.solid()
            celda.fill.fore_color.rgb = ACENTO if i == 0 else (ACENTO_CLARO if i % 2 == 0 else BLANCO)
            for p in celda.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size, r.font.name = Pt(14), CUERPO
                    r.font.bold = i == 0
                    r.font.color.rgb = BLANCO if i == 0 else TEXTO



def d_barras(sl, cats, series, y=1.7, etiqueta=True):
    """Gráfica de barras nativa (sin texto dentro de imágenes). series: dict nombre -> valores."""
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
    cd = CategoryChartData()
    cd.categories = cats
    for nombre, vals in series.items():
        cd.add_series(nombre, vals)
    gf = sl.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M + 0.8), Inches(y), Inches(W - 2 * M - 1.6),
                             Inches(H - y - 1.7), cd)
    ch = gf.chart
    ch.font.size, ch.font.name = Pt(14), CUERPO
    ch.has_title = False
    ch.has_legend = len(series) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
    colores = [ACENTO, GRIS, RGBColor(0x94, 0xA3, 0xB8)]
    for k, s in enumerate(ch.plots[0].series):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = colores[k % 3]
    pl = ch.plots[0]
    pl.gap_width = 70
    pl.has_data_labels = etiqueta
    if etiqueta:
        pl.data_labels.font.size = Pt(14)
        pl.data_labels.show_value = True
    ch.value_axis.has_major_gridlines = False
    ch.value_axis.visible = False


def d_practica(sl, notebook, pasos):
    """Transición de la presentación al notebook: qué se hará en la práctica."""
    _caja(sl, M, 1.8, 4.6, 2.2, "Notebook " + notebook[:2], notebook[3:], relleno=ACENTO, color=BLANCO, tam=24)
    _flecha(sl, M + 4.7, 2.9, M + 5.5, 2.9)
    _texto(sl, M + 5.8, 1.8, W - 2 * M - 5.8, 4.2, [f"• {p}" for p in pasos], tam=20)


def d_arquitectura(sl, y=1.55):
    """Driver, gestor y executors dentro de los nodos, con flecha de tareas."""
    wd, hd = 4.35, 1.28
    _caja(sl, M, y, wd, hd, "Driver", "ejecuta el programa y divide el trabajo en tareas",
          relleno=ACENTO, color=BLANCO, tam=16)
    _caja(sl, W - M - wd, y, wd, hd, "Gestor del clúster", "asigna memoria y CPU",
          relleno=ACENTO, color=BLANCO, tam=16)
    x1, x2, my = M + wd + 0.06, W - M - wd - 0.06, y + hd / 2
    _flecha(sl, x1, my, x2, my, color=ACENTO)
    _texto(sl, x1, y + 0.08, x2 - x1, 0.32, "pide recursos", tam=13, color=GRIS, alin=PP_ALIGN.CENTER)

    ny, nh = y + hd + 0.78, 2.22
    caja = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(M), Inches(ny), Inches(W - 2 * M), Inches(nh))
    caja.adjustments[0] = 0.04
    caja.fill.solid()
    caja.fill.fore_color.rgb = RGBColor(0xF3, 0xF4, 0xF6)
    caja.line.color.rgb = LINEA
    caja.line.width = Pt(1.5)
    caja.shadow.inherit = False
    _texto(sl, M + 0.15, ny + 0.06, W - 2 * M - 0.3, 0.32,
           "Nodos trabajadores  ·  las computadoras del clúster", tam=14, color=GRIS, alin=PP_ALIGN.CENTER)
    ew = (W - 2 * M - 0.7) / 2
    ey, eh = ny + 0.44, nh - 0.56
    _caja(sl, M + 0.25, ey, ew, eh, "Executor", "ejecuta tareas y guarda datos en memoria", tam=16)
    _caja(sl, M + 0.25 + ew + 0.2, ey, ew, eh, "Executor", "ejecuta tareas y guarda datos en memoria", tam=16)

    dx = M + wd / 2
    _flecha(sl, dx, y + hd + 0.04, dx, ny - 0.02, color=ACENTO)
    _texto(sl, dx + 0.18, y + hd + 0.12, 3.4, 0.55, "les envía las tareas", tam=13, color=GRIS)
    gx = W - M - wd / 2
    _flecha(sl, gx, y + hd + 0.04, gx, ny - 0.02, color=GRIS)
    _texto(sl, gx - 3.55, y + hd + 0.12, 3.35, 0.55, "arranca executors", tam=13, color=GRIS, alin=PP_ALIGN.RIGHT)


DIAGRAMAS = {"flujo": d_flujo, "capas": d_capas, "linea": d_linea, "dos": d_dos, "cuadricula": d_cuadricula,
             "tabla": d_tabla, "barras": d_barras, "practica": d_practica, "arquitectura": d_arquitectura}



# --- diapositivas ------------------------------------------------------------
def construir(deck: dict):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    vacio = prs.slide_layouts[6]
    num = 0

    def nueva(notas):
        nonlocal num
        num += 1
        sl = prs.slides.add_slide(vacio)
        sl.notes_slide.notes_text_frame.text = notas
        return sl

    sl = nueva(deck["notas_portada"])
    banda = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.35), Inches(H))
    banda.fill.solid(); banda.fill.fore_color.rgb = ACENTO; banda.line.fill.background()
    sl.shapes.add_picture(str(RAIZ / "img" / "pythonista.png"), Inches(M + 0.3), Inches(0.7), height=Inches(0.9))
    _texto(sl, M + 0.3, 2.4, W - 2 * M, 0.5, f"py601 · Bloque {deck['bloque']:02d} de 10", tam=18, color=ACENTO, negrita=True)
    _texto(sl, M + 0.3, 3.0, W - 2 * M - 1, 1.6, deck["titulo"], tam=44, negrita=True, fuente=TITULAR)
    _texto(sl, M + 0.3, 4.9, W - 2 * M, 0.5, CURSO, tam=18, color=GRIS)
    _texto(sl, M + 0.3, 5.5, W - 2 * M, 0.5, "José Luis Chiquete", tam=16, color=GRIS)
    _texto(sl, M + 0.3, H - 0.6, 6, 0.3, PIE, tam=10, color=GRIS)
    sl = nueva(deck["notas_objetivo"])
    _titulo(sl, "Al terminar este bloque podrás…", num)
    _texto(sl, M, 1.7, 7.2, 4.5, [f"• {o}" for o in deck["objetivos"]], tam=20)
    _caja(sl, 8.4, 1.8, 4.3, 3.6, "Notebooks", deck["cuadernos"], tam=18)
    sl = None

    def pintar(s):
        nonlocal sl
        tipo = s[0]
        if tipo == "cortinilla":
            _, letra, titulo, resena, notas = s
            sl = nueva(notas)
            sl.background.fill.solid()
            sl.background.fill.fore_color.rgb = ACENTO
            _texto(sl, M + 0.4, 2.0, 3, 0.6, f"Sección {letra}", tam=20, color=ACENTO_CLARO, negrita=True)
            _texto(sl, M + 0.4, 2.7, W - 2 * M - 1, 1.4, titulo, tam=40, color=BLANCO, negrita=True, fuente=TITULAR)
            _texto(sl, M + 0.4, 4.3, W - 2 * M - 2, 1.4, resena, tam=20, color=BLANCO)
            _texto(sl, M, H - 0.45, 10, 0.3, f"{CURSO} · {PIE}", tam=10, color=ACENTO_CLARO)
            _texto(sl, W - M - 1, H - 0.45, 1, 0.3, str(num), tam=10, color=ACENTO_CLARO, alin=PP_ALIGN.RIGHT)
        else:
            _, titulo, args, pie, notas = s
            sl = nueva(notas)
            _titulo(sl, titulo, num)
            if isinstance(args, dict):
                DIAGRAMAS[tipo](sl, **args)
            else:
                DIAGRAMAS[tipo](sl, *args)
            if pie:
                _texto(sl, M, H - 1.35, W - 2 * M, 0.6, pie, tam=18, color=GRIS, alin=PP_ALIGN.CENTER)
    for s in deck["diapositivas"]:
        pintar(s)
    sl = nueva(deck["notas_recuerda"])
    _titulo(sl, "Recuerda sin mirar", num)
    _texto(sl, M, 1.7, W - 2 * M, 4.8, [f"{i}. {p}" for i, p in enumerate(deck["preguntas"], 1)], tam=22)
    for s in deck.get("diapositivas_final", []):
        pintar(s)
    sl = nueva(deck["notas_cierre"])
    _titulo(sl, deck.get("titulo_cierre", "Siguiente paso"), num)
    _texto(sl, M, 2.2, W - 2 * M, 2.5, deck["siguiente"], tam=26, color=ACENTO, negrita=True, fuente=TITULAR)
    destino = RAIZ / "presentaciones" / "clase" / f"py601_bloque{deck['bloque']:02d}_{deck['archivo']}_{VERSION}.pptx"
    prs.core_properties.author = "Jose Luis Chiquete <josech@gmail.com>"
    prs.core_properties.last_modified_by = "Jose Luis Chiquete <josech@gmail.com>"
    prs.core_properties.title = f"py601 · {deck['titulo']}"
    prs.core_properties.subject = "py601 · PySpark para ingeniería de datos: de DataFrames a Spark SQL"
    prs.core_properties.keywords = ""
    prs.save(destino)
    return destino, num


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    total = 0
    for m in sys.argv[1:] or ["contenido.b01","contenido.b02","contenido.b03","contenido.b04","contenido.b05","contenido.b06","contenido.b07","contenido.b08","contenido.b09","contenido.b10"]:
        try:
            mod = importlib.import_module(m)
        except ModuleNotFoundError as e:
            print("pendiente:", m, e)
            continue
        ruta, n = construir(mod.DECK)
        total += n
        print(f"{ruta.name}: {n} diapositivas")
    print("Total:", total)
