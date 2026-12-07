#!/usr/bin/env python3
"""Ejecuta con nbclient los cuadernos de lección de la raíz y de
soluciones/ (no legado/).

Etiquetas de celda:
  raises-exception  error didáctico esperado; después de ejecutar se
                    comprueba que la celda sí haya producido un error.
  skip-execution    la celda no se ejecuta.
  requiere-red      la celda no se ejecuta nunca en la CI (sin red externa).

Cada cuaderno se ejecuta con un kernel nuevo y en un directorio temporal
propio (con enlaces a data/, img/, scripts/ y los módulos de la raíz), para
que spark-warehouse y metastore_db de un cuaderno no afecten a otro ni
ensucien el repositorio. El repositorio no se modifica.

El directorio de trabajo es el que usaría el estudiante al abrir el
cuaderno: la raíz para las lecciones y soluciones/ para las versiones con
soluciones, de modo que import spark_curso, data/ e img/ se resuelvan
igual (los de soluciones/ buscan spark_curso.py en . o .. y enlazan el
logo con ../img/). Falla (código 1) si falla cualquier cuaderno.

Uso:
  python .github/scripts/ejecutar_cuadernos.py            # ejecuta todo
  python .github/scripts/ejecutar_cuadernos.py archivo.ipynb ...

Variables: CELDA_TIMEOUT (s, 180), CUADERNO_TIMEOUT (s, 900),
GITHUB_STEP_SUMMARY.
"""

from __future__ import annotations

import glob
import os
import re
import signal
import sys
import tempfile
import time
from dataclasses import dataclass, field

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError, CellTimeoutError

CELDA_TIMEOUT = int(os.environ.get("CELDA_TIMEOUT", "180"))
CUADERNO_TIMEOUT = int(os.environ.get("CUADERNO_TIMEOUT", "900"))
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
CAUSA_PYTHON = re.compile(r"^(?:[\w.]+\.)?\w*(?:Error|Exception): .+")


class TiempoAgotado(Exception):
    """Se superó el tiempo total permitido para un cuaderno."""


@dataclass
class Resultado:
    ruta: str
    estado: str = "OK"
    celdas: int = 0
    omitidas_red: int = 0
    omitidas_otras: int = 0
    segundos: float = 0.0
    error: str = ""
    fallas: list[str] = field(default_factory=list)


def _cuadernos(patron: str) -> list[str]:
    return [
        p
        for p in sorted(glob.glob(patron))
        if "Copy" not in os.path.basename(p)
    ]


def listar_lecciones() -> list[str]:
    """Lecciones de la raíz y, si existen, las versiones en soluciones/."""
    return _cuadernos("[0-9][0-9]_*.ipynb") + _cuadernos(
        os.path.join("soluciones", "[0-9][0-9]_*_soluciones.ipynb")
    )


def etiquetas(cell) -> list[str]:
    return list((cell.metadata or {}).get("tags") or [])


def una_linea(texto: str, limite: int = 160) -> str:
    texto = ANSI.sub("", texto or "")
    primera = next((ln.strip() for ln in texto.splitlines() if ln.strip()), "")
    primera = primera.replace("|", "/").replace("`", "'")
    return primera[: limite - 1] + "…" if len(primera) > limite else primera


def causa(ename: str, evalue: str) -> str:
    """Una línea útil; en Py4JJavaError busca la excepción de Python de fondo."""
    if ename == "Py4JJavaError":
        for linea in ANSI.sub("", evalue or "").splitlines()[1:]:
            if CAUSA_PYTHON.match(linea.strip()):
                return f"{ename} ← {linea.strip()}"
    detalle = next((ln.strip() for ln in ANSI.sub("", evalue or "").splitlines() if ln.strip()), "")
    return f"{ename}: {detalle}"


def preparar_omisiones(nb, res: Resultado) -> None:
    """Añade en memoria skip-execution a las celdas que no deben correr."""
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        res.celdas += 1
        tags = etiquetas(cell)
        if "requiere-red" in tags:
            omitir, res.omitidas_red = True, res.omitidas_red + 1
        elif "skip-execution" in tags:
            omitir, res.omitidas_otras = True, res.omitidas_otras + 1
        else:
            omitir = False
        if omitir and "skip-execution" not in tags:
            cell.metadata["tags"] = tags + ["skip-execution"]
        if not omitir and "skip-execution" in tags:
            cell.metadata["tags"] = [t for t in tags if t != "skip-execution"]


def errores_sin_etiqueta(nb) -> list[int]:
    return [
        i
        for i, c in enumerate(nb.cells)
        if c.cell_type == "code"
        and "raises-exception" not in etiquetas(c)
        and any(o.get("output_type") == "error" for o in c.get("outputs") or [])
    ]


def comprobar_errores_esperados(ruta: str, nb) -> list[str]:
    fallas = []
    for i, cell in enumerate(nb.cells):
        if cell.cell_type != "code":
            continue
        tags = etiquetas(cell)
        if "raises-exception" not in tags or "skip-execution" in tags:
            continue
        if not any(o.get("output_type") == "error" for o in cell.get("outputs") or []):
            fallas.append(f"{ruta} celda {i}: tiene raises-exception pero no produjo error")
    return fallas


NO_ENLAZAR = {".git", ".github", "legado", "soluciones", "ejercicios", "spark-warehouse", "metastore_db"}


def enlazar_raiz(raiz: str, tmp: str) -> None:
    """Enlaza en tmp lo que los cuadernos usan por ruta relativa (data/, img/,
    scripts/, módulos .py de la raíz, etc.), salvo los cuadernos, .git y legado/.
    Así `import spark_curso` y `data/...` funcionan como con cwd en la raíz,
    pero los archivos que Spark crea en el cwd (spark-warehouse, metastore_db)
    quedan en tmp."""
    for nombre in sorted(os.listdir(raiz)):
        if nombre in NO_ENLAZAR or nombre.endswith(".ipynb"):
            continue
        os.symlink(os.path.join(raiz, nombre), os.path.join(tmp, nombre))


def directorio_trabajo(ruta: str, tmp: str) -> str:
    """cwd que usaría el estudiante al abrir el cuaderno.

    En la raíz, tmp (réplica de la raíz). En soluciones/, tmp/soluciones,
    para que ../data, ../img y la búsqueda de spark_curso.py en . o ..
    resuelvan igual que al trabajar desde esa carpeta. No se enlaza la
    carpeta real, para que spark-warehouse no se escriba en el repositorio.
    """
    padre = os.path.dirname(os.path.normpath(ruta))
    if padre in ("", "."):
        return tmp
    destino = os.path.join(tmp, padre)
    os.makedirs(destino, exist_ok=True)
    return destino


def _alarma(_signum, _frame):
    raise TiempoAgotado(f"superó {CUADERNO_TIMEOUT} s en total")


def ejecutar(ruta: str) -> Resultado:
    res = Resultado(ruta=ruta)
    nb = nbformat.read(ruta, as_version=4)
    preparar_omisiones(nb, res)
    raiz = os.getcwd()
    inicio = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="nb-") as tmp:
        enlazar_raiz(raiz, tmp)
        cwd = directorio_trabajo(ruta, tmp)
        cliente = NotebookClient(
            nb,
            timeout=CELDA_TIMEOUT,
            kernel_name="python3",
            allow_errors=False,
            skip_cells_with_tag="skip-execution",
            resources={"metadata": {"path": cwd}},
        )
        signal.signal(signal.SIGALRM, _alarma)
        signal.alarm(CUADERNO_TIMEOUT)
        try:
            cliente.execute()
            res.fallas = comprobar_errores_esperados(ruta, nb)
            if res.fallas:
                res.estado = "FAIL"
                res.error = una_linea(res.fallas[0])
        except CellExecutionError as exc:
            idx = next(iter(errores_sin_etiqueta(nb)), None)
            donde = f"celda {idx}: " if idx is not None else ""
            res.estado = "FAIL"
            res.error = una_linea(donde + causa(exc.ename, exc.evalue), 200)
        except CellTimeoutError:
            res.estado = "FAIL"
            res.error = f"una celda superó {CELDA_TIMEOUT} s"
        except TiempoAgotado as exc:
            res.estado = "FAIL"
            res.error = str(exc)
        except Exception as exc:  # noqa: BLE001
            res.estado = "FAIL"
            res.error = una_linea(f"{type(exc).__name__}: {exc}")
        finally:
            signal.alarm(0)
    res.segundos = time.monotonic() - inicio
    return res


def escribir_resumen(resultados: list[Resultado]) -> None:
    lineas = [
        "### Ejecución de cuadernos",
        "",
        f"Timeout por celda: {CELDA_TIMEOUT} s · por cuaderno: {CUADERNO_TIMEOUT} s",
        "",
        "| Cuaderno | Estado | Celdas | Omitidas (red / otras) | Tiempo (s) | Error |",
        "| --- | :-: | --: | :-: | --: | --- |",
    ]
    for r in resultados:
        icono = "✅" if r.estado == "OK" else "❌"
        lineas.append(
            f"| `{r.ruta}` | {icono} {r.estado} | {r.celdas} | "
            f"{r.omitidas_red} / {r.omitidas_otras} | "
            f"{r.segundos:.1f} | {r.error} |"
        )
    ok = sum(1 for r in resultados if r.estado == "OK")
    lineas += ["", f"**{ok} de {len(resultados)} cuadernos sin error.**", ""]
    texto = "\n".join(lineas)
    print(texto)
    destino = os.environ.get("GITHUB_STEP_SUMMARY")
    if destino:
        with open(destino, "a", encoding="utf-8") as fh:
            fh.write(texto + "\n")


def main(argv: list[str]) -> int:
    pedidos = [a for a in argv if not a.startswith("--")]
    rutas = pedidos or listar_lecciones()
    if not rutas:
        print("[EJECUCIÓN] No hay cuadernos de lección en la raíz ni en soluciones/.", file=sys.stderr)
        return 1

    resultados: list[Resultado] = []
    for ruta in rutas:
        print(f"[EJECUCIÓN] {ruta} …", flush=True)
        r = ejecutar(ruta)
        marca = "OK" if r.estado == "OK" else "FAIL"
        print(f"[{marca}] {ruta} ({r.segundos:.1f} s) {r.error}", flush=True)
        resultados.append(r)

    escribir_resumen(resultados)
    fallidos = [r.ruta for r in resultados if r.estado != "OK"]
    if fallidos:
        print("\n[EJECUCIÓN] Fallaron:", *fallidos, sep="\n  - ", file=sys.stderr)
        return 1
    print(f"[EJECUCIÓN] Se ejecutaron {len(resultados)} cuadernos sin error.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
