"""Lo que comparten todas las páginas: estilo, modo noche, cabecera y pie. También privacidad, 404 e imágenes.

En los textos, [[hola||hello]] es lo mismo en los dos idiomas y @@CLAVE@@ un valor.
"""

from __future__ import annotations

import html
import re
import struct
import zlib

from .config import Settings

EMAIL = "hola.agentcheck@gmail.com"
X_USER = "HiTzBat"
GITHUB = "https://github.com/53F1/agentcheck"
PAGES = ("/", "/docs", "/privacy", "/support")
# Wallet pública para donaciones en Base. Si cambia, hay que generar otro QR: cada número es una fila de cuadros.
WALLET = "0xbda92857Dd946BC16FCAB9fB55e9f507081Fb160"
WALLET_QR = (
    "1fcc457f 10492d41 1751645d 175c5c5d 1750095d 1057e541 1fd5557f 172200 17c7f87c d95055b edcb8d0 a0d17"
    "3b 6eeb086 a2b4573 5ed2c18 29c67b2 1c77bd9f 1bb84275 1448f128 132830f2 12edbdfe 124311 1fc12356 1057"
    "1113 175c29ff 17529727 175fb092 104e20b2 1fd61efc"
)

BASE_CSS = """:root{--bg:#e8eef5;--paper:#fff;--ink:#2b3a52;--soft:#56657c;--line:#cbd7e5;--blue:#3f649c;
--btn:#3f649c;--btn2:#34548a;--btn3:#6f87ac;--band:#f8fafc;--band2:#dbe5f0;--out:#fbfcfe;--hover:#dce7f4;
--g:#2d7358;--o:#8a5a1c;--r:#b83642;
--c1:#34568c;--c2:#4579b4;--c3:#4c97b3;--c4:#55a597;--lost:#cf4450;--idle:#a3b8d3;--dot:#96afce;--cell:#b9c8da;--cell0:#e3eaf2;
--sans:Seravek,"Gill Sans Nova",Ubuntu,Calibri,"DejaVu Sans",source-sans-pro,sans-serif;
--mono:"Cascadia Mono",Consolas,"SF Mono",Menlo,"Roboto Mono",monospace}
[data-theme=dark]{--bg:#172130;--paper:#1f2b3d;--ink:#dde6f1;--soft:#a3b2c7;--line:#35455c;--blue:#93b7e8;
--btn:#45699f;--btn2:#5279b3;--btn3:#3b5172;--band:#111926;--band2:#1c283a;--out:#1a2535;--hover:#2a3a52;
--g:#74c6a5;--o:#dcab66;--r:#f08a92;
--c1:#5d86cc;--c2:#6ea4dd;--c3:#6dbad2;--c4:#78c9b8;--lost:#e0606b;--idle:#4d6383;--dot:#6d88ab;--cell:#3b4c65;--cell0:#1e2a3b}
*{box-sizing:border-box}
html{scroll-behavior:smooth;color-scheme:light}
[data-theme=dark]{color-scheme:dark}
body{margin:0;background:var(--bg);color:var(--ink);font:1.1875rem/1.6 var(--sans)}
.w{width:min(100% - 2.5rem,68rem);margin-inline:auto}
a{color:var(--blue);text-underline-offset:.2em;text-decoration-thickness:1px}
:focus-visible{outline:2px solid var(--blue);outline-offset:3px}
h1,h2{margin:0;font-weight:500;line-height:1.1;letter-spacing:-.015em;text-wrap:balance}
button{font:inherit;color:inherit;cursor:pointer}
p{margin:0;text-wrap:pretty}
.skip{position:absolute;left:1rem;top:-5rem;z-index:9;background:var(--paper);padding:.6rem 1rem;border-radius:.4rem}
.skip:focus{top:1rem}

/* Cabecera */
nav{display:flex;gap:1.6rem;align-items:center;padding-block:1.4rem;position:relative}
nav a{text-decoration:none;color:var(--soft)}
nav a:hover{color:var(--ink);text-decoration:underline}
nav .logo{margin-right:auto;color:var(--ink);font-weight:600;font-size:1.25rem;display:flex;gap:.6rem;align-items:center}
nav .logo svg{width:2.1rem;height:2.1rem}
.links{display:flex;gap:1.6rem}
.icon{background:none;border:0;padding:.3rem;margin:-.3rem;color:var(--soft);display:grid;border-radius:.4rem}
.icon:hover{color:var(--ink)}
.icon svg{width:1.4rem;height:1.4rem;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#menu,.moon,[data-theme=dark] .sun{display:none}
[data-theme=dark] .moon{display:block}

/* Pie */
footer{background:var(--band);font-size:1.0625rem;line-height:1.5;padding-block:3rem 2rem}
footer .cols{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:2rem 2.5rem}
footer p{color:var(--soft);max-width:18rem;margin-top:.5rem}
footer b{font-weight:600}
footer ul{list-style:none;margin:.5rem 0 0;padding:0}
footer li{padding-block:.2rem}
footer a{color:var(--soft);text-decoration:none;overflow-wrap:anywhere}
footer a:hover{color:var(--ink);text-decoration:underline}
footer .end{border-top:1px solid var(--line);margin-top:2.25rem;padding-top:1.25rem;font-size:1rem;color:var(--soft)}
@media(max-width:58rem){footer .cols{grid-template-columns:1fr 1fr}}
@media(max-width:46rem){nav{gap:1.25rem;font-size:1.0625rem}nav .logo{font-size:1.125rem}#menu{display:grid}
.links{display:none;position:absolute;right:0;top:calc(100% - .6rem);z-index:5;flex-direction:column;gap:0;min-width:12rem;background:var(--paper);border:1px solid var(--line);border-radius:.6rem;padding:.5rem 0}
.links.open{display:flex}.links a{padding:.6rem 1.2rem}
footer .cols>:first-child,footer .cols>:last-child{grid-column:1/-1}footer p{max-width:none}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{animation:none!important;transition:none!important}}"""

# De noche salvo que se elija el día. Se decide antes de pintar, para que no haya un fogonazo blanco.
HEAD = """<meta name="theme-color" content="#172130">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="@@URL@@@@PATH@@?lang=@@LANG@@">
<link rel="alternate" hreflang="es" href="@@URL@@@@PATH@@?lang=es">
<link rel="alternate" hreflang="en" href="@@URL@@@@PATH@@?lang=en">
<link rel="alternate" hreflang="x-default" href="@@URL@@@@PATH@@">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AgentCheck">
<meta property="og:title" content="@@TITLE@@">
<meta property="og:description" content="@@ABOUT@@">
<meta property="og:url" content="@@URL@@@@PATH@@?lang=@@LANG@@">
<meta property="og:image" content="@@URL@@/card.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@@@X_USER@@">
<script>
(() => {
  let theme = "";
  try { theme = localStorage.getItem("theme"); } catch {}
  if (theme !== "light") theme = "dark";
  document.documentElement.dataset.theme = theme;
  document.querySelector("meta[name=theme-color]").content = theme === "dark" ? "#172130" : "#e8eef5";
})();
</script>"""

HEADER = """<a class="skip" href="#main">[[Ir al contenido||Skip to content]]</a>
<header class="w">
<nav aria-label="[[Principal||Main]]"><a class="logo" href="/?lang=@@LANG@@">@@LOGO@@AgentCheck</a>
<div class="links" id="links"><a href="@@HOME@@#datos">[[Datos||Data]]</a><a href="@@HOME@@#preguntas">[[Preguntas||FAQ]]</a><a href="/docs?lang=@@LANG@@">API</a><a href="@@HOME@@#contacto">[[Contacto||Contact]]</a></div>
[[<a href="@@PATH@@?lang=en" hreflang="en" lang="en" aria-label="EN, English version">EN</a>||<a href="@@PATH@@?lang=es" hreflang="es" lang="es" aria-label="ES, versión en español">ES</a>]]
<button type="button" class="icon" id="theme" aria-label="[[Modo noche||Dark mode]]" title="[[Modo noche||Dark mode]]"><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.500 10.500z"/></svg><svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.200"/><path d="M12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400"/></svg></button>
<button type="button" class="icon" id="menu" aria-label="[[Menú||Menu]]" aria-expanded="false" aria-controls="links"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button></nav>
</header>"""

FOOTER = """<footer><div class="w">
<div class="cols">
<div><b>AgentCheck</b><p>[[Inspección de agentes y APIs: qué funciona, qué falla y qué nota saca.||Inspection for agents and APIs: what works, what fails and how it scores.]]</p></div>
<div><b>[[La web||Site]]</b><ul><li><a href="/?lang=@@LANG@@">[[Inspeccionar||Inspect]]</a></li><li><a href="@@HOME@@#datos">[[Datos||Data]]</a></li><li><a href="@@HOME@@#preguntas">[[Preguntas||FAQ]]</a></li><li><a href="/privacy?lang=@@LANG@@">[[Privacidad||Privacy]]</a></li><li><a href="/support?lang=@@LANG@@">[[Apoya el proyecto||Support the project]]</a></li></ul></div>
<div><b>[[Desarrolladores||Developers]]</b><ul><li><a href="/docs?lang=@@LANG@@">[[Documentación||Documentation]]</a></li><li><a href="/openapi.json">OpenAPI</a></li><li><a href="/agent-registration.json">[[Archivo de registro||Registration file]]</a></li><li><a href="@@GITHUB@@">GitHub</a></li></ul></div>
<div><b>[[Contacto||Contact]]</b><ul><li><a href="mailto:@@EMAIL@@">@@EMAIL@@</a></li><li><a href="https://x.com/@@X_USER@@" rel="me noopener">@@@X_USER@@ [[en||on]] X</a></li></ul></div>
</div>
<div class="end">AgentCheck, 2026. [[Sin cookies ni publicidad.||No cookies, no ads.]]</div>
</div></footer>
<script>
(() => {
  const root = document.documentElement, menu = document.getElementById("menu"), links = document.getElementById("links");
  const paint = theme => {
    root.dataset.theme = theme;
    document.querySelector("meta[name=theme-color]").content = theme === "dark" ? "#172130" : "#e8eef5";
    document.getElementById("theme").setAttribute("aria-pressed", theme === "dark");
    dispatchEvent(new Event("themechange"));
  };
  paint(root.dataset.theme);
  document.getElementById("theme").addEventListener("click", () => {
    const theme = root.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.setItem("theme", theme); } catch {}
    paint(theme);
  });
  const open = yes => { links.classList.toggle("open", yes); menu.setAttribute("aria-expanded", yes); };
  menu.addEventListener("click", () => open(!links.classList.contains("open")));
  document.addEventListener("click", event => { if (!menu.contains(event.target)) open(false); });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && links.classList.contains("open")) { open(false); menu.focus(); }
  });
})();
</script>"""

SIMPLE = """<!doctype html>
<html lang="@@LANG@@">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@TITLE@@</title>
<meta name="description" content="@@ABOUT@@">
@@HEAD@@
<style>
@@BASE@@
body{min-height:100vh;display:flex;flex-direction:column}
main{flex:1;padding-block:clamp(1.5rem,4vw,3rem) 5rem}
h1{font-size:clamp(2.3rem,4.6vw,3.4rem)}
h2{font-size:1.5rem;margin-top:2.5rem;line-height:1.25}
main p{color:var(--soft);max-width:40rem;margin-top:.8rem}
.squares{display:flex;gap:.6rem;margin-bottom:2.5rem}
.squares i{width:2.2rem;height:2.2rem;background:var(--cell)}
.squares i:nth-child(4){background:var(--lost)}
.go{display:inline-block;margin:2rem 1.5rem 0 0}
.give{display:grid;grid-template-columns:13rem minmax(0,1fr);gap:1.5rem 2.5rem;align-items:center;margin-top:2.25rem;max-width:46rem}
.give svg{display:block;width:100%;background:#fff;border:1px solid var(--line);border-radius:.6rem}
.give code{display:block;font:1.0625rem/1.5 var(--mono);overflow-wrap:anywhere}
.give button{margin-top:1rem;border:0;border-radius:.4rem;background:var(--btn);color:#fff;padding:.6rem 1.25rem}
.give button:hover{background:var(--btn2)}
main .warn{border-left:3px solid var(--lost);padding-left:1rem;margin-top:2.25rem;color:var(--ink)}
@media(max-width:40rem){.give{grid-template-columns:minmax(0,1fr)}.give svg{width:13rem}}
</style>
</head>
<body>
@@HEADER@@
<main class="w" id="main">
@@BODY@@
</main>
@@FOOTER@@
</body>
</html>
"""

PRIVACY = """<h1>[[Privacidad||Privacy]]</h1>
<p>[[Actualizado el 19 de diciembre de 2026.||Updated 19 December 2026.]]</p>
<h2>[[Lo que inspeccionas||What you inspect]]</h2>
<p>[[La dirección que envías se usa para hacer la inspección y responderte. AgentCheck no guarda ni las direcciones ni los resultados.||The address you send is used to run the inspection and answer you. AgentCheck doesn't store addresses or results.]]</p>
<p>[[La web inspeccionada ve una visita de nuestro servidor, no la tuya.||The inspected site sees a visit from our server, not from you.]]</p>
<h2>[[Tu dirección IP||Your IP address]]</h2>
<p>[[Se usa para limitar cuántas peticiones hace cada conexión por minuto. Se tiene un momento en memoria y no se guarda en ninguna base de datos.||It's used to limit how many requests each connection makes per minute. It is held briefly in memory and never saved to a database.]]</p>
<p>[[La web está alojada en Render y pasa por Cloudflare. Esas empresas pueden registrar datos técnicos de cada visita, como la IP, según sus propias normas: <a href="https://render.com/privacy">Render</a> y <a href="https://www.cloudflare.com/privacypolicy/">Cloudflare</a>.||The site is hosted on Render and goes through Cloudflare. Those companies may log technical details of each visit, such as the IP address, under their own policies: <a href="https://render.com/privacy">Render</a> and <a href="https://www.cloudflare.com/privacypolicy/">Cloudflare</a>.]]</p>
<h2>[[Cookies||Cookies]]</h2>
<p>[[AgentCheck no pone cookies, ni publicidad, ni herramientas para seguirte. Si eliges el modo día o noche, la elección se guarda solo en tu navegador.||AgentCheck sets no cookies, shows no ads and uses no tracking tools. If you choose light or dark mode, that choice is saved only in your browser.]]</p>
<h2>[[Si me escribes||If you write to me]]</h2>
<p>[[Uso tu correo para contestarte, y queda en mi buzón de Gmail. Si quieres que lo borre, pídemelo en <a href="mailto:@@EMAIL@@">@@EMAIL@@</a>.||I use your email address to reply, and the message stays in my Gmail inbox. If you want it deleted, ask me at <a href="mailto:@@EMAIL@@">@@EMAIL@@</a>.]]</p>"""

SUPPORT = """<h1>[[Apoya el proyecto||Support the project]]</h1>
<p>[[AgentCheck es gratis. Si te ha servido, puedes ayudar a mantenerlo con la cantidad que quieras, en ETH o USDC.||AgentCheck is free. If it helped you, you can help keep it running with any amount, in ETH or USDC.]]</p>
<div class="give">
@@QR@@
<div><h2 style="margin:0 0 .6rem">[[Dirección en la red Base||Address on the Base network]]</h2>
<code id="wallet">@@WALLET@@</code>
<button type="button" id="copy">[[Copiar la dirección||Copy address]]</button></div>
</div>
<p class="warn">[[Envía solo ETH o USDC, y por la red <b>Base</b>. Lo que llegue por otra red o en otra moneda se puede perder.||Send only ETH or USDC, and only on the <b>Base</b> network. Anything sent on another network or in another currency may be lost.]]</p>
<p>[[Antes de enviar, comprueba que la dirección de tu wallet es igual a la de esta página. Los envíos no se pueden deshacer.||Before sending, check that the address in your wallet matches the one on this page. Transfers can't be undone.]]</p>
<p>[[Es una donación: no compra nada ni cambia la nota de nadie. Los envíos quedan a la vista de todos en la cadena.||This is a donation: it doesn't buy anything or change anyone's score. Transfers are visible to everyone on the chain.]] <a href="https://basescan.org/address/@@WALLET@@">[[Ver la dirección en BaseScan||See the address on BaseScan]]</a>.</p>
<script>
document.getElementById("copy").addEventListener("click", async event => {
  const button = event.currentTarget;
  try { await navigator.clipboard.writeText(document.getElementById("wallet").textContent); button.textContent = "[[Copiada||Copied]]"; }
  catch { button.textContent = "[[No se ha podido copiar||Couldn't copy]]"; }
  setTimeout(() => button.textContent = "[[Copiar la dirección||Copy address]]", 1800);
});
</script>"""

MISSING = """<div class="squares" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
<h1>[[Esta página no lleva a ningún sitio||This page leads nowhere]]</h1>
<p>[[Error 404: la dirección no existe o ha cambiado.||Error 404: the address doesn't exist or has changed.]]</p>
<a class="go" href="/?lang=@@LANG@@">[[Ir al inicio||Go to the home page]]</a><a class="go" href="/docs?lang=@@LANG@@">[[Ver la documentación||Read the documentation]]</a>"""


def fill(template: str, english: bool, values: dict[str, str]) -> str:
    """Elige el idioma y pone los valores. Los valores pueden llevar otros dentro si van antes."""
    page = re.sub(r"\[\[(.*?)\|\|(.*?)\]\]", lambda m: m[2 if english else 1], template)
    for key, value in values.items():
        page = page.replace(f"@@{key}@@", value)
    return page


def common(settings: Settings, logo: str, english: bool, path: str, title: str, about: str) -> dict[str, str]:
    """Las piezas compartidas, listas para fill()."""
    lang = "en" if english else "es"
    values = {
        "TITLE": html.escape(title), "ABOUT": html.escape(about), "LOGO": logo, "PATH": path, "LANG": lang,
        "HOME": "" if path == "/" else f"/?lang={lang}", "URL": html.escape(settings.public_url),
        "EMAIL": EMAIL, "X_USER": X_USER, "GITHUB": GITHUB,
    }
    parts = {"HEAD": HEAD, "HEADER": HEADER, "FOOTER": FOOTER}
    parts = {key: fill(part.replace("@@@X_USER@@", "@" + X_USER), english, values) for key, part in parts.items()}
    return {"BASE": BASE_CSS, **parts, **values}


def privacy(settings: Settings, logo: str, english: bool = False) -> str:
    title, about = (
        ("Privacy | AgentCheck", "What AgentCheck does with your data: no cookies, and inspections aren't stored.") if english
        else ("Privacidad | AgentCheck", "Qué hace AgentCheck con tus datos: sin cookies y sin guardar las inspecciones.")
    )
    values = common(settings, logo, english, "/privacy", title, about)
    return fill(SIMPLE.replace("@@BODY@@", PRIVACY), english, values)


def _qr() -> str:
    rows = [int(row, 16) for row in WALLET_QR.split()]
    side = len(rows)
    path = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(rows) for x in range(side) if row >> (side - 1 - x) & 1)
    return (f'<svg viewBox="-4 -4 {side + 8} {side + 8}" role="img" aria-label="QR: {WALLET}" shape-rendering="crispEdges">'
            f'<path fill="#000" d="{path}"/></svg>')


def support(settings: Settings, logo: str, english: bool = False) -> str:
    title, about = (
        ("Support AgentCheck", "Help keep AgentCheck free with a donation in ETH or USDC on the Base network.") if english
        else ("Apoya AgentCheck", "Ayuda a que AgentCheck siga siendo gratis con una donación en ETH o USDC por la red Base.")
    )
    values = common(settings, logo, english, "/support", title, about)
    return fill(SIMPLE.replace("@@BODY@@", SUPPORT), english, {"QR": _qr(), "WALLET": WALLET, **values})


def missing(settings: Settings, logo: str, english: bool = False) -> str:
    title = "Page not found | AgentCheck" if english else "Página no encontrada | AgentCheck"
    values = common(settings, logo, english, "/", title, title)
    values["HEAD"] = re.sub(r'<link rel="(canonical|alternate)".*\n', "", values["HEAD"]) + '\n<meta name="robots" content="noindex">'
    values["HEADER"] = values["HEADER"].replace('href="#', f'href="/?lang={values["LANG"]}#').replace(
        f'href="/?lang={values["LANG"]}#main"', 'href="#main"')
    values["FOOTER"] = values["FOOTER"].replace('href="#', f'href="/?lang={values["LANG"]}#')
    return fill(SIMPLE.replace("@@BODY@@", MISSING), english, values)


def sitemap(settings: Settings) -> str:
    urls = "".join(
        f"<url><loc>{html.escape(settings.public_url)}{path}?lang={lang}</loc></url>" for path in PAGES for lang in ("es", "en")
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'


def _png(width: int, height: int, boxes: list[tuple[int, int, int, int, str]]) -> bytes:
    """PNG hecho de rectángulos (x, y, ancho, alto, color), sin librerías de imagen."""
    rows = [bytearray(width * 3) for _ in range(height)]
    for x, y, w, h, color in boxes:
        x0, x1 = max(0, x), min(width, x + w)
        for row in rows[max(0, y):max(0, y + h)]:
            row[x0 * 3:x1 * 3] = bytes.fromhex(color) * (x1 - x0)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    raw = b"".join(b"\0" + row for row in rows)
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def _mark(x: int, y: int, side: int) -> list[tuple[int, int, int, int, str]]:
    """El logo: cinco cuadros blancos en forma de visto bueno sobre azul."""
    cell = side * 10 // 64
    left, top = x + (side - 5 * cell) // 2, y + (side - 4 * cell) // 2
    steps = ((0, 2), (1, 3), (2, 2), (3, 1), (4, 0))
    return [(x, y, side, side, "3f649c")] + [(left + c * cell, top + r * cell, cell, cell, "ffffff") for c, r in steps]


def icon() -> bytes:
    return _png(180, 180, _mark(0, 0, 180))


def card() -> bytes:
    """Imagen que sale al compartir el enlace: el campo de agentes con el logo en medio."""
    boxes = [(0, 0, 1200, 630, "e8eef5")]
    for row in range(21):
        for col in range(40):
            near = max(abs(col - 19.5) / 1.5, abs(row - 10)) < 9
            color = ("d98790" if near else "e3c3cb") if (row * 2 + col) % 5 == 0 else ("a9bdd6" if near else "ccd8e6")
            boxes.append((col * 30 + 9, row * 30 + 9, 12, 12, color))
    return _png(1200, 630, boxes + [(420, 150, 360, 330, "e8eef5")] + _mark(465, 180, 270))
