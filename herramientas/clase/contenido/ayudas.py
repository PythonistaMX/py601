"""Constructores cortos de diapositivas (sin código en pantalla)."""

def co(letra, titulo, resena, nota):
    return ("cortinilla", letra, titulo, resena, nota)

def fl(titulo, items, pie, nota, res=()):
    return ("flujo", titulo, {"items": items, "resaltar": res}, pie, nota)

def ca(titulo, items, pie, nota, res=()):
    return ("capas", titulo, {"items": items, "resaltar": res}, pie, nota)

def dos(titulo, izq, der, pie, nota):
    return ("dos", titulo, {"izq": izq, "der": der}, pie, nota)

def cu(titulo, items, pie, nota, cols=None):
    return ("cuadricula", titulo, {"items": items, "cols": cols}, pie, nota)

def tb(titulo, filas, pie, nota):
    return ("tabla", titulo, {"filas": filas}, pie, nota)

def li(titulo, items, pie, nota, marca=None):
    return ("linea", titulo, {"items": items, "marca": marca}, pie, nota)

def ba(titulo, cats, series, pie, nota):
    return ("barras", titulo, {"cats": cats, "series": series}, pie, nota)

def pr(nb, pasos, nota):
    return ("practica", "Ahora pasamos al notebook " + nb[:2], {"notebook": nb, "pasos": pasos}, "", nota)


def ar(titulo, pie, nota):
    return ("arquitectura", titulo, {}, pie, nota)
