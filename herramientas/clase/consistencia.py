"""Consistencia deck-notebook: cada identificador, cifra y nombre propio de un deck debe aparecer en sus notebooks.
Solo lectura. Uso: python herramientas/clase/consistencia.py"""
import glob, json, re, sys, unicodedata
from pathlib import Path
from pptx import Presentation

RAIZ = Path(__file__).resolve().parent.parent.parent  # raíz del repositorio
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v3"
REPO = RAIZ
MAPA = {1: ["01", "02"], 2: ["03", "04"], 3: ["05", "06"], 4: ["07"], 5: ["08", "09"], 6: ["10"], 7: ["11", "12"], 8: ["13", "14"],
        9: ["15", "16"], 10: ["17"]}


def norm(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def corpus(nums):
    out = []
    for n in nums:
        f = glob.glob(str(REPO / f"{n}_*.ipynb"))[0]
        for c in json.load(open(f))["cells"]:
            out.append("".join(c["source"]))
    return norm("\n".join(out))


def tokens(txt):
    ids = set(re.findall(r"\b[A-Za-z]+_[A-Za-z_0-9]+\b|\b[a-z]+[A-Z][A-Za-z]+\b|\b[A-Z]{4,}(?: [A-Z]{2,})?\b", txt))
    nums = set(re.findall(r"(?<![\w.])\d[\d ]*[.,]?\d*(?![\w])", txt))
    return ids, {n.strip() for n in nums if len(n.strip()) >= 2}


def main():
    pend = 0
    for f in sorted((RAIZ / "presentaciones" / "clase").glob(f"py601_bloque*_{VERSION}.pptx")):
        b = int(re.search(r"bloque(\d+)", f.name).group(1))
        c = corpus(MAPA[b])
        prs = Presentation(str(f))
        faltan = []
        for i, sl in enumerate(prs.slides, 1):
            vis = []
            for sh in sl.shapes:
                if sh.has_text_frame:
                    vis.append(sh.text_frame.text)
                if getattr(sh, "has_table", False) and sh.has_table:
                    vis += [cell.text for row in sh.table.rows for cell in row.cells]
            vis = [v for v in vis if not re.fullmatch(r"\s*\d+\s*", v)]  # número de diapositiva
            txt = "\n".join(vis).replace("© Pythonista® 2017-2027", "")
            txt = re.sub(r"(?i)\b(notebooks?|bloques?|py)\s*\d+( y \d+| a \d+)?", " ", txt)  # referencias cruzadas
            txt = re.sub(r"(?m)^\d\d (?=[A-ZÁÉÍÓÚ])", "", txt)  # lista de notebooks de la portada
            txt = re.sub(r"(?m)^\d\. ", "", txt)
            txt = re.sub(r"(?i)\bpart-0+\d?,?", "part-NNNNN", txt)
            ids, nums = tokens(txt)
            for t in sorted(ids):
                if norm(t) not in c and i not in ():
                    faltan.append((i, t))
            for n in sorted(nums):
                nn = norm(n)
                if nn in c or nn.replace(" ", "") in c.replace(" ", ""):
                    continue
                faltan.append((i, "cifra " + n))
        # excepciones conocidas: número de bloque, notebooks, tiempos, referencias a bloques
        print(f"{f.name}: {len(faltan)} tokens sin respaldo literal")
        for i, t in faltan:
            print(f"   d{i}: {t}")
        pend += len(faltan)
    print("Total sin respaldo literal:", pend)

main()
