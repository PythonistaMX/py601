"""Autoverificación de las presentaciones de py601. Solo lectura. Uso: python herramientas/clase/autoverificacion.py"""
import glob, json, re, sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt

RAIZ = Path(__file__).resolve().parent.parent.parent  # raíz del repositorio
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v3"
PRES = sorted((RAIZ / "presentaciones" / "clase").glob(f"py601_bloque*_{VERSION}.pptx"))
REPO = RAIZ
PIE = "© Pythonista® 2017-2027"
AUTOR = "Jose Luis Chiquete <josech@gmail.com>"
MESES = r"(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)"
FECHA = re.compile(rf"\b\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}\b|\b\d{{4}}-\d{{2}}-\d{{2}}\b|\b\d{{1,2}} de {MESES}\b|{MESES} (de )?\d{{4}}|\b20[12]\d\b", re.I)
CODIGO = re.compile(r"\w+\([^)]*\)|\bspark\.\w+|\bSELECT\b.+\bFROM\b|\bimport \w+|\bdf\.\w+|=\s*\w+|\bdef \w+", re.I)
FORMULA = re.compile(r"[=×÷∑√²]|\b\d+\s*[+*/]\s*\d+\b|\b\d+\s+[-]\s+\d+\b")


def textos(prs):
    """(texto_visible, notas, fuentes_mono, n_imagenes) por diapositiva."""
    out = []
    for sl in prs.slides:
        vis, mono, imgs = [], 0, 0
        for sh in sl.shapes:
            if sh.shape_type is not None and sh.shape_type.name == "PICTURE":
                imgs += 1
            if sh.has_text_frame:
                vis.append(sh.text_frame.text)
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.name and "Mono" in r.font.name:
                            mono += 1
            if getattr(sh, "has_table", False) and sh.has_table:
                for fila in sh.table.rows:
                    for c in fila.cells:
                        vis.append(c.text)
        notas = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
        out.append(("\n".join(vis), notas, mono, imgs))
    return out


def main():
    err, avisos = [], []
    filas = []
    total = 0
    for f in PRES:
        prs = Presentation(str(f))
        n = len(prs.slides)
        total += n
        t = textos(prs)
        bloque = int(re.search(r"bloque(\d+)", f.name).group(1))
        sin_notas = [i for i, x in enumerate(t, 1) if len(x[1].strip()) < 20]
        sin_pie = [i for i, x in enumerate(t, 1) if PIE not in x[0]]
        pie_nombre = f.name.startswith("py601_bloque") and f.name.endswith(f"_{VERSION}.pptx")
        autor_ok = prs.core_properties.author == AUTOR
        # reglas de contenido
        final = set(range(n - 3, n + 1)) if bloque == 10 else set()   # 3 del puente + cierre
        malas = []
        for i, (vis, notas, mono, imgs) in enumerate(t, 1):
            todo = vis + "\n" + notas
            if re.search(r"sesi[óo]n(es)?", todo, re.I) and re.search(r"sesión|sesiones", todo, re.I):
                malas.append((i, "sesión"))
            if re.search(r"sesion", todo.replace("spark_curso", "").replace("crear_spark", ""), re.I):
                avisos.append(f"{f.name} d{i}: 'sesion' sin tilde fuera de nombres de código")
            if re.search(r"pythonista\.io", todo, re.I):
                malas.append((i, "dominio del sitio"))
            if re.search(r"fintec", todo, re.I):
                malas.append((i, "FintecU"))
            if i not in final and re.search(r"\bdelta\b", todo, re.I):
                malas.append((i, "Delta fuera del puente"))
            if i not in final and re.search(r"unity\s+catalog", todo, re.I):
                malas.append((i, "Unity Catalog fuera del puente"))
            # fechas: se ignora el pie de página
            sin_pie_txt = vis.replace(PIE, "")
            m = FECHA.search(sin_pie_txt + "\n" + notas)
            if m:
                malas.append((i, f"fecha: {m.group(0)}"))
            if mono:
                malas.append((i, "fuente monoespaciada (código)"))
            if imgs > (1 if i == 1 else 0):
                malas.append((i, "imagen distinta del logo de portada"))
            if FORMULA.search(vis.replace(PIE, "").replace("2017-2027", "")):
                malas.append((i, "posible fórmula: " + FORMULA.search(vis.replace(PIE, "").replace('2017-2027', '')).group(0)))
            if CODIGO.search(vis.replace(PIE, "")):
                avisos.append(f"{f.name} d{i}: posible código en pantalla -> {CODIGO.search(vis.replace(PIE, '')).group(0)!r}")
        pr_idx = [i for i, x in enumerate(t, 1) if x[1].rstrip().endswith(".") and "Ahora pasamos al notebook" in x[1]]
        filas.append((f.name, bloque, n, len(sin_notas), len(sin_pie), pie_nombre, autor_ok, len(malas), len(pr_idx)))
        if sin_notas: err.append(f"{f.name}: sin notas en {sin_notas}")
        if sin_pie: err.append(f"{f.name}: sin pie en {sin_pie}")
        if not autor_ok: err.append(f"{f.name}: autor {prs.core_properties.author!r}")
        for i, m in malas: err.append(f"{f.name} d{i}: {m}")
    print("| Deck | Bloque | Diapositivas | Sin notas | Sin pie | Nombre versión | Autor ok | Hallazgos de reglas | Diap. «pasamos al notebook» |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in filas:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print(f"\nDecks: {len(PRES)} · diapositivas: {total}")
    # cobertura de notebooks
    cubiertos = []
    for f in PRES:
        for x in textos(Presentation(str(f))):
            for m in re.finditer(r"Ahora pasamos al notebook (\d\d)", x[1]):
                cubiertos.append(m.group(1))
    esperados = [Path(p).name[:2] for p in sorted(glob.glob(str(REPO / "[0-9][0-9]_*.ipynb")))]
    print("Notebooks con diapositiva de paso:", sorted(set(cubiertos)) == esperados and "17/17" or (sorted(set(cubiertos)), esperados))
    dup = [c for c in set(cubiertos) if cubiertos.count(c) > 1]
    print("Notebooks anunciados más de una vez:", dup or "ninguno")
    print("\nERRORES:", len(err))
    for e in err: print("  -", e)
    print("AVISOS:", len(avisos))
    for a in avisos: print("  ·", a)
    sys.exit(1 if err else 0)

main()
