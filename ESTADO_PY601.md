# Estado del trabajo py601

Rama `contenido/py331-cuadernos-2811` (base origin/main `6959d6a`). **Sin push**: la URL de push está en `DISABLED_NO_PUSH`. El repositorio todavía no se renombra.

## Dónde quedé

Bloques 05 a 10, 12, 13, 14 y el miniproyecto terminados. 12 (`12_sql_consultas_tipos_y_ansi.ipynb` y soluciones): `spark.sql()` y vistas temporales, `SELECT`/`WHERE`/`ORDER BY`/`LIMIT`/`OFFSET`, funciones, `GROUP BY`/`HAVING`, orden lógico de una consulta, `CASE`, tipos, `CAST` y modo ANSI (`TRY_CAST`, `try_divide`, `try_add`), arreglos y `LATERAL VIEW`, `TABLESAMPLE`; dos rondas en el devcontainer sin red, OK (soluciones con cwd `soluciones/`). El 11 no se toca. 10: correcciones de su revisión (tabla de a[i] y F.get, dropFields definido, §7.1 con collect_list, cache() definido con su causa real) aplicadas en un commit aparte; 10 y su solución ejecutados una ronda, OK. 12: correcciones de su revisión (CAST definido antes de su primer uso, motivo de la vista en TABLESAMPLE, DISTINCT y COUNT_IF definidos, §12–§13 en el objetivo y GROUP BY n explicado) aplicadas en un commit aparte; 12 y su solución ejecutados una ronda, OK. 13 (`13_joins_en_sql.ipynb` y soluciones): joins en SQL con las mismas tablas del 09 (INNER, LEFT/RIGHT/FULL, SEMI/ANTI, ON frente a WHERE, CROSS, varios joins con agregación, claves repetidas, pista `BROADCAST` con EXPLAIN, equivalencia con la API); dos rondas OK. 14 (`14_cte_valores_y_conjuntos.ipynb` y soluciones): `VALUES`, `WITH` (CTE encadenadas), `UNION [ALL]`, `INTERSECT`, `EXCEPT [ALL]`, `NUM_COLUMNS_MISMATCH`, precedencia de operadores de conjuntos y equivalentes de la API; dos rondas OK. Correcciones de su revisión (13: `spark.table` definido antes de usarse y subconsulta en `FROM` definida antes de su celda; 14: «una CTE se puede usar más de una vez» pasa a las CTE encadenadas) aplicadas en un commit aparte; 13 y 14 con soluciones ejecutados una ronda, OK. Miniproyecto (`17_miniproyecto_parquet_bronce_a_plata.ipynb` y soluciones): Parquet de bronce a plata sin Delta, con datos sintéticos generados en el cuaderno (dos lotes y un catálogo), seis reglas de calidad con cuarentena y motivo, deduplicación por lote más reciente con ventana, y once criterios de aceptación con `assert` en la solución (conteos y conciliación 163 = 138 + 14 + 11, motivos, esquema, sin duplicados, particiones, versión vigente, normalización, importe contrastado con un cálculo en Python e idempotencia); usa solo 01–14; dos rondas OK. **Numeración (aprobada por José Luis):** el miniproyecto es el 17 (`17_miniproyecto_parquet_bronce_a_plata.ipynb` y su solución); el 15 sigue siendo `15_tablas_y_bases_de_datos` y no se tocó `21_delta_registro_de_transacciones`. El cierre del 14 y la mención del 02 apuntan al 17. Correcciones de su revisión (la opción `partitionOverwriteMode` es de la SparkSession y cada función de escritura fija su modo; `F.upper` y el origen del recálculo de A10; filas esperadas del reto; cierre sin remitir a otros cuadernos) aplicadas en un commit aparte; 17 y su solución ejecutados una ronda, OK. Esperan revisión de Experto docente.

## Commits desde `9410b7e` (cherry-pick de la CI de soluciones/)

- `1c67c4e`: ajuste de 01–04 a py601 (título, recorrido, sin Delta ni Unity Catalog, definición de RDD en 03).
- `8a6158c`: correcciones de la revisión de B02 (sortBy muestrea, defaultMinPartitions, Py4J y traza, conjunción en 03).
- `8528bc0`: bloque 05 (cuaderno y soluciones). El commit de este archivo va encima (HEAD).

Las correcciones de B01 (`79e5951`) y las de B02 (`8a6158c`) ya están aplicadas.

## Ejecución

- Suite completa (14 cuadernos de la raíz y 6 soluciones), dos rondas OK tras el 06: 20/20 en cada una.
- 05 y su solución: una ronda OK tras la corrección.
- gitleaks sin hallazgos antes de cada commit.

## Qué falta

- Revisión de Experto docente del bloque 06.
- **Hecho:** este archivo se renombró de `ESTADO_PY701_2811.md` a `ESTADO_PY601_2811.md` (M3, aprobado por José Luis) y después a `ESTADO_PY601.md`, sin fecha en el nombre. No se renombra ningún otro archivo.
- Revisión de Experto docente del miniproyecto (17).
- No tocar 11 ni 15–29.
- El contenido que salió del 05 anterior (lectura/escritura, métodos, agregaciones, uniones) se guardó en `/workspace/cursos/py3xx/propuestas/_material_05_para_06_09/` y en el historial de git (`6959d6a`).
- Después: decks y presentación 00 de cada bloque, `INSTRUCTOR_GUIDE.md`, y el renombre del repositorio py331→py601 (con aprobación).

## Reglas

- Sin push, sin tags y sin renombrar nada más (el renombre del repositorio y de la rama requiere aprobación).
- Revisión de Experto docente por bloque; sus correcciones van en un commit aparte.
- Autor y committer: Jose Luis Chiquete <josech@gmail.com>.
- gitleaks antes de cada commit.
- Cada celda de código va precedida de «La siguiente celda…».
- Sin salidas guardadas.
- Ejercicios con solución en `soluciones/NN_*_soluciones.ipynb`.
- Las soluciones leen datos con `os.path.join(RAIZ, "data", ...)`.
- Ejecutar en el devcontainer sin red, dos rondas.
