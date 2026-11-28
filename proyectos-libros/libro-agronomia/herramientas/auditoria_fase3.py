"""auditoria_fase3.py - Fase 3 del libro de agronomia.

Uso:  python3 -I herramientas/auditoria_fase3.py [directorio_del_libro]

1. Inventaria las marcas [VERIFICAR EN FUENTE: ...] de capitulos/cap-*.md (archivo y linea).
2. Extrae las erratas documentadas: subsecciones cuyo titulo contiene "Erratas" y parrafos
   que empiezan por "**Errata", "**Erratas" u "**Otra errata", fuera de bloques de codigo.
3. Comprueba que los delimitadores $$ esten balanceados y que no queden $ sueltos por linea.
4. Escribe apendice-erratas.md e imprime un resumen.
"""
import glob
import os
import re
import sys

LIBRO = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPS = sorted(glob.glob(os.path.join(LIBRO, "capitulos", "cap-*.md")))
MARCA = re.compile(r"\[VERIFICAR EN FUENTE:([^\]]*)\]")
MENCION = re.compile(r"\[VERIFICAR EN FUENTE\]")
TITULO_ERRATA = re.compile(r"^(#{3,4})\s+(\d+\.\d+\.\d+\s+)?Erratas", re.I)
PARRAFO_ERRATA = re.compile(r"^\*\*(Errata|Erratas|Otra errata)", re.I)


def lineas_sin_codigo(texto):
    """Devuelve (numero, linea, en_codigo) para cada linea."""
    en_codigo = False
    for n, l in enumerate(texto.split("\n"), 1):
        if l.startswith("```"):
            en_codigo = not en_codigo
            yield n, l, True
            continue
        yield n, l, en_codigo


def inventario_marcas():
    filas = []
    for f in CAPS:
        for n, l, cod in lineas_sin_codigo(open(f, encoding="utf-8").read()):
            if cod:
                continue
            for m in MARCA.finditer(l):
                filas.append((os.path.basename(f), n, m.group(1).strip()))
    return filas


def inventario_menciones():
    """Marcas sin descripcion: el texto habla de la marca, no deja un dato pendiente."""
    filas = []
    for f in CAPS:
        for n, l, cod in lineas_sin_codigo(open(f, encoding="utf-8").read()):
            if not cod and MENCION.search(l):
                filas.append((os.path.basename(f), n))
    return filas


def erratas_de(f):
    texto = open(f, encoding="utf-8").read()
    lineas = list(lineas_sin_codigo(texto))
    bloques, i = [], 0
    while i < len(lineas):
        n, l, cod = lineas[i]
        m = TITULO_ERRATA.match(l) if not cod else None
        if m:
            nivel, cuerpo, j = len(m.group(1)), [], i + 1
            while j < len(lineas):
                nj, lj, cj = lineas[j]
                if not cj and (lj.strip() == "---" or re.match(r"^#{1,%d}\s" % nivel, lj)):
                    break
                cuerpo.append(lj)
                j += 1
            bloques.append((n, l.lstrip("#").strip(), "\n".join(cuerpo).strip()))
            i = j
            continue
        if not cod and PARRAFO_ERRATA.match(l):
            cuerpo, j = [l], i + 1
            while j < len(lineas) and lineas[j][1].strip() and not lineas[j][2]:
                cuerpo.append(lineas[j][1])
                j += 1
            # incluye una lista inmediatamente posterior (p. ej., "Erratas ...:" seguido de viñetas)
            if j + 1 < len(lineas) and re.match(r"^\s*(\d+\.|[-*])\s", lineas[j + 1][1]):
                j += 1
                while j < len(lineas) and (lineas[j][1].strip() == "" or re.match(r"^\s+|\s*(\d+\.|[-*])\s", lineas[j][1])) \
                        and not lineas[j][2]:
                    if lineas[j][1].strip() == "" and j + 1 < len(lineas) and not re.match(r"^\s*(\d+\.|[-*])\s|^\s+", lineas[j + 1][1]):
                        break
                    cuerpo.append(lineas[j][1])
                    j += 1
            bloques.append((n, "Errata señalada en el texto", "\n".join(cuerpo).strip()))
            i = j
            continue
        i += 1
    return bloques


def balance_latex(f):
    """Cuenta delimitadores $$ fuera de codigo y lineas con un numero impar de $ sueltos."""
    dobles, impares, abierto = 0, [], False
    for n, l, cod in lineas_sin_codigo(open(f, encoding="utf-8").read()):
        if cod:
            continue
        k = l.count("$$")
        dobles += k
        if k % 2:
            abierto = not abierto
        if abierto or k:
            continue
        simples = len(re.findall(r"(?<!\\)\$", l))
        if simples % 2:
            impares.append(n)
    return dobles, dobles % 2 == 0, impares


def titulo(f):
    return open(f, encoding="utf-8").readline().lstrip("# ").strip()


def main():
    marcas = inventario_marcas()
    salida = [
        "# Apéndice — Erratas de las fuentes y marcas pendientes de verificación",
        "",
        "**Agronomía Cuantitativa — Ingeniería del Agua, Física de Suelos y Calibración de Sensado en Campo y Contenedores**",
        "",
        "Este apéndice se genera con `herramientas/auditoria_fase3.py` a partir de los capítulos 1 a 15. "
        "Reúne, sin reescribirlas, las erratas e inconsistencias de fuentes primarias detectadas al validar "
        "cada capítulo con Python, y el inventario de marcas `[VERIFICAR EN FUENTE]` que siguen abiertas. "
        "Para corregir una errata o cerrar una marca, edite el capítulo y vuelva a ejecutar el script.",
        "",
        "## A.1 Marcas `[VERIFICAR EN FUENTE]` pendientes",
        "",
        f"Total: **{len(marcas)}** marcas en {len({m[0] for m in marcas})} capítulos.",
        "",
        "| Archivo | Línea | Qué falta verificar |",
        "|---|---|---|",
    ]
    for a, n, t in marcas:
        salida.append(f"| `{a}` | {n} | {t.replace('|', '/')} |")
    menciones = inventario_menciones()
    if menciones:
        salida += ["", "Menciones de la marca sin dato pendiente (remiten a marcas de la tabla anterior): "
                   + "; ".join(f"`{a}`, línea {n}" for a, n in menciones) + "."]
    salida += ["", "## A.2 Compendio de erratas por capítulo", ""]
    total = 0
    for f in CAPS:
        bloques = erratas_de(f)
        if not bloques:
            continue
        salida += [f"### {titulo(f)}", ""]
        for n, t, cuerpo in bloques:
            total += 1
            salida += [f"**{t}** (`{os.path.basename(f)}`, línea {n})", "", cuerpo, ""]
    salida += ["## A.3 Comprobación de delimitadores LaTeX", "",
               "| Archivo | Delimitadores `$$` | Balanceados | Líneas con `$` impar |", "|---|---|---|---|"]
    for f in CAPS:
        d, ok, imp = balance_latex(f)
        salida.append(f"| `{os.path.basename(f)}` | {d} | {'sí' if ok else 'NO'} | {', '.join(map(str, imp)) or '—'} |")
    open(os.path.join(LIBRO, "apendice-erratas.md"), "w", encoding="utf-8").write("\n".join(salida) + "\n")
    print(f"marcas VERIFICAR: {len(marcas)}")
    for a, n, t in marcas:
        print(f"  {a}:{n}  {t[:90]}")
    print(f"menciones sin dato: {inventario_menciones()}")
    print(f"bloques de erratas: {total}")
    for f in CAPS:
        d, ok, imp = balance_latex(f)
        print(f"  {os.path.basename(f)}: $$={d} balanceado={ok} lineas_$_impar={imp}")


if __name__ == "__main__":
    main()
