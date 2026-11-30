"""verificar_fuentes.py - Integridad de ./libro-iot/fuentes/ (Oleada 0).

Uso:  python3 -I herramientas/verificar_fuentes.py [directorio_fuentes]

Para cada PDF: firma %PDF, pdfinfo (páginas), pdftotext (palabras extraídas) y ausencia
de marcadores HTML en la cabecera. Para cada HTML: <title> presente, sin textos de
página de error o desafío anti-bot, y volumen mínimo de texto. Imprime una tabla
Markdown con tamaño, páginas/palabras y SHA-256 (12 primeros caracteres) para
congelar la versión de cada fuente. Sale con código 1 si alguna falla.
"""
import hashlib
import html
import os
import re
import subprocess
import sys

DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fuentes")
ERRORES_HTML = re.compile(r"404 Not Found|Access Denied|Just a moment|Attention Required|"
                          r"Forbidden|cf-browser-verification|Page not found", re.I)
MIN_PALABRAS_PDF_POR_PAG = 20   # un esquemático de 1 página extrae ~150 palabras
MIN_PALABRAS_HTML = 400


def leer(f, modo="rb", n=-1):
    with open(f, modo, **({} if "b" in modo else {"encoding": "utf-8", "errors": "replace"})) as h:
        return h.read(n)


def sha(f):
    return hashlib.sha256(leer(f)).hexdigest()[:12]


def pdf(f):
    cab = leer(f, n=1024)
    if not cab.startswith(b"%PDF"):
        return False, "sin firma %PDF", "—"
    if re.search(rb"<html|<!doctype", cab, re.I):
        return False, "cabecera HTML", "—"
    info = subprocess.run(["pdfinfo", f], capture_output=True, text=True)
    m = re.search(r"^Pages:\s+(\d+)", info.stdout, re.M)
    if info.returncode or not m:
        return False, "pdfinfo falla", "—"
    pags = int(m.group(1))
    txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
    pal = len(txt.split())
    ok = pal >= MIN_PALABRAS_PDF_POR_PAG * min(pags, 5)
    return ok, f"{pags} pp., {pal} palabras", txt


def htm(f):
    t = leer(f, "r")
    tit = re.search(r"<title>(.*?)</title>", t, re.S)
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    s = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)))
    pal = len(s.split())
    err = ERRORES_HTML.search(tit.group(1) if tit else s[:2000])
    ok = bool(tit) and not err and pal >= MIN_PALABRAS_HTML
    return ok, f"HTML, {pal} palabras", s


def main():
    fallos = 0
    print("| Archivo | Bytes | Contenido | SHA-256 (12) | Estado |")
    print("|---|---|---|---|---|")
    for n in sorted(os.listdir(DIR)):
        f = os.path.join(DIR, n)
        if not os.path.isfile(f):
            continue
        if n.lower().endswith(".pdf"):
            ok, desc, _ = pdf(f)
        elif n.lower().endswith((".html", ".htm")):
            ok, desc, _ = htm(f)
        else:
            ok, desc = False, "extensión no prevista"
        fallos += not ok
        print(f"| `{n}` | {os.path.getsize(f)} | {desc} | `{sha(f)}` | {'OK' if ok else 'FALLA'} |")
    print(f"\nfuentes con fallo: {fallos}")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
