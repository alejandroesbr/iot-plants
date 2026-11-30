"""auditoria_fase3.py - Fase 3 de libro-iot.

Uso:  python3 -I -W error herramientas/auditoria_fase3.py [directorio_del_libro]

1. Inventaria las marcas [VERIFICAR EN FUENTE|DATASHEET: ...] y las etiquetas [REF: ...] pendientes.
2. Extrae las erratas de fuentes documentadas en los capítulos (apartados titulados «Erratas...»,
   párrafos o viñetas que empiezan por «**Errata...» o «**Discrepancia...»/«**Inconsistencia...»).
3. Comprueba $$ balanceados, $ sueltos por línea, llaves y \\left/\\right en cada fórmula,
   etiquetas \\tag secuenciales y que cada «Ec. X.Y» y «Sección X.Y» citada exista.
4. Contrasta las definiciones «- $símbolo$ ...» de cada capítulo con la tabla congelada del
   índice maestro y lista los símbolos definidos en más de un capítulo (revisión de choques).
5. Escribe apendice-erratas.md y sale con código 1 si queda algún fallo estructural.
"""
import glob
import os
import re
import sys

LIBRO = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPS = sorted(glob.glob(os.path.join(LIBRO, "capitulos", "cap-*.md")))
MARCA = re.compile(r"\[VERIFICAR EN (FUENTE|DATASHEET):((?:[^\[\]]|\[[^\]]*\])*)\]")
REF = re.compile(r"\[REF:[^\]]*\]")
TITULO_ERRATA = re.compile(r"^(#{3,4})\s+(\d+\.\d+(\.\d+)?\s+)?.*\b(Erratas?|Discrepancias?|Inconsistencias?)\b", re.I)
PARRAFO_ERRATA = re.compile(r"^\s*(?:[-*]|\d+\.)?\s*\*\*[^*]{0,40}\b(Erratas?|Discrepancias?|Inconsistencias?|Contradicci[oó]n)\b", re.I)
MATES = re.compile(r"\$\$(.+?)\$\$|(?<![\\$])\$(?!\$)((?:\\.|[^$\\\n])+?)\$", re.S)


def leer(f):
    with open(f, encoding="utf-8") as h:
        return h.read()


def lineas(texto):
    """(numero, linea, en_codigo)."""
    en_codigo = False
    for n, l in enumerate(texto.split("\n"), 1):
        if l.lstrip().startswith("```"):
            en_codigo = not en_codigo
            yield n, l, True
            continue
        yield n, l, en_codigo


def prosa(texto):
    """Texto sin bloques de código ni código en línea (conserva el número de líneas)."""
    return "\n".join("" if c else re.sub(r"`[^`\n]*`", "`x`", l) for _, l, c in lineas(texto))


def titulo(f):
    return leer(f).split("\n", 1)[0].lstrip("# ").strip()


def erratas_de(texto):
    ls = list(lineas(texto))
    bloques, i = [], 0
    while i < len(ls):
        n, l, cod = ls[i]
        m = None if cod else TITULO_ERRATA.match(l)
        if m:
            nivel, cuerpo, j = len(m.group(1)), [], i + 1
            while j < len(ls) and not (not ls[j][2] and (ls[j][1].strip() == "---"
                                       or re.match(r"^#{1,%d}\s" % nivel, ls[j][1]))):
                cuerpo.append(ls[j][1])
                j += 1
            bloques.append((n, l.lstrip("#").strip(), "\n".join(cuerpo).strip()))
            i = j
            continue
        if not cod and PARRAFO_ERRATA.match(l):
            cuerpo, j = [l.strip()], i + 1
            while j < len(ls) and ls[j][1].strip() and not ls[j][2] \
                    and not re.match(r"^\s*([-*]|\d+\.)\s|^#|^\|", ls[j][1]):
                cuerpo.append(ls[j][1])
                j += 1
            primera = re.sub(r"^([-*]|\d+\.)\s+", "", cuerpo[0])
            bloques.append((n, "Nota señalada en el texto", "\n".join([primera] + cuerpo[1:])))
            i = j
            continue
        i += 1
    return bloques


def formulas(texto):
    p = prosa(texto)
    for m in MATES.finditer(p):
        yield p.count("\n", 0, m.start()) + 1, (m.group(1) or m.group(2))


def comprobar(f, etiquetas, secciones):
    texto = leer(f)
    p = prosa(texto)
    num = int(re.search(r"cap-(\d+)", f).group(1))
    fallos = []
    if p.count("$$") % 2:
        fallos.append("número impar de $$")
    sin_bloques = re.sub(r"\$\$.+?\$\$", lambda m: "\n" * m.group(0).count("\n"), p, flags=re.S)
    for n, l in enumerate(sin_bloques.split("\n"), 1):
        if len(re.findall(r"(?<!\\)\$", l)) % 2:
            fallos.append(f"l.{n}: $ sin pareja")
    for n, x in formulas(texto):
        y = re.sub(r"\\[{}]", "", x)
        if y.count("{") != y.count("}"):
            fallos.append(f"l.{n}: llaves desbalanceadas")
        if len(re.findall(r"\\left(?![a-z])", x)) != len(re.findall(r"\\right(?![a-z])", x)):
            fallos.append(f"l.{n}: \\left/\\right desbalanceados")
    tags = [int(b) for a, b in re.findall(r"\\tag\{(\d+)\.(\d+)\}", p) if int(a) == num]
    if tags != list(range(1, len(tags) + 1)):
        fallos.append(f"\\tag no secuenciales: {tags}")
    # referencias internas y cruzadas a ecuaciones y secciones
    for n, l in enumerate(p.split("\n"), 1):
        if re.search(r"\b(F\d\d)\b", l):
            l = re.sub(r"\*{0,2}F\d\d\*{0,2}[^;)\n]*", "", l)  # numeración propia de la fuente
        for m in re.finditer(r"\b(?:Ecs?\.|Ecuaci[oó]n(?:es)?)\s*\(?(\d+\.\d+)\)?", l):
            if m.group(1) not in etiquetas:
                fallos.append(f"l.{n}: ecuación citada inexistente {m.group(1)}")
        for m in re.finditer(r"\b(?:Secci[oó]n(?:es)?|§)\s*(\d+\.\d+(?:\.\d+)?)\s+del\s+Cap[ií]tulo", l):
            if m.group(1) not in secciones:
                fallos.append(f"l.{n}: sección citada inexistente {m.group(1)}")
    return fallos


def norma(s):
    s = re.sub(r"\\(text|mathrm|operatorname)\{([^}]*)\}", r"\2", s)
    return re.sub(r"[\s{}\\,]", "", s)


def simbolos_congelados():
    t = leer(os.path.join(LIBRO, "00-indice-maestro.md"))
    t = t[t.index("### Tabla congelada"):t.index("### Nomenclatura técnica")]
    d = {}
    for l in t.split("\n"):
        if l.startswith("| $"):
            c = [x.strip() for x in l.split("|")[1:-1]]
            for s in re.findall(r"\$([^$]+)\$", c[0]):
                d[norma(s)] = (s, c[1])
    return d


def definiciones():
    d = {}
    for f in CAPS:
        for n, l, cod in lineas(leer(f)):
            if cod:
                continue
            m = re.match(r"^\s*[-*]\s+\$([^$=<>]+)\$[^:;.]{0,60}?\b(es|son|representan?|denota|indica)\b\s*(.*)", l)
            if m:
                d.setdefault(norma(m.group(1)), []).append((os.path.basename(f), n, m.group(1), m.group(3)[:150]))
    return d


def main():
    etiquetas, secciones = set(), set()
    for f in CAPS:
        s = leer(f)
        etiquetas |= set(re.findall(r"\\tag\{(\d+\.\d+)\}", s))
        secciones |= set(re.findall(r"^#{2,4}\s+(\d+(?:\.\d+)+)", s, re.M))
    marcas, refs, errores = [], [], []
    for f in CAPS:
        for n, l, cod in lineas(leer(f)):
            for m in MARCA.finditer(l):
                marcas.append((os.path.basename(f), n, m.group(1), m.group(2).strip(), cod))
            refs += [(os.path.basename(f), n, r) for r in REF.findall(l)]
        errores += [(os.path.basename(f), e) for e in comprobar(f, etiquetas, secciones)]

    salida = [
        "# Apéndice — Erratas de las fuentes y marcas pendientes de verificación", "",
        "Este apéndice se genera con `herramientas/auditoria_fase3.py` a partir de los capítulos 1 a 15. "
        "Reúne, sin reescribirlas, las erratas y discrepancias de las fuentes primarias señaladas en los "
        "capítulos y el inventario de marcas de verificación abiertas. Para corregir una errata o cerrar "
        "una marca, edite el capítulo y vuelva a ejecutar el script.", "",
        "## A.1 Marcas de verificación pendientes", "",
        f"Total: **{len(marcas)}** apariciones en {len({m[0] for m in marcas})} capítulos.", "",
        "| Archivo | Línea | Tipo | Qué falta verificar |", "|---|---|---|---|",
    ]
    for a, n, tipo, t, cod in marcas:
        # identificadores largos como código, para que puedan partirse al compilar
        partes = re.split(r"(`[^`]*`|\$[^$]*\$)", t)
        t = "".join(x if i % 2 else re.sub(r"[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+(?:\(\))?|\w+\.py\b", r"`\g<0>`", x)
                    for i, x in enumerate(partes))
        salida.append(f"| `{a}` | {n} | {tipo.lower()}{' (en código)' if cod else ''} | {t.replace('|', '/')} |")
    salida += ["", "## A.2 Erratas y discrepancias por capítulo", ""]
    total = 0
    for f in CAPS:
        bl = erratas_de(leer(f))
        if not bl:
            continue
        salida += [f"### {titulo(f)}", ""]
        for n, t, cuerpo in bl:
            total += 1
            cuerpo = re.sub(r"^#{1,6}\s+(.*)$", r"**\1**", cuerpo, flags=re.M)
            cuerpo = re.sub(r"\\tag\{[^}]*\}", "", cuerpo)
            salida += [f"**{t}** (`{os.path.basename(f)}`, línea {n})", "", cuerpo, ""]
    with open(os.path.join(LIBRO, "apendice-erratas.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(salida).rstrip() + "\n")

    print(f"capítulos: {len(CAPS)}  ecuaciones etiquetadas: {len(etiquetas)}")
    print(f"marcas VERIFICAR: {len(marcas)}  bloques de erratas: {total}")
    print(f"etiquetas REF pendientes: {len(refs)}")
    for a, n, r in refs:
        print(f"  {a}:{n} {r}")
    print(f"fallos estructurales: {len(errores)}")
    for a, e in errores:
        print(f"  {a}: {e}")

    cong, defs = simbolos_congelados(), definiciones()
    print(f"\n== Definiciones de símbolos congelados (revisar que coincidan): {len(cong)} congelados")
    for k, v in sorted(defs.items()):
        if k in cong:
            print(f"* {cong[k][0]}  [índice: {cong[k][1][:110]}]")
            for a, n, _, t in v:
                print(f"    {a}:{n} {t[:110]}")
    print("\n== Símbolos no congelados definidos en más de un capítulo")
    for k, v in sorted(defs.items()):
        if k not in cong and len({x[0] for x in v}) > 1:
            print(f"* {v[0][2]}")
            for a, n, _, t in v:
                print(f"    {a}:{n} {t[:110]}")
    sys.exit(1 if errores or refs else 0)


if __name__ == "__main__":
    main()
