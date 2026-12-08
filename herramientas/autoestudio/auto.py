"""Generador de las guías de estudio autodidactas de py601 (A1-A7).

Estilo de las guías autodidactas de py401 (19-22): portada, introducción,
«Lo que necesitas», «Temas por ver», partes con qué es / por qué importa / cuidado,
fórmulas con cada símbolo definido en palabras, repaso, tabla resumen,
«Explícalo con tus palabras» y «Ahora te toca practicar».
Diagramas con formas nativas; sin código en pantalla; notas en todas las diapositivas.
Uso: python auto.py contenido.a01 [contenido.a02 ...]
"""
from __future__ import annotations
import importlib, sys
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent.parent  # raíz del repositorio
SALIDA = RAIZ / "presentaciones" / "autoestudio"
LOGO = RAIZ / "img" / "pythonista.png"
TEAL = RGBColor(0x00, 0x71, 0x86)
OSCURO = RGBColor(0x0B, 0x3C, 0x49)
AMBAR = RGBColor(0xA8, 0x6A, 0x00)
CLARO = RGBColor(0xE3, 0xF1, 0xF3)
CREMA = RGBColor(0xFB, 0xF3, 0xE4)
GRIS = RGBColor(0x55, 0x63, 0x6B)
LINEA = RGBColor(0xC9, 0xD6, 0xDA)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
TIT, CUE = "Montserrat", "Open Sans"
PIE = "© Pythonista® 2017-2027"
REPO = "github.com/PythonistaMX/py601/blob/main/"
W, H, M = 13.333, 7.5, 0.75


def texto(sl, x, y, w, h, lineas, tam=16, color=OSCURO, neg=False, fuente=CUE, alin=PP_ALIGN.LEFT,
          ancla=MSO_ANCHOR.TOP, esp=6, vi=None):
    """lineas: str | list; cada elemento str o lista de (texto, negrita, color)."""
    caja = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = caja.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancla
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    lineas = lineas if isinstance(lineas, list) else [lineas]
    for i, ln in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alin
        p.space_after = Pt(esp)
        partes = ln if isinstance(ln, (list, tuple)) else [(ln, neg, color)]
        for t, n, c in partes:
            r = p.add_run()
            r.text = t
            r.font.size, r.font.bold, r.font.name = Pt(tam), n, fuente
            r.font.color.rgb = c
    return caja


def rect(sl, x, y, w, h, relleno, redondo=True, borde=None):
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if redondo else MSO_SHAPE.RECTANGLE,
                            Inches(x), Inches(y), Inches(w), Inches(h))
    if redondo:
        s.adjustments[0] = 0.06
    if relleno is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = relleno
    if borde:
        s.line.color.rgb = borde
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def caja(sl, x, y, w, h, titulo, sub="", relleno=CLARO, color=OSCURO, tam=15, borde=None):
    s = rect(sl, x, y, w, h, relleno, borde=borde)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for m in ("margin_left", "margin_right"):
        setattr(tf, m, Inches(0.1))
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = titulo
    r.font.size, r.font.bold, r.font.name = Pt(tam), True, TIT
    r.font.color.rgb = color
    if sub:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = sub
        r2.font.size, r2.font.name = Pt(max(tam - 3, 11)), CUE
        r2.font.color.rgb = color if color == BLANCO else GRIS
    return s


def flecha(sl, x1, y1, x2, y2, color=GRIS):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(2)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd").set("type", "triangle")


# ---- diagramas dentro de una tarjeta (x, y, w, h) ---------------------------
def g_flujo(sl, x, y, w, h, items, resaltar=()):
    """Cajas en fila con flechas. items: [(titulo, sub)]."""
    n = len(items)
    hueco = 0.35
    bw = (w - hueco * (n - 1)) / n
    bh = min(h, 1.5)
    yy = y + (h - bh) / 2
    for i, (t, s) in enumerate(items):
        xx = x + i * (bw + hueco)
        res = i in resaltar
        caja(sl, xx, yy, bw, bh, t, s, relleno=TEAL if res else CLARO, color=BLANCO if res else OSCURO,
             tam=11 if bw < 1.3 else (12 if bw < 1.6 else 14))
        if i < n - 1:
            flecha(sl, xx + bw + 0.04, yy + bh / 2, xx + bw + hueco - 0.04, yy + bh / 2)


def g_pila(sl, x, y, w, h, items, resaltar=(), flechas=False):
    """Cajas apiladas. items: [(titulo, sub)]."""
    n = len(items)
    hueco = 0.25 if flechas else 0.15
    bh = (h - hueco * (n - 1)) / n
    for i, (t, s) in enumerate(items):
        yy = y + i * (bh + hueco)
        res = i in resaltar
        caja(sl, x, yy, w, bh, t, s, relleno=TEAL if res else CLARO, color=BLANCO if res else OSCURO, tam=14)
        if flechas and i < n - 1:
            flecha(sl, x + w / 2, yy + bh + 0.02, x + w / 2, yy + bh + hueco - 0.02)


def g_dos(sl, x, y, w, h, izq, der):
    """Dos columnas: (titulo, [lineas])."""
    cw = (w - 0.3) / 2
    for j, (t, ls) in enumerate((izq, der)):
        xx = x + j * (cw + 0.3)
        caja(sl, xx, y, cw, 0.6, t, relleno=TEAL if j == 0 else OSCURO, color=BLANCO, tam=14)
        texto(sl, xx + 0.1, y + 0.8, cw - 0.2, h - 0.8, [f"• {l}" for l in ls], tam=14, color=OSCURO)


def g_rejilla(sl, x, y, w, h, items, cols=2, resaltar=()):
    n = len(items)
    filas = (n + cols - 1) // cols
    cw = (w - 0.2 * (cols - 1)) / cols
    ch = (h - 0.2 * (filas - 1)) / filas
    for i, (t, s) in enumerate(items):
        xx = x + (i % cols) * (cw + 0.2)
        yy = y + (i // cols) * (ch + 0.2)
        res = i in resaltar
        caja(sl, xx, yy, cw, ch, t, s, relleno=TEAL if res else CLARO, color=BLANCO if res else OSCURO, tam=14)


def g_tabla(sl, x, y, w, filas, anchos=None, tam=12, alto_fila=0.42):
    nf, nc = len(filas), len(filas[0])
    t = sl.shapes.add_table(nf, nc, Inches(x), Inches(y), Inches(w), Inches(alto_fila * nf)).table
    anchos = anchos or [w / nc] * nc
    for j, a in enumerate(anchos):
        t.columns[j].width = Inches(a)
    for i, fila in enumerate(filas):
        t.rows[i].height = Inches(alto_fila)
        for j, val in enumerate(fila):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = TEAL if i == 0 else (CLARO if i % 2 == 0 else BLANCO)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = str(val)
            r.font.size, r.font.name = Pt(tam), CUE
            r.font.bold = i == 0 or j == 0
            r.font.color.rgb = BLANCO if i == 0 else OSCURO


def g_barras(sl, x, y, w, h, datos, unidad=""):
    """Barras horizontales dibujadas con formas. datos: [(etiqueta, valor)]."""
    mx = max(v for _, v in datos)
    n = len(datos)
    bh = min(0.55, (h - 0.15 * (n - 1)) / n)
    lw = 1.8
    for i, (e, v) in enumerate(datos):
        yy = y + i * (bh + 0.15)
        texto(sl, x, yy, lw - 0.1, bh, e, tam=13, alin=PP_ALIGN.RIGHT, ancla=MSO_ANCHOR.MIDDLE)
        bw = max(0.05, (w - lw - 1.1) * v / mx)
        rect(sl, x + lw, yy, bw, bh, TEAL if i == 0 else LINEA, redondo=False)
        texto(sl, x + lw + bw + 0.08, yy, 1.0, bh, f"{v:g}{unidad}", tam=13, ancla=MSO_ANCHOR.MIDDLE, neg=True)


DIAG = {"flujo": g_flujo, "pila": g_pila, "dos": g_dos, "rejilla": g_rejilla, "barras": g_barras}


def dibujar(sl, d, x, y, w, h):
    if not d:
        return
    tipo, args = d[0], d[1:]
    if tipo == "dos":
        g_dos(sl, x, y, w, h, args[0], args[1])
        return
    if tipo == "tabla":
        filas = args[0]
        kw = args[1] if len(args) > 1 else {}
        g_tabla(sl, x, y, w, filas, **kw)
    else:
        kw = args[1] if len(args) > 1 else {}
        DIAG[tipo](sl, x, y, w, h, args[0], **kw)


# ---- marco común --------------------------------------------------------------
class Guia:
    def __init__(self, num, tema, archivo):
        self.num, self.tema, self.archivo = num, tema, archivo
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        self.prs.core_properties.author = "José Luis Chiquete"
        self.prs.core_properties.title = f"py601 · Guía de estudio A{num} · {tema}"
        self.meta = []  # (tipo, define, anuncio)

    def _nueva(self, notas, tipo, define=(), anuncio=False, fondo=None):
        sl = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        if fondo is not None:
            bg = sl.background.fill
            bg.solid()
            bg.fore_color.rgb = fondo
        sl.notes_slide.notes_text_frame.text = notas
        self.meta.append({"tipo": tipo, "define": list(define), "anuncio": anuncio})
        return sl

    def _pie(self, sl, oscuro=False):
        c = BLANCO if oscuro else GRIS
        texto(sl, M, H - 0.5, 9, 0.3, f"py601 · Guía de estudio A{self.num} · {PIE}", tam=10, color=c)
        texto(sl, W - M - 1, H - 0.5, 1, 0.3, str(len(self.prs.slides)), tam=10, color=c, alin=PP_ALIGN.RIGHT)

    def _cabeza(self, sl, kicker, titulo, sub=None):
        texto(sl, M, 0.42, W - 2 * M, 0.32, kicker.upper(), tam=13, color=TEAL, neg=True)
        texto(sl, M, 0.78, W - 2 * M, 0.75, titulo, tam=30 if len(titulo) <= 46 else 26, neg=True, fuente=TIT)
        if sub:
            texto(sl, M, 1.5, W - 2 * M, 0.45, sub, tam=17, color=TEAL)

    # ---- tipos de diapositiva ----
    def portada(self, titulo, sub, notas):
        sl = self._nueva(notas, "portada", anuncio=True)
        rect(sl, 8.9, 0, W - 8.9, H, TEAL, redondo=False)
        if LOGO.exists():
            sl.shapes.add_picture(str(LOGO), Inches(9.9), Inches(2.55), Inches(2.4))
        texto(sl, M, 1.2, 7.8, 0.4, f"PY601 · GUÍA DE ESTUDIO · A{self.num}", tam=14, color=TEAL, neg=True)
        texto(sl, M, 1.75, 7.8, 2.0, titulo, tam=40, neg=True, fuente=TIT)
        texto(sl, M, 3.95, 7.8, 1.0, sub, tam=18, color=GRIS)
        texto(sl, M, 5.2, 7.8, 0.4, "José Luis Chiquete", tam=15, neg=True)
        texto(sl, M, 5.6, 7.8, 0.4, "py601 · PySpark para ingeniería de datos: de DataFrames a Spark SQL", tam=12, color=GRIS)
        self._pie(sl)

    def introduccion(self, pregunta, trata, importa, podras, diagrama, notas, prerreq=""):
        sl = self._nueva(notas, "intro", anuncio=True)
        self._cabeza(sl, "Introducción · para qué sirve esta guía", pregunta)
        texto(sl, M, 1.75, 5.6, 4.3, [
            [("De qué trata: ", True, TEAL), (trata, False, OSCURO)],
            [("Por qué importa: ", True, TEAL), (importa, False, OSCURO)],
            [("Al terminar podrás: ", True, TEAL), (podras, False, OSCURO)],
        ], tam=15, esp=12)
        if prerreq:
            texto(sl, M, 5.95, 5.6, 0.6, prerreq, tam=13, color=GRIS)
        rect(sl, 6.75, 1.75, 5.85, 4.6, BLANCO, borde=LINEA)
        dibujar(sl, diagrama, 7.0, 2.0, 5.35, 4.1)
        self._pie(sl)

    def necesitas(self, titulo, filas, notas):
        """filas: [(etiqueta, texto)] hasta 4."""
        sl = self._nueva(notas, "necesitas", anuncio=True)
        self._cabeza(sl, "Antes de empezar · lo que necesitas", titulo)
        n = len(filas)
        fh = min(1.15, 4.6 / n - 0.15)
        for i, (e, t) in enumerate(filas):
            yy = 1.8 + i * (fh + 0.18)
            caja(sl, M, yy, 3.0, fh, e, relleno=CREMA, color=AMBAR, tam=14)
            texto(sl, M + 3.25, yy, W - 2 * M - 3.25, fh, t, tam=15, ancla=MSO_ANCHOR.MIDDLE)
        self._pie(sl)

    def temas(self, titulo, partes, notas, nota_final="Al final: un repaso, una tabla resumen y preguntas para comprobar lo que entendiste."):
        sl = self._nueva(notas, "temas", anuncio=True)
        self._cabeza(sl, "Temas por ver · cómo está organizada", titulo)
        texto(sl, M, 2.0, 4.6, 3.0, [nota_final], tam=15, color=GRIS)
        n = len(partes)
        fh = min(0.78, 5.0 / n - 0.1)
        for i, (t, s) in enumerate(partes):
            yy = 1.75 + i * (fh + 0.1)
            caja(sl, 5.7, yy, 0.6, fh, str(i + 1), relleno=TEAL, color=BLANCO, tam=16)
            rect(sl, 6.4, yy, 6.2, fh, CLARO)
            texto(sl, 6.55, yy + 0.06, 5.95, fh - 0.1, [[(t, True, OSCURO)], [(s, False, GRIS)]], tam=13, esp=1,
                  ancla=MSO_ANCHOR.MIDDLE)
        self._pie(sl)

    def parte(self, n, titulo, desc, notas):
        sl = self._nueva(notas, "parte", anuncio=True, fondo=TEAL)
        texto(sl, M, 2.2, 11, 0.8, f"Parte {n}", tam=40, color=BLANCO, neg=True, fuente=TIT)
        texto(sl, M, 3.1, 11, 1.0, titulo, tam=28, color=BLANCO, neg=True, fuente=TIT)
        texto(sl, M, 4.3, 10.5, 1.4, desc, tam=17, color=BLANCO)
        self._pie(sl, oscuro=True)

    def concepto(self, kicker, titulo, sub, que, importa, cuidado, diagrama, notas, define=(), ejemplo=None):
        """Bloques a la izquierda (qué es, por qué importa, cuidado) y diagrama a la derecha."""
        sl = self._nueva(notas, "concepto", define=define)
        self._cabeza(sl, kicker, titulo, sub)
        bloques = [("QUÉ ES", que, TEAL), ("POR QUÉ IMPORTA", importa, OSCURO)]
        if ejemplo:
            bloques.append(("CON LOS DATOS DEL NOTEBOOK", ejemplo, TEAL))
        if cuidado:
            bloques.append(("CUIDADO", cuidado, AMBAR))
        n = len(bloques)
        bh = (4.75 - 0.15 * (n - 1)) / n
        for i, (e, t, c) in enumerate(bloques):
            yy = 2.1 + i * (bh + 0.15)
            rect(sl, M, yy, 0.07, bh, c, redondo=False)
            texto(sl, M + 0.2, yy, 5.25, bh, [[(e, True, c)], [(t, False, OSCURO)]], tam=13 if n > 3 else 14, esp=3)
        rect(sl, 6.75, 2.1, 5.85, 4.75, BLANCO, borde=LINEA)
        dibujar(sl, diagrama, 6.95, 2.3, 5.45, 4.35)
        self._pie(sl)

    def formula(self, kicker, titulo, sub, formula, simbolos, ejemplo, lectura, notas, define=()):
        sl = self._nueva(notas, "formula", define=define)
        self._cabeza(sl, kicker, titulo, sub)
        rect(sl, M, 2.15, 6.0, 1.35, CLARO)
        texto(sl, M + 0.25, 2.25, 5.5, 0.3, "FÓRMULA", tam=12, color=TEAL, neg=True)
        texto(sl, M + 0.25, 2.6, 5.5, 0.8, formula, tam=21 if len(formula) <= 36 else 17, neg=True, fuente=TIT)
        texto(sl, M, 3.7, 6.0, 0.3, "QUÉ SIGNIFICA CADA SÍMBOLO", tam=12, color=TEAL, neg=True)
        texto(sl, M, 4.05, 6.0, 2.8, [[(f"{s}: ", True, OSCURO), (d, False, OSCURO)] for s, d in simbolos], tam=14, esp=5)
        rect(sl, 7.05, 2.15, 5.55, 4.7, BLANCO, borde=LINEA)
        texto(sl, 7.3, 2.3, 5.1, 0.3, "EJEMPLO PASO A PASO", tam=12, color=TEAL, neg=True)
        texto(sl, 7.3, 2.7, 5.1, 2.6, ejemplo, tam=14, esp=6)
        y_lee = 4.6 if len(lectura) > 160 else 5.45  # lecturas largas empiezan más arriba, bajo el ejemplo
        rect(sl, 7.3, y_lee, 0.07, 1.2 + (5.45 - y_lee), AMBAR, redondo=False)
        texto(sl, 7.5, y_lee, 4.9, 1.25 + (5.45 - y_lee), [[("CÓMO SE LEE", True, AMBAR)], [(lectura, False, OSCURO)]], tam=13, esp=3)
        self._pie(sl)

    def diagrama(self, kicker, titulo, sub, diagrama, pie_texto, notas, define=(), lateral=None):
        """Diagrama a ancho completo, con texto opcional a la izquierda."""
        sl = self._nueva(notas, "diagrama", define=define)
        self._cabeza(sl, kicker, titulo, sub)
        if lateral:
            texto(sl, M, 2.15, 4.4, 4.2, [f"• {l}" for l in lateral], tam=15, esp=9)
            dibujar(sl, diagrama, 5.45, 2.15, W - M - 5.45, 4.2)
        else:
            dibujar(sl, diagrama, M, 2.15, W - 2 * M, 4.2)
        if pie_texto:
            texto(sl, M, 6.45, W - 2 * M, 0.4, pie_texto, tam=13, color=GRIS, alin=PP_ALIGN.CENTER)
        self._pie(sl)

    def errores(self, titulo, filas, notas):
        """filas: [(etiqueta, error, cómo evitarlo)]."""
        sl = self._nueva(notas, "errores")
        self._cabeza(sl, "Errores comunes", titulo)
        n = len(filas)
        fh = min(1.4, (4.8 - 0.15 * (n - 1)) / n)
        for i, (e, mal, bien) in enumerate(filas):
            yy = 1.85 + i * (fh + 0.15)
            caja(sl, M, yy, 2.4, fh, e, relleno=CREMA, color=AMBAR, tam=14)
            texto(sl, M + 2.6, yy, 4.6, fh, [[("Error: ", True, AMBAR), (mal, False, OSCURO)]], tam=13, ancla=MSO_ANCHOR.MIDDLE)
            texto(sl, M + 7.4, yy, W - 2 * M - 7.4, fh, [[("Mejor: ", True, TEAL), (bien, False, OSCURO)]], tam=13,
                  ancla=MSO_ANCHOR.MIDDLE)
        self._pie(sl)

    def repaso(self, titulo, ideas, notas):
        sl = self._nueva(notas, "repaso")
        self._cabeza(sl, "Repaso · las ideas clave", titulo)
        texto(sl, M, 1.85, W - 2 * M, 4.9, [[(f"{i + 1}. ", True, TEAL), (t, False, OSCURO)] for i, t in enumerate(ideas)],
              tam=16, esp=10)
        self._pie(sl)

    def resumen(self, titulo, filas, notas, anchos=None, tam=12):
        sl = self._nueva(notas, "resumen")
        self._cabeza(sl, "Repaso · resumen", titulo)
        alto = min(0.5, 4.8 / len(filas))
        g_tabla(sl, M, 1.75, W - 2 * M, filas, anchos=anchos, tam=tam, alto_fila=alto)
        self._pie(sl)

    def explicalo(self, preguntas, sabes, notas):
        sl = self._nueva(notas, "explicalo")
        self._cabeza(sl, "Repaso · explícalo y compruébalo", "Antes de practicar, revisa lo que sabes")
        cw = (W - 2 * M - 0.4) / 2
        for j, (t, ls, c) in enumerate((("Explícalo con tus palabras", preguntas, AMBAR),
                                        ("Sabes que lo entendiste si…", sabes, TEAL))):
            xx = M + j * (cw + 0.4)
            caja(sl, xx, 1.8, cw, 0.6, t, relleno=c, color=BLANCO, tam=15)
            rect(sl, xx, 2.5, cw, 4.3, BLANCO, borde=LINEA)
            texto(sl, xx + 0.2, 2.65, cw - 0.4, 4.0, [f"• {l}" for l in ls], tam=14, esp=8)
        self._pie(sl)

    def practica(self, resumen, notebooks, siguiente, notas):
        """notebooks: [(numero, archivo, que practicar)]."""
        sl = self._nueva(notas, "practica", fondo=OSCURO)
        texto(sl, M, 0.6, 8.0, 0.8, "Ahora te toca practicar", tam=34, color=BLANCO, neg=True, fuente=TIT)
        texto(sl, M, 1.55, 7.6, 2.0, [f"• {l}" for l in resumen], tam=15, color=BLANCO, esp=5)
        y = 3.75 if len(notebooks) <= 2 else 3.55
        texto(sl, M, y - 0.4, 7.6, 0.35, "PRACTICA CON LOS EJERCICIOS DE", tam=13, color=RGBColor(0x9F, 0xD8, 0xE2), neg=True)
        fh = min(0.62, (2.85 - 0.1 * (len(notebooks) - 1)) / len(notebooks))
        for i, (num, arch, que) in enumerate(notebooks):
            yy = y + i * (fh + 0.1)
            rect(sl, M, yy, 7.6, fh, BLANCO)
            texto(sl, M + 0.15, yy + 0.04, 7.3, fh - 0.08,
                  [[(f"Notebook {num} · ", True, TEAL), (que, False, OSCURO)], [(REPO + arch, False, GRIS)]],
                  tam=12, esp=1, ancla=MSO_ANCHOR.MIDDLE)
        texto(sl, M, 6.5, 8.0, 0.4, siguiente, tam=13, color=BLANCO)
        if LOGO.exists():
            sl.shapes.add_picture(str(LOGO), Inches(9.7), Inches(2.4), Inches(2.4))
        self._pie(sl, oscuro=True)

    def guardar(self):
        SALIDA.mkdir(parents=True, exist_ok=True)
        ruta = SALIDA / self.archivo
        self.prs.save(ruta)
        return ruta


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    total = 0
    for mod in sys.argv[1:]:
        g = importlib.import_module(mod).construir()
        r = g.guardar()
        print(f"{r.name}: {len(g.prs.slides)} diapositivas")
        total += len(g.prs.slides)
    print("Total:", total)
