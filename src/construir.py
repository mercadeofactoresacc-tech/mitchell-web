#!/usr/bin/env python3
"""
Construye el sitio completo leyendo el contenido del panel.
Es lo que corre el automatismo cada vez que el cliente publica un cambio.

    BASE="/mitchell-web" NOINDEX="1" python3 construir.py    # prueba
    BASE=""              NOINDEX="0" python3 construir.py    # producción

El diseño vive en nuevo.py (páginas) y en public/css/mitchell.css.
"""
import os, shutil, importlib.util

RAIZ    = os.path.dirname(os.path.abspath(__file__))
SALIDA  = os.path.join(RAIZ, "dist")
BASE    = os.environ.get("BASE", "")
NOINDEX = os.environ.get("NOINDEX", "1") == "1"

def cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(RAIZ, archivo))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def construir():
    # 1. Traer el contenido del panel
    PANEL = cargar("panel", "generar-desde-panel.py").main()

    # 2. Armar las páginas
    if os.path.isdir(SALIDA): shutil.rmtree(SALIDA)
    os.makedirs(SALIDA)
    urls = cargar("nuevo", "nuevo.py").render(PANEL, BASE, NOINDEX, SALIDA)

    # 3. Archivos de apoyo
    for carpeta in ("css", "js", "marca"):
        shutil.copytree(os.path.join(RAIZ, "public", carpeta), os.path.join(SALIDA, carpeta), dirs_exist_ok=True)
    shutil.copy(os.path.join(RAIZ, "public/404.html"), os.path.join(SALIDA, "404.html"))
    open(os.path.join(SALIDA, ".nojekyll"), "w").write("")
    if not BASE:                      # solo en produccion, con dominio propio
        open(os.path.join(SALIDA, "CNAME"), "w").write("manufacturasmitchell.com\n")
    open(os.path.join(SALIDA, "robots.txt"), "w").write(
        "User-agent: *\nDisallow: /\n" if NOINDEX else
        "User-agent: *\nAllow: /\nSitemap: https://manufacturasmitchell.com/sitemap.xml\n")

    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        sm += f"  <url><loc>https://manufacturasmitchell.com{u}</loc></url>\n"
    open(os.path.join(SALIDA, "sitemap.xml"), "w").write(sm + "</urlset>\n")

    paginas = sum(1 for r, _, fs in os.walk(SALIDA) for f in fs if f == "index.html")
    peso = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(SALIDA) for f in fs)
    print(f"\nSitio construido: {paginas} páginas · {peso/1024:.0f} KB")
    print(f"  base: '{BASE or '(dominio propio)'}' · buscadores: {'bloqueados' if NOINDEX else 'permitidos'}")

if __name__ == "__main__":
    construir()
