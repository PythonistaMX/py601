"""Verificación de las guías A1-A7: reglas de estilo, estructura, desbordes estimados y precedencia de conceptos."""
import importlib, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pptx.util import Emu

REPO = Path(__file__).resolve().parent.parent.parent  # raíz del repositorio
MODS = [f"contenido.a0{i}" for i in range(1, 8)]
PIE = "© Pythonista® 2017-2027"
PROHIBIDO = [(r"\bsesi[oó]n(es)?\b", "sesión"), (r"pythonista[.]io", "dominio del sitio"),
             (r"\b(19|20)\d\d\b", "año"), (r"\b(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b", "mes"),
             (r"\b\w+\.\w+\(", "código: método"), (r"\bF\.|\bdf\.|spark\.\w", "código: objeto"), (r"\w\(\)", "código: llamada"),
             (r"\bDelta\b|Unity", "Delta/UC")]
PERMITIDO_ANIO = {"2017-2027"}
TERMINOS = {
    "Big Data": r"\bbig data\b", "clúster": r"\bclúster(es)?\b", "almacén de datos": r"almac[eé]n(es)? de datos",
    "esquema": r"\besquemas?\b", "esquema en escritura": r"esquema en escritura", "esquema en lectura": r"esquema en lectura",
    "lago de datos": r"\blagos? de datos\b", "lakehouse": r"\blakehouse\b", "canalización": r"canalizaci[oó]n(es)?",
    "ETL": r"(?-i:\bETL\b)", "ELT": r"(?-i:\bELT\b)", "medallón": r"medall[oó]n", "bronce": r"\bbronce\b", "reproceso": r"reproces",
    "lote": r"\blotes?\b", "flujo continuo": r"flujo continuo", "SLA": r"(?-i:\bSLA\b)", "Spark": r"(?-i:\bSpark\b)",
    "driver": r"\bdriver\b", "executor": r"\bexecutors?\b", "gestor del clúster": r"gestor(es)? del clúster", "modo local": r"modo local",
    "SparkSession": r"SparkSession", "SparkContext": r"SparkContext", "partición": r"\bparticion(es)?\b|\bpartición\b",
    "RDD": r"(?-i:\bRDD\b)", "DataFrame": r"\bDataFrames?\b", "transformación": r"\btransformaci[oó]n(es)?\b",
    "acción": r"\bacci[oó]n(es)?\b", "evaluación perezosa": r"perezos", "etapa": r"\betapas?\b", "shuffle": r"\bshuffle\b",
    "linaje": r"\blinaje\b", "columnar": r"\bcolumnar\b", "compresión": r"compresi[oó]n", "poda de particiones": r"\bpoda\b",
    "idempotente": r"idempot", "contrato de datos": r"\bcontratos?\b", "NULL": r"(?-i:\bNULL\b)", "cuarentena": r"cuarentena",
    "conciliación": r"concilia", "regla de calidad": r"reglas? de calidad", "granularidad": r"granularidad",
    "función de ventana": r"\bventanas?\b", "hechos": r"\bhechos\b", "dimensiones": r"\bdimensi[oó]n(es)?\b", "llave": r"\bllaves?\b",
    "cardinalidad": r"cardinalidad", "broadcast": r"\bbroadcast\b", "producto cartesiano": r"cartesiano", "SQL": r"(?-i:\bSQL\b)",
    "vista temporal": r"vistas? temporal(es)?", "plan físico": r"planes? f[ií]sicos?", "plan lógico": r"planes? l[oó]gicos?",
    "modo ANSI": r"(?-i:\bANSI\b)", "DDL": r"(?-i:\bDDL\b)", "DML": r"(?-i:\bDML\b)", "CTAS": r"(?-i:\bCTAS\b)", "PIVOT": r"(?-i:\bPIVOT\b)",
    "criterio de aceptación": r"criterios? de aceptaci", "ejecución adaptativa": r"adaptativa", "metadatos": r"metadatos",
    "agregación": r"\bagregaci[oó]n(es)?\b", "semiestructurado": r"semiestructurad", "conversión tolerante": r"tolerante",
    "nulificabilidad": r"nulificab", "plata": r"\bplata\b", "oro": r"(?-i:\boro\b)",
}


def textos(sl):
    out = []
    for sh in sl.shapes:
        if sh.has_text_frame:
            out.append(sh.text_frame.text)
        if getattr(sh, "has_table", False) and sh.has_table:
            for r in sh.table.rows:
                for c in r.cells:
                    out.append(c.text_frame.text)
    return "\n".join(out)


def desbordes(sl):
    """Estimación: caracteres por línea según el ancho y el tamaño de letra."""
    malos = []
    for sh in sl.shapes:
        if not sh.has_text_frame or not sh.text_frame.text.strip():
            continue
        w = Emu(sh.width).inches
        h = Emu(sh.height).inches
        alto = 0
        for p in sh.text_frame.paragraphs:
            tam = max([r.font.size.pt for r in p.runs if r.font.size] or [14])
            cpl = max(1, w * 72 / (tam * 0.52))
            lineas = max(1, -(-len(p.text) // int(cpl)))
            alto += lineas * tam * 1.2 / 72 + 6 / 72
        if alto > h * 1.15 + 0.1:
            malos.append(f"{sh.text_frame.text[:40]!r} (≈{alto:.2f} in en {h:.2f} in)")
    return malos


def main():
    errores, avisos, formulas, resumen = [], [], [], []
    vistos = {}
    definidos = {}
    orden = 0
    for m in MODS:
        g = importlib.import_module(m).construir()
        nombre = g.archivo
        slides = list(g.prs.slides)
        tipos = [x["tipo"] for x in g.meta]
        if tipos[:4] != ["portada", "intro", "necesitas", "temas"]:
            errores.append(f"{nombre}: apertura {tipos[:4]}")
        for t in ("repaso", "resumen", "explicalo", "practica"):
            if t not in tipos:
                errores.append(f"{nombre}: falta {t}")
        if tipos[-1] != "practica":
            errores.append(f"{nombre}: no cierra con práctica")
        sin_notas = 0
        for i, (sl, meta) in enumerate(zip(slides, g.meta), 1):
            orden += 1
            t = textos(sl)
            notas = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
            if not notas.strip():
                sin_notas += 1
            if PIE not in t:
                errores.append(f"{nombre} d{i}: sin pie")
            todo = t + "\n" + notas
            for rx, etq in PROHIBIDO:
                for mt in re.finditer(rx, todo.replace(PIE, ""), flags=re.I):
                    frag = todo[max(0, mt.start() - 15):mt.end() + 15].replace("\n", " ")
                    if etq.startswith("código") and ("github.com" in frag or "ipynb" in frag):
                        continue
                    errores.append(f"{nombre} d{i}: {etq} -> {frag!r}")
            for d in desbordes(sl):
                avisos.append(f"{nombre} d{i}: posible desborde {d}")
            if meta["tipo"] == "practica":
                for arch in re.findall(r"blob/main/(\S+\.ipynb)", t):
                    if not (REPO / arch).exists():
                        errores.append(f"{nombre}: liga a notebook inexistente {arch}")
            if meta["tipo"] == "formula":
                tt = [sh.text_frame.text for sh in sl.shapes if sh.has_text_frame]
                titulo, ftxt = tt[1], tt[tt.index("FÓRMULA") + 1]
                formulas.append((nombre, i, titulo, ftxt))
            for term in meta["define"]:
                definidos.setdefault(term, (orden, nombre, i))
            if not meta["anuncio"]:
                for term, rx in TERMINOS.items():
                    if term not in vistos and re.search(rx, todo, flags=re.I):
                        vistos[term] = (orden, nombre, i)
        resumen.append((nombre, len(slides), sin_notas))
    prec = []
    for term, (o, n, i) in vistos.items():
        if term not in definidos:
            prec.append(f"{term}: usado en {n} d{i} y nunca definido en una guía")
        elif definidos[term][0] > o:
            prec.append(f"{term}: usado en {n} d{i} antes de su definición en {definidos[term][1]} d{definidos[term][2]}")
    print("| Guía | Diapositivas | Sin notas |\n|---|---|---|")
    for n, s, sn in resumen:
        print(f"| {n} | {s} | {sn} |")
    print("Total:", sum(s for _, s, _ in resumen))
    print("\nFÓRMULAS:")
    for n, i, t, f in formulas:
        print(f"  {n} d{i} · {t} · {f}")
    print(f"\nERRORES: {len(errores)}")
    for e in errores:
        print("  ·", e)
    print(f"AVISOS: {len(avisos)}")
    for a in avisos:
        print("  ·", a)
    print(f"PRECEDENCIA: {len(prec)}")
    for p in prec:
        print("  ·", p)


if __name__ == "__main__":
    main()
