#!/usr/bin/env python3
"""
Diseño nuevo del sitio (el que aprobó el cliente). Lo usa construir.py.

Todo lo que cambia seguido sale del panel: productos, fotos, fichas, preguntas
frecuentes, teléfono, WhatsApp, horario, dirección, redes, NIT y razón social.
Los textos de presentación (titular, quiénes somos, misión, pasos) viven aquí.

render(PANEL, BASE, NOINDEX, SALIDA) escribe todas las páginas en SALIDA.
"""
import os, re, html, datetime
import urllib.parse as up

GRUPOS = {"Marquillas": "marquillas", "Clisés": "clises", "Apliques en PVC": "apliques",
          "Calzado": "calzado", "Herrajes": "herrajes", "Publicitario": "publicitario"}

CATS = {
 "clises": dict(name="Clisés", title="Clisés y repujes", eyebrow="Qué es un clisé", h2="Tu diseño, grabado en metal.",
   intro="El molde de metal que da forma a tu marca. Lo usamos para imprimir y para repujar casi cualquier material, y lo fabricamos aquí mismo.",
   what="Un clisé es una plancha de magnesio o bronce grabada con tu diseño. Con ella se imprime y se repuja con un relieve limpio que se repite igual en cada pieza.",
   uses=["Repujado en cuero y sintético", "Pines y botones", "Herrajes", "Capelladas", "Apliques en plastisol"],
   desc="Fotograbado en magnesio y bronce para repujar y estampar.", card=("clises-en-fotograbado", 7)),
 "marquillas": dict(name="Marquillas", title="Marquillas", eyebrow="La firma de tu producto", h2="Una marquilla para cada prenda.",
   intro="En PVC, 3D, lavables, térmicas y en cinta. La pieza pequeña que dice de quién es el producto.",
   what="La marquilla identifica tu prenda, tu zapato o tu morral. Escoges el material según el uso: si se lava, si se plancha, si va cosida o si necesita relieve.",
   uses=["Ropa", "Calzado", "Morrales y maletas", "Chaquetas", "Sector hogar"],
   desc="Tejidas, lavables, 3D y térmicas para toda prenda.", card=("marquillas-en-razo-y-falla", 0)),
 "apliques": dict(name="Apliques en PVC", title="Apliques en PVC", eyebrow="Relieve y color", h2="Tu logo que se puede tocar.",
   intro="Apliques y accesorios en plastisol, en los tamaños que necesites, durables y resistentes.",
   what="Son piezas flexibles hechas por microinyección, con tu marca en relieve y a color. Se usan en chaquetas, morrales y accesorios.",
   uses=["Chaquetas", "Morrales", "Gorras y accesorios", "Dotación de empresa"],
   desc="Relieves 2D y 3D en plastisol, con tu marca.", card=("accesorios-pvc", 2)),
 "calzado": dict(name="Calzado", title="Calzado", eyebrow="Para el sector calzado", h2="Capelladas, talones y suelas con tu marca.",
   intro="Piezas en plastisol y PVC hechas a la medida de tu diseño, para calzado deportivo, casual, babuchas y zapato de bebé.",
   what="Fabricamos capelladas, marquillas de bota y de talón, apliques y suelas con tus colores y tu marca.",
   uses=["Calzado deportivo", "Calzado casual", "Botas", "Babuchas", "Zapato de bebé"],
   desc="Capelladas y suelas hechas a la medida de tu diseño.", card=("marquillas-y-capelladas-pvc-para-calzado", 3)),
 "herrajes": dict(name="Herrajes", title="Herrajes personalizados", eyebrow="Metal con tu nombre", h2="El detalle que sube el valor.",
   intro="Herrajes en zamac en distintos colores y tamaños, para marroquinería y sector textil.",
   what="Hebillas, remaches y placas con tu logo en relieve. Le dan vida al producto y dejan tu marca en metal.",
   uses=["Bolsos y correas", "Marroquinería", "Confección", "Calzado"],
   desc="Piezas en zamac con acabado fino para marroquinería.", card=("herrajes-personalizados", 0)),
 "publicitario": dict(name="Publicitario", title="Publicitario y etiquetas", eyebrow="Para que te recuerden", h2="Tu marca en las manos de la gente.",
   intro="Llaveros, manillas, stickers y marquillas en silicona para ropa interior.",
   what="Obsequios y etiquetas con tus colores e información, para clientes, eventos, ferias y producto terminado.",
   uses=["Ferias y eventos", "Obsequios", "Códigos de barra", "Ropa interior y deportiva"],
   desc="Llaveros, manillas y stickers que llevan tu marca.", card=("llaveros-publicitarios", 0)),
}

# Fotos de la cinta "Salido de la planta" en la portada: (línea, número de foto)
GALERIA = [("marquillas-para-ropa", 0), ("clises-en-fotograbado", 5), ("marquillas-3d", 1), ("accesorios-pvc", 4),
           ("marquillas-en-razo-y-falla", 2), ("repujes-en-sintetico", 0), ("accesorios-pvc", 6),
           ("marquillas-para-ropa", 2), ("suela-para-babuchas-zapatos-bebe", 0), ("clises-en-fotograbado", 8),
           ("marquillas-3d", 2), ("accesorios-pvc", 5)]

PASOS = [("Mandas el arte", "AI, PDF, EPS o la foto de la marquilla que usas hoy. Si no está vectorizado, lo montamos nosotros.", "Mismo día"),
         ("Cotizamos", "Precio por unidad para tres cantidades, para que veas dónde te conviene el corte.", "Por WhatsApp"),
         ("Apruebas la muestra", "La marquilla real en tus manos. La lavas y la coses antes de que produzcamos.", "3 días"),
         ("Producimos", "Te escribimos a mitad de producción. No tienes que llamar a preguntar.", "8 días"),
         ("Entregamos", "En Bogotá al día siguiente. Al resto del país con número de guía.", "24 h / 2–4 días")]

ICONO_WA = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" width="20" height="20"><path d="M12 2a10 10 0 0 0-8.6 15l-1.3 4.8 4.9-1.3A10 10 0 1 0 12 2Zm5.6 14.2c-.2.6-1.2 1.2-1.7 1.2-.5.1-1 .1-1.6-.1-.4-.1-.9-.3-1.5-.5-2.6-1.1-4.3-3.7-4.4-3.9-.1-.2-1-1.4-1-2.6 0-1.2.6-1.8.9-2.1.2-.2.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 1.9c.1.2 0 .4-.1.5l-.3.4-.3.3c-.1.1-.2.3-.1.5.1.2.6 1 1.3 1.6.9.8 1.6 1 1.8 1.1.2.1.4.1.5-.1l.7-.8c.2-.2.3-.2.5-.1l1.8.9c.2.1.4.2.4.3.1.1.1.5-.1 1Z"/></svg>')


def esc(s):
    return html.escape(s or "", quote=True)


def render(PANEL, BASE, NOINDEX, SALIDA):
    P = PANEL["productos"]
    E = PANEL.get("empresa") or {}
    INI = PANEL.get("inicio") or {}
    PREG = PANEL.get("preguntas") or []
    CAT = [tuple(x) for x in PANEL["catalogo"]]

    def e(campo, respaldo=""):
        v = E.get(campo)
        v = v.strip() if isinstance(v, str) else v
        return v or respaldo

    def ini(campo, respaldo=""):
        v = INI.get(campo)
        v = v.strip() if isinstance(v, str) else v
        return v or respaldo

    HISTORIA = [t for t in (INI.get("historia") or []) if (t.get("titulo") or "").strip()] or [
        {"titulo": "Empezamos con el fotograbado", "texto": "Nos posicionamos fabricando clisés en magnesio para el sector publicitario y de manufactura."},
        {"titulo": "Crecimos hacia la marquilla", "texto": "Sumamos marquillas en nylon, códigos de barra y stickers para la industria textil, marroquinera y de calzado."},
        {"titulo": "Hoy fabricamos en PVC también", "texto": "Apliques, capelladas y accesorios en plastisol, con relieves de alta precisión."}]

    # ── Datos de la empresa (del panel) ──
    wa_num = "".join(c for c in e("whatsapp", "573123794395") if c.isdigit())
    if len(wa_num) == 10: wa_num = "57" + wa_num
    wa_corto = wa_num[2:] if wa_num.startswith("57") else wa_num
    wa_leg = f"{wa_corto[:3]} {wa_corto[3:6]} {wa_corto[6:]}" if len(wa_corto) == 10 else wa_corto
    tel = e("telefono", "(601) 366 0319")
    tel_url = "tel:+57" + "".join(c for c in tel if c.isdigit())
    direccion = e("direccion", "Diagonal 16A # 24D-55 Sur\nBarrio Restrepo, Bogotá D.C.")
    horario = e("horario", "Lunes a viernes, 8:15 a.m. – 5:00 p.m.")
    razon = e("razonSocial", "Manufacturas Mitchell")
    nit = e("nit")
    anios = e("anios", 25)
    logo1, logo2 = e("logoLinea1", "Marquillas y clisés"), e("logoLinea2", "Mitchell")
    correo = e("correo")

    def wa(msg):
        return f"https://wa.me/{wa_num}?text={up.quote(msg)}"

    # ── Fotos: nunca revienta si cambian las fotos del panel ──
    def img(slug, i, w=900):
        fotos = (P.get(slug) or {}).get("cdn") or []
        if not fotos: return ""
        u = fotos[i % len(fotos)].get("chico") or ""
        return re.sub(r"w=\d+", f"w={w}", u)

    def img_tag(slug, i, w, alt="", lazy=True):
        u = img(slug, i, w)
        return f'<img src="{esc(u)}" alt="{esc(alt)}"{" loading=lazy" if lazy else ""}>' if u else ""

    # ── Categorías con las líneas que el panel les asigna ──
    subs = {k: [s for s, g, n in CAT if GRUPOS.get(g) == k] for k in CATS}
    otros = [(s, g, n) for s, g, n in CAT if g not in GRUPOS]       # líneas de un grupo nuevo
    for k, c in CATS.items():
        c["subs"] = subs[k]
    cats = {k: c for k, c in CATS.items() if c["subs"]}
    nombre_de = {s: n for s, g, n in CAT}
    grupo_de = {s: GRUPOS.get(g) for s, g, n in CAT}

    def texto(slug):
        return (P[slug].get("texto") or "").strip()

    # ── Piezas comunes ──
    def cabecera(solido):
        items = "".join(
            f'<a href="{BASE}/{k}/"><span class="th">{img_tag(*c["card"], 200)}</span>'
            f'<span>{esc(c["name"])}<small>{esc(c["desc"].split(".")[0].split(" para ")[0][:34])}</small></span></a>'
            for k, c in cats.items())
        return f'''<header class="top" data-solid="{solido}"><div class="wrap nav">
<a class="logo" href="{BASE}/" aria-label="Inicio"><div><b>{esc(logo2)}</b><small>{esc(logo1)}</small></div></a>
<button class="burger" aria-label="Menú">☰</button>
<nav class="menu" aria-label="Principal">
  <div class="has-sub"><a href="{BASE}/productos/" tabindex="0">Productos</a><div class="sub">{items}</div></div>
  <a href="{BASE}/#nosotros">Nosotros</a>
  <a href="{BASE}/#proceso">Cómo trabajamos</a>
  <a href="{BASE}/#contacto">Contacto</a>
  <a class="btn btn-red" href="{wa('Hola, quiero cotizar.')}" target="_blank" rel="noopener">Cotizar</a>
</nav></div></header>'''

    def pie():
        ident = f"© {datetime.date.today().year} {esc(razon)}" + (f" · NIT {esc(nit)}" if nit else "")
        return f'''<footer><div class="wrap"><span>{ident}</span>
<span>{esc(direccion).replace(chr(10), " · ")}</span><span><a href="{BASE}/contacto/">Contacto</a></span></div></footer>
<div class="mascota-fab"><div class="mascota-globo" id="mascota-globo" role="status" aria-live="polite" hidden><button type="button" class="mg-x" aria-label="Cerrar">×</button><b>¡Cotiza ya!</b><span>Habla con uno de nuestros asesores con el botón verde.</span></div><button type="button" class="fab-m-link" aria-label="Mascota de Mitchell: toca para ver un mensaje" aria-controls="mascota-globo" aria-expanded="false"><img class="fab-m" src="{BASE}/marca/mascota.png" alt="" aria-hidden="true" width="700" height="700"></button></div>
<a class="fab" href="{wa('Hola, quiero cotizar.')}" target="_blank" rel="noopener" aria-label="Cotizar por WhatsApp">{ICONO_WA}<span>Cotizar por WhatsApp</span></a>
<script src="{BASE}/js/mitchell.js" defer></script>'''

    def documento(titulo, desc, canonical, cuerpo, solido="0", og=""):
        robots = '<meta name="robots" content="noindex, nofollow">\n' if NOINDEX else ""
        return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="https://manufacturasmitchell.com{canonical}">
{robots}<meta property="og:title" content="{esc(titulo)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_CO">{og}
<meta name="theme-color" content="#1B1E23">
<link rel="icon" type="image/png" sizes="32x32" href="{BASE}/marca/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="{BASE}/marca/favicon-16.png">
<link rel="apple-touch-icon" href="{BASE}/marca/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{BASE}/css/mitchell.css"></head><body>
{cabecera(solido)}
<main>
{cuerpo}
</main>
{pie()}
</body></html>'''

    def migas(*partes):
        out = [f'<a href="{BASE}/">Inicio</a>']
        for p in partes:
            out.append(f'<a href="{p[1]}">{esc(p[0])}</a>' if isinstance(p, tuple) else esc(p))
        return '<div class="crumbs">' + " › ".join(out) + "</div>"

    def hero_interno(titulo, intro, miga, chips=""):
        return (f'<div class="pp-hero"><div class="wrap">{miga}'
                f'<h1>{esc(titulo)}</h1><p>{esc(intro)}</p>{chips}</div></div>')

    def tarjeta(k, c, w=900, ir=True, desc=True):
        p = f"<p>{esc(c['desc'])}</p>" if desc else ""
        return (f'<a class="cat" href="{BASE}/{k}/">{img_tag(*c["card"], w, c["name"])}'
                f'<div class="tx"><h3>{esc(c["name"])}</h3>{p}<span class="go">Ver {esc(c["name"].lower())}</span></div></a>')

    def mapa():
        q = up.quote(" ".join(direccion.split()) + ", Bogotá, Colombia")
        enlace = e("mapa")
        src = (enlace if "output=embed" in enlace else enlace.rstrip("/") + "&output=embed") if enlace \
            else f"https://www.google.com/maps?q={q}&output=embed"
        return f'<div class="map"><iframe loading="lazy" title="Ubicación de {esc(razon)}" src="{esc(src)}"></iframe></div>'

    def redes():
        enlaces = [(n, e(r)) for r, n in (("instagram", "Instagram"), ("facebook", "Facebook"), ("tiktok", "TikTok")) if e(r)]
        if not enlaces: return ""
        return '<div class="social">' + "".join(
            f'<a href="{esc(u)}" target="_blank" rel="noopener me">{n}</a>' for n, u in enlaces) + "</div>"

    # ── Secciones reutilizables ──
    def sec_nosotros():
        hitos = "".join(f'<div><b>{esc(t.get("titulo"))}</b><span>{esc(t.get("texto"))}</span></div>' for t in HISTORIA)
        return f'''<section id="nosotros" class="about"><div class="wrap about-grid">
  <div class="about-photos">{img_tag("clises-en-fotograbado", 0, 700, "Clisé en magnesio")}{img_tag("marquillas-3d", 3, 700, "Marquillas 3D")}</div>
  <div>
    <span class="eyebrow">Quiénes somos</span>
    <h2>{esc(ini("quienesTitulo", "Una fábrica que convierte tu marca en objeto."))}</h2>
    <p class="lead">{esc(ini("quienesTexto", f"Somos {razon}. Nuestro propósito es convertir nuestros productos en soluciones para nuestros clientes, con calidad y cumplimiento."))}</p>
    <div class="timeline">{hitos}</div>
  </div>
</div></section>'''

    def sec_pilares():
        mi = ini("mision", "Dar un buen servicio y un acabado fino y excelente en todo lo que fabricamos, para que cada pieza cumpla con lo que prometió desde el primer uso.")
        vi = ini("vision", "Ser una de las mejores empresas de fotograbado, accesorios en PVC y manufactura para el sector textil y marroquinero.")
        va = ini("valores", "Transparencia y honestidad. Si el lote sale malo lo reponemos, y si algo cambia en la producción te escribimos antes de que preguntes.")
        return f'''<section class="pillars"><div class="wrap">
  <img class="mascota" src="{BASE}/marca/mascota.png" alt="Mascota de Mitchell: una letra M azul con gorra y tenis" width="700" height="700" loading="lazy">
  <span class="eyebrow" style="color:#5B9CF0">Lo que nos mueve</span>
  <h2>Misión, visión y lo que no negociamos.</h2>
  <div class="pil-grid">
    <div class="pil"><div class="n">01</div><h3>Misión</h3><p>{esc(mi)}</p></div>
    <div class="pil"><div class="n">02</div><h3>Visión</h3><p>{esc(vi)}</p></div>
    <div class="pil"><div class="n">03</div><h3>Valores</h3><p>{esc(va)}</p></div>
  </div>
</div></section>'''

    def sec_proceso():
        pasos = "".join(f'<div class="step"><h3>{a}</h3><p>{b}</p><em>{c}</em></div>' for a, b, c in PASOS)
        return f'''<section id="proceso"><div class="wrap">
  <span class="eyebrow">Cómo trabajamos</span><h2>Cinco pasos, y todos tienen fecha.</h2>
  <p class="lead">Todo arranca y termina por WhatsApp, con una persona al otro lado.</p>
  <div class="steps">{pasos}</div>
</div></section>'''

    def sec_galeria():
        figs = "".join(f'<figure>{img_tag(s, i, 700, "Pieza fabricada por Mitchell")}</figure>'
                       for s, i in GALERIA if img(s, i))
        return f'''<section class="gal"><div class="wrap">
  <div class="head-row"><div><span class="eyebrow">Salido de la planta</span><h2>Piezas reales, hechas para marcas reales.</h2></div></div>
  <div class="masonry">{figs}</div>
</div></section>'''

    def sec_faq():
        if not PREG: return ""
        items = "".join(f'<details{" open" if n == 0 else ""}><summary>{esc(q.get("pregunta"))}</summary>'
                        f'<div class="a">{esc(q.get("respuesta"))}</div></details>' for n, q in enumerate(PREG))
        return f'''<section id="preguntas" class="faq"><div class="wrap" style="max-width:52rem">
  <span class="eyebrow">Preguntas frecuentes</span><h2>Lo que más nos preguntan.</h2>
  <div class="faq-list">{items}</div>
</div></section>'''

    def sec_contacto():
        hor = esc(horario).replace(" - ", "<br>")
        return f'''<section id="contacto" class="contact"><div class="wrap contact-grid">
  <div>
    <span class="eyebrow" style="color:#5B9CF0">Contáctenos</span>
    <h2>Mándanos el arte y te cotizamos.</h2>
    <div class="info">
      <div><i>📍</i><span><b>Planta</b>{esc(direccion).replace(chr(10), "<br>")}</span></div>
      <div><i>🕘</i><span><b>Horario</b>{hor}</span></div>
      <div><i>📞</i><span><b>Teléfonos</b>WhatsApp <a href="{wa('Hola, quiero cotizar.')}" target="_blank" rel="noopener">{esc(wa_leg)}</a><br>Fijo <a href="{tel_url}">{esc(tel)}</a>{("<br><a href='mailto:" + esc(correo) + "'>" + esc(correo) + "</a>") if correo else ""}</span></div>
    </div>
    <a class="btn btn-wa" href="{wa('Hola, quiero cotizar.')}" target="_blank" rel="noopener">Escribir por WhatsApp</a>
    <div style="margin-top:1.4rem">{redes()}</div>
  </div>
  <div class="map-wrap">{mapa()}</div>
</div></section>'''

    # ── Ficha de una línea ──
    def tabla(slug):
        filas = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in P[slug].get("ficha", []))
        return f'<table class="spec">{filas}</table>' if filas else ""

    def hay_pendientes(slugs):
        return any("*" in b for s in slugs for _, b in P[s].get("ficha", []))

    NOTA = '<p class="nota">Los datos con * están por confirmar.</p>'
    escribir = lambda s: wa("Hola, quiero cotizar " + nombre_de[s].lower())

    def grid_fotos(slug):
        n = len(P[slug].get("cdn") or [])
        return "".join(f'<figure>{img_tag(slug, i, 700, nombre_de[slug])}</figure>' for i in range(n))

    def visor(sel, titulo):
        if not sel: return ""
        miniaturas = "".join(
            f'<button class="{"on" if n == 0 else ""}" data-big="{esc(img(s, i, 900))}" aria-label="Ver foto {n + 1}">'
            f'{img_tag(s, i, 200)}</button>' for n, (s, i) in enumerate(sel))
        return (f'<div class="viewer"><div class="big">{img_tag(*sel[0], 900, titulo, lazy=False)}</div>'
                f'<div class="thumbs">{miniaturas}</div></div>')

    os.makedirs(SALIDA, exist_ok=True)

    def escribir_pagina(ruta, contenido):
        d = os.path.join(SALIDA, ruta.strip("/"))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(contenido)

    # ═════════════════ PORTADA ═════════════════
    cat_html = "".join(tarjeta(k, c) for k, c in cats.items())
    cifras = [(f"+{anios}", "años fabricando en Bogotá"), (str(len(CAT)), "líneas de producto"),
              ("+10.000", "marcas atendidas"), ("100%", "producción propia")]
    stats = "".join(f'<div class="stat"><b>{esc(a)}</b><span>{esc(b)}</span></div>' for a, b in cifras)
    portada = f'''
<section class="hero"><div class="wrap hero-grid">
  <div>
    <span class="eyebrow" style="color:#5B9CF0">Fábrica en el Restrepo · Bogotá</span>
    <h1>{esc(ini("tituloPortada", "Marquillas, clisés y apliques"))} <em>{esc(ini("tituloDestacado", "con el sello de tu marca."))}</em></h1>
    <p>{esc(ini("textoPortada", f"Más de {anios} años fabricando la identidad de las marcas de ropa, calzado y marroquinería del país. La planta es nuestra, y tú apruebas la muestra antes de producir."))}</p>
    <div class="ctas"><a class="btn btn-red" href="{wa('Hola, quiero cotizar.')}" target="_blank" rel="noopener">Cotizar por WhatsApp</a><a class="btn btn-line" href="#productos">Ver productos</a></div>
    <div class="trust"><div><b>+{esc(str(anios))}</b>años en Bogotá</div><div><b>+10.000</b>marcas atendidas</div><div><b>{len(CAT)}</b>líneas de producto</div></div>
  </div>
  <div class="collage">
    <figure class="c1">{img_tag("marquillas-para-ropa", 0, 900, lazy=False)}</figure>
    <figure class="c2">{img_tag("marquillas-para-ropa", 3, 700)}</figure>
    <figure class="c3">{img_tag("marquillas-en-razo-y-falla", 0, 800)}</figure>
    <figure class="c4">{img_tag("marquillas-3d", 0, 500)}</figure>
  </div>
</div><div class="scroll-hint">Desliza ↓</div></section>

<div class="stats"><div class="wrap">{stats}</div></div>

{sec_nosotros()}

<section id="productos" class="cats"><div class="wrap">
  <div class="head-row"><div><span class="eyebrow">Qué fabricamos</span><h2>Todo lo que lleva tu marca.</h2></div></div>
  <div class="cat-grid">{cat_html}</div>
</div></section>

{sec_pilares()}
{sec_proceso()}
{sec_galeria()}

<section><div class="wrap">
  <span class="eyebrow">Para quién fabricamos</span><h2>Sea que tengas una empresa o estés arrancando tu marca.</h2>
  <div class="aud-grid">
    <div class="aud dark"><h3>Soy empresa o fábrica</h3><p>Producción por volumen, constante y con calidad que no cambia de un lote a otro.</p>
      <ul><li>Cotización por tres cantidades</li><li>Muestra física antes de producir</li><li>Despacho a todo el país con guía</li></ul>
      <a class="btn btn-red" href="{wa('Hola, soy una empresa y quiero cotizar')}" target="_blank" rel="noopener">Cotizar para mi empresa</a></div>
    <div class="aud"><h3>Estoy creando mi marca</h3><p>Te asesoramos con el diseño y con la cantidad que necesitas para arrancar.</p>
      <ul><li>Si no tienes el arte vectorizado, lo montamos</li><li>Te explicamos materiales y acabados</li><li>Te acompañamos desde la primera muestra</li></ul>
      <a class="btn btn-dark" href="{wa('Hola, estoy creando mi marca y quiero cotizar')}" target="_blank" rel="noopener">Hablar con alguien</a></div>
  </div>
</div></section>

{sec_faq()}
{sec_contacto()}'''
    open(os.path.join(SALIDA, "index.html"), "w", encoding="utf-8").write(documento(
        "Marquillas y clisés en Bogotá | Manufacturas Mitchell",
        "Fábrica en el Restrepo, Bogotá. Marquillas, clisés, apliques en PVC, herrajes y llaveros para marcas de ropa, calzado y marroquinería.",
        "/", portada))

    # ═════════════════ UNA PÁGINA POR CATEGORÍA ═════════════════
    for key, c in cats.items():
        ss = c["subs"]
        primeras = [(s, 0) for s in ss if P[s].get("cdn")]
        todas = [(s, i) for s in ss for i in range(len(P[s].get("cdn") or []))]
        sel = list(dict.fromkeys(([c["card"]] if c["card"][0] in ss and img(*c["card"]) else []) + primeras + todas))[:12]
        bloques = ""
        for n, s in enumerate(ss):
            bloques += (f'<section class="line{" gal" if n % 2 == 0 else ""}" id="{s}"><div class="wrap">'
                        f'<div class="line-head"><div><span class="eyebrow">{esc(c["name"])}</span>'
                        f'<h2>{esc(nombre_de[s])}</h2><p class="lead">{esc(texto(s))}</p>'
                        f'<a class="btn btn-red" style="margin-top:1.4rem" href="{escribir(s)}" target="_blank" rel="noopener">Cotizar esta línea</a>'
                        f' <a class="btn btn-ghost" style="margin-top:1.4rem" href="{BASE}/{s}/">Ver ficha completa</a></div>'
                        f'{tabla(s)}</div><div class="grid-photos">{grid_fotos(s)}</div></div></section>')
        chips = ('<div class="chips">' + "".join(f'<a href="#{s}">{esc(nombre_de[s])}</a>' for s in ss) + "</div>") if len(ss) > 1 else ""
        usos = "".join(f"<span>{esc(u)}</span>" for u in c["uses"])
        orden = list(cats)
        sig = [orden[(orden.index(key) + 1 + n) % len(orden)] for n in range(min(3, len(orden) - 1))]
        rel = "".join(tarjeta(k, cats[k], 800, desc=False) for k in sig)
        cuerpo = f'''{hero_interno(c["title"], c["intro"], migas(("Productos", f"{BASE}/productos/"), c["name"]), chips)}
<section><div class="wrap pp-main">
  {visor(sel, c["title"])}
  <div>
    <span class="eyebrow">{esc(c["eyebrow"])}</span>
    <h2 style="font-size:clamp(1.8rem,1.2rem + 2vw,2.6rem)">{esc(c["h2"])}</h2>
    <p class="lead" style="font-size:1.05rem">{esc(c["what"])}</p>
    <div class="uses">{usos}</div>
    <a class="btn btn-red" href="{wa('Hola, quiero cotizar ' + c['name'].lower())}" target="_blank" rel="noopener">Cotizar por WhatsApp</a>
    {NOTA if hay_pendientes(ss) else ""}
  </div>
</div></section>
{bloques}
<section><div class="wrap"><span class="eyebrow">También te puede interesar</span><h2>Otras líneas.</h2><div class="related">{rel}</div></div></section>'''
        escribir_pagina(key, documento(f'{c["title"]} | Mitchell · Fábrica en Bogotá', c["intro"], f"/{key}/", cuerpo, "1"))

    # ═════════════════ UNA PÁGINA POR LÍNEA (las 15 direcciones de siempre) ═════════════════
    for slug, grupo, nombre in CAT:
        k = grupo_de.get(slug)
        c = cats.get(k)
        n_fotos = len(P[slug].get("cdn") or [])
        sel = [(slug, i) for i in range(min(n_fotos, 12))]
        hermanas = [s for s in (c["subs"] if c else []) if s != slug]
        if hermanas:
            rel = "".join(
                f'<a class="cat" href="{BASE}/{s}/">{img_tag(s, 0, 800, nombre_de[s])}'
                f'<div class="tx"><h3>{esc(nombre_de[s])}</h3><span class="go">Ver</span></div></a>' for s in hermanas[:3])
            titulo_rel = f"Más en {c['name'].lower()}"
        else:
            orden = list(cats)
            rel = "".join(tarjeta(x, cats[x], 800, desc=False) for x in
                          ([orden[(orden.index(k) + 1 + n) % len(orden)] for n in range(min(3, len(orden) - 1))] if k in orden else list(cats)[:3]))
            titulo_rel = "Otras líneas"
        miga = migas(("Productos", f"{BASE}/productos/"), *( [(c["name"], f"{BASE}/{k}/")] if c else [] ), nombre)
        galeria = (f'<section class="gal"><div class="wrap"><span class="eyebrow">Producción real</span>'
                   f'<h2>Piezas que han salido de la planta.</h2><div class="grid-photos">{grid_fotos(slug)}</div></div></section>'
                   if n_fotos > 1 else "")
        cuerpo = f'''{hero_interno(nombre, texto(slug), miga)}
<section><div class="wrap pp-main{"" if sel else " solo"}">
  {visor(sel, nombre)}
  <div>
    <span class="eyebrow">{esc(c["name"] if c else grupo)}</span>
    <h2 style="font-size:clamp(1.8rem,1.2rem + 2vw,2.6rem)">Ficha técnica</h2>
    {tabla(slug)}
    <div class="ctas-row"><a class="btn btn-red" href="{escribir(slug)}" target="_blank" rel="noopener">Cotizar por WhatsApp</a>
    {f'<a class="btn btn-ghost" href="{BASE}/{k}/">Ver todo en {esc(c["name"].lower())}</a>' if c else ""}</div>
    {NOTA if hay_pendientes([slug]) else ""}
  </div>
</div></section>
{galeria}
<section><div class="wrap"><span class="eyebrow">{titulo_rel}</span><h2>Sigue explorando.</h2><div class="related">{rel}</div></div></section>'''
        desc = (P[slug].get("seo_desc") or f"{nombre} fabricados en Bogotá por Manufacturas Mitchell. {texto(slug)[:110]}")
        og = f'<meta property="og:image" content="{esc(img(slug, 0, 1200))}">' if n_fotos else ""
        escribir_pagina(slug, documento(f"{nombre} | Mitchell · Fábrica en Bogotá", desc, f"/{slug}/", cuerpo, "1", og))

    # ═════════════════ PÁGINAS DE APOYO ═════════════════
    todas_lineas = ""
    for k, c in cats.items():
        todas_lineas += (f'<h3 class="g-tit"><a href="{BASE}/{k}/">{esc(c["name"])}</a></h3><div class="rels">' +
                         "".join(f'<a class="rel" href="{BASE}/{s}/"><span>{esc(nombre_de[s])}</span><b>→</b></a>' for s in c["subs"]) + "</div>")
    cuerpo = (hero_interno("Todo lo que fabricamos", f"{len(CAT)} líneas de producción, todas en nuestra planta del Restrepo en Bogotá. Escoge una para ver su ficha técnica.",
                           migas("Productos")) +
              f'<section class="cats"><div class="wrap"><div class="cat-grid">{cat_html}</div></div></section>'
              f'<section><div class="wrap"><span class="eyebrow">Todas las líneas</span><h2>Entra directo a la que buscas.</h2>{todas_lineas}</div></section>')
    escribir_pagina("productos", documento("Productos | Mitchell · Fábrica en Bogotá",
        "Catálogo completo: marquillas, clisés, apliques en PVC, calzado, herrajes y llaveros. Fabricados en Bogotá.", "/productos/", cuerpo, "1"))

    cuerpo = (hero_interno("Quiénes somos", f"Manufacturas Mitchell lleva {anios} años fabricando marquillas, clisés y apliques en su planta del barrio Restrepo, en Bogotá.",
                           migas("Quiénes somos")) + sec_nosotros().replace('id="nosotros"', 'id="historia"') + sec_pilares() + sec_contacto())
    escribir_pagina("quienes-somos", documento("Quiénes somos | Mitchell · Fábrica en Bogotá",
        f"Manufacturas Mitchell: {anios} años fabricando marquillas, clisés y apliques en el barrio Restrepo, Bogotá.", "/quienes-somos/", cuerpo, "1"))

    cuerpo = hero_interno("Contacto", "Escríbenos por WhatsApp y te respondemos el mismo día. Si prefieres llamar, el fijo de la planta está abajo.",
                          migas("Contacto")) + sec_contacto()
    escribir_pagina("contacto", documento("Contacto | Mitchell · Fábrica en Bogotá",
        "Escríbenos por WhatsApp o visítanos en el barrio Restrepo, Bogotá.", "/contacto/", cuerpo, "1"))

    cuerpo = hero_interno("Productos terminados", "Algunas de las piezas que han salido de nuestra planta para marcas de ropa y calzado.",
                          migas("Productos terminados")) + sec_galeria()
    escribir_pagina("productos-terminados", documento("Productos terminados | Mitchell · Fábrica en Bogotá",
        "Piezas fabricadas por Manufacturas Mitchell para marcas de ropa y calzado.", "/productos-terminados/", cuerpo, "1"))

    # Direcciones viejas que redirigen
    def redireccion(slug, destino, tit):
        escribir_pagina(slug, f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8">
<title>{esc(tit)}</title>
<link rel="canonical" href="https://manufacturasmitchell.com{destino}">
<meta http-equiv="refresh" content="0; url={BASE}{destino}">
<meta name="robots" content="noindex, follow">
</head><body><p>Esta página se movió. <a href="{BASE}{destino}">Continuar</a></p></body></html>''')
    for slug, dest, tit in [("nosotros", "/quienes-somos/", "Nosotros"), ("servicios", "/productos/", "Servicios"),
                            ("propuesta", "/", "Propuesta")]:
        redireccion(slug, dest, tit)

    return ["/"] + [f"/{k}/" for k in cats] + [f"/{s}/" for s, _, _ in CAT] + \
           ["/productos/", "/quienes-somos/", "/contacto/", "/productos-terminados/"]
