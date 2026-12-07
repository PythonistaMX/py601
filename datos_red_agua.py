"""Datos ficticios de una red de agua para los cuadernos del curso.

Todos los datos salen de reglas fijas, sin azar: cada llamada devuelve
exactamente las mismas filas. Así las cifras que citan los cuadernos y
las presentaciones se pueden reproducir en cualquier equipo.

La red tiene medidores repartidos en sectores. Cada medidor cuenta
pulsos y cada pulso equivale a un número fijo de litros (su factor).
Una lectura registra el volumen medido en un sector y una fecha.

Funciones por cuaderno:

* 05: ``lecturas_contrato()``, ``lecturas_presion()`` y ``catalogo_medidores()``.
* 06: ``lecturas_por_sector()``.
* 07: ``csv_registros_crudos()`` y ``catalogo_crudo()``.
* 17: ``MEDIDORES``, ``ESTADOS``, ``DEFECTOS`` y ``registro()``.
"""

from datetime import date, datetime, time, timedelta
from decimal import Decimal

SECTORES = ("Norte", "Sur", "Centro")
USOS = ("hogar", "comercio", "riego")
ESTADOS = ("validado", "estimado", "anulado")
FECHA_INICIAL = date(2026, 3, 1)
CENTAVOS = Decimal("0.01")


def _monto(entero, centesimos):
    """Devuelve un Decimal exacto con dos decimales."""
    return (Decimal(entero) + Decimal(centesimos) / 100).quantize(CENTAVOS)


# --- Cuaderno 05: tipos de datos y esquemas. ---------------------------------

def lecturas_contrato(n=4):
    """Lecturas tipadas: (id_lectura, sector, volumen, fecha, revisada, registrada_en).

    * sector: se reparte en orden entre los SECTORES.
    * volumen: metros cúbicos con dos decimales.
    * revisada: vacía (None) en cada tercera lectura; si no, alterna True y False.
    * registrada_en: la fecha de la lectura a una hora que avanza con el número.
    """
    filas = []
    for i in range(1, n + 1):
        fecha = FECHA_INICIAL + timedelta(days=(i - 1) // 2)
        revisada = None if i % 3 == 0 else i % 2 == 1
        registrada_en = datetime.combine(fecha, time(7 + i, (i * 15) % 60))
        filas.append((
            i,
            SECTORES[(i - 1) % len(SECTORES)],
            _monto((i * 47) % 200 + 30, (i * 25) % 100),
            fecha,
            revisada,
            registrada_en,
        ))
    return filas


def lecturas_presion():
    """Lecturas de presión: (id_sensor, sector, presion, medido_en).

    Dos sensores con dos mediciones cada uno, una por hora. La tercera
    medición viene vacía (None): el sensor no respondió.
    """
    sensores = ((101, "Norte"), (205, "Sur"))
    filas = []
    for k in range(4):
        id_sensor, sector = sensores[k // 2]
        presion = None if k == 2 else round(2.0 + 0.3 * k, 1)
        medido_en = datetime.combine(FECHA_INICIAL, time(8 + k % 2))
        filas.append((id_sensor, sector, presion, medido_en))
    return filas


def catalogo_medidores(n=3):
    """Catálogo tipado: (codigo, ubicacion, instalados, factor).

    * codigo: M-100, M-200, ...
    * instalados: cantidad de medidores instalados (entero).
    * factor: litros por pulso, con dos decimales.
    """
    return [
        (
            f"M-{100 * k}",
            SECTORES[(k - 1) % len(SECTORES)],
            (k * 130) % 260,
            _monto(0, 50 * k),
        )
        for k in range(1, n + 1)
    ]


# --- Cuaderno 06: lectura y escritura de archivos. ---------------------------

def lecturas_por_sector(desde=1, n=8, sector=None):
    """Lecturas: (id_lectura, sector, uso, volumen, fecha).

    * sector: se reparte en orden entre los SECTORES, salvo que se indique uno.
    * uso: cambia cada dos lecturas entre los USOS, para mezclar combinaciones.
    * fecha: una lectura por semana desde FECHA_INICIAL.
    """
    filas = []
    for i in range(desde, desde + n):
        filas.append((
            i,
            sector or SECTORES[(i - 1) % len(SECTORES)],
            USOS[(i // 2) % len(USOS)],
            _monto((i * 53) % 150 + 20, (i * 25) % 100),
            FECHA_INICIAL + timedelta(days=7 * (i - 1)),
        ))
    return filas


# --- Cuaderno 07: calidad de datos. ------------------------------------------

COLUMNAS_CRUDAS = ("id_registro", "sector", "pulsos", "factor", "estado", "fecha")

# Defectos del archivo crudo del cuaderno 07, por número de registro.
DEFECTOS_CRUDOS = {
    2: {"sector": " Sur "},          # espacios sobrantes (se corrigen)
    3: {"pulsos": ""},               # pulsos ausentes
    4: {"pulsos": "-1"},             # pulsos negativos
    5: {"factor": "abc"},            # factor que no es número
    6: {"estado": "VALIDADO"},       # mayúsculas (se corrigen)
    7: {"estado": "desconocido"},    # estado fuera de la lista
    8: {"fecha": "2026-13-45"},      # fecha imposible
    9: {"sector": ""},               # sector vacío
}


def _registro_crudo(i):
    """Registro i del archivo crudo como lista de textos, sin defectos."""
    return [
        str(i),
        SECTORES[(i - 1) % len(SECTORES)],
        str(i % 4 + 1),
        str(_monto(0, 250 * (i % 5 + 1))),
        ESTADOS[(i - 1) % len(ESTADOS)],
        (FECHA_INICIAL + timedelta(days=(i - 1) // 2)).isoformat(),
    ]


def csv_registros_crudos(n=10):
    """Texto CSV con n registros crudos, sus defectos y dos duplicados.

    * pulsos: i % 4 + 1. factor: litros por pulso, 2.50 × (i % 5 + 1).
    * Se aplican los DEFECTOS_CRUDOS.
    * El registro 8 llega dos veces seguidas y el 1 se repite al final.
    """
    filas = []
    for i in range(1, n + 1):
        fila = _registro_crudo(i)
        for columna, valor in DEFECTOS_CRUDOS.get(i, {}).items():
            fila[COLUMNAS_CRUDAS.index(columna)] = valor
        filas.append(",".join(fila))
        if i == 8:
            filas.append(",".join(fila))
    filas.append(filas[0])
    return "\n".join([",".join(COLUMNAS_CRUDAS)] + filas) + "\n"


def catalogo_crudo(n=4):
    """Catálogo como texto: (codigo, ubicacion, instalados, factor), con defectos.

    Parte de catalogo_medidores(n); el segundo medidor trae instalados
    negativos, el tercero no trae ubicación, el cuarto trae instalados
    que no son número y el primero se repite al final.
    """
    filas = [[str(valor) for valor in fila] for fila in catalogo_medidores(n)]
    filas[1][2] = "-5"
    filas[2][1] = ""
    filas[3][2] = "x"
    filas.append(list(filas[0]))
    return [tuple(fila) for fila in filas]


# --- Cuaderno 17: miniproyecto de bronce a plata. ----------------------------

# (id_medidor, ubicacion, tipo, factor en litros por pulso)
MEDIDORES = [
    ("M01", "Norte", "residencial", "10.00"),
    ("M02", "Sur", "residencial", "2.50"),
    ("M03", "Centro", "residencial", "5.00"),
    ("M04", "Norte", "comercial", "50.00"),
    ("M05", "Sur", "comercial", "20.00"),
    ("M06", "Centro", "comercial", "12.50"),
]
COLUMNAS_REGISTRO = ["id_registro", "id_sector", "id_medidor", "pulsos", "fecha", "estado"]

# Registros con un defecto (van a cuarentena) o con texto por normalizar (siguen siendo válidos).
DEFECTOS = {
    7: {"pulsos": ""},
    15: {"pulsos": "-1"},
    22: {"fecha": "2026-13-45"},
    33: {"pulsos": "dos"},
    41: {"estado": "desconocido"},
    58: {"id_medidor": "M99"},
    64: {"id_sector": ""},
    107: {"pulsos": "0"},
    118: {"id_sector": ""},
    126: {"fecha": "2026-02-30"},
    130: {"id_medidor": "M99"},
    141: {"estado": "desconocido"},
    12: {"estado": "ESTIMADO"},
    45: {"id_sector": " S016 "},
    52: {"id_medidor": "m05"},
    110: {"estado": " Validado "},
}


def registro(i, cambios=None):
    """Devuelve el registro número i como diccionario de textos.

    * id_sector: S001 a S025, con paso 7.
    * id_medidor: MEDIDORES[i % 6].
    * pulsos: i % 5 + 1.
    * fecha: 20 registros por día desde FECHA_INICIAL.
    * estado: ESTADOS[(i // 3) % 3].
    """
    fila = {
        "id_registro": str(i),
        "id_sector": f"S{(i * 7) % 25 + 1:03d}",
        "id_medidor": MEDIDORES[i % 6][0],
        "pulsos": str(i % 5 + 1),
        "fecha": (FECHA_INICIAL + timedelta(days=(i - 1) // 20)).isoformat(),
        "estado": ESTADOS[(i // 3) % 3],
    }
    fila.update(cambios or {})
    return fila
