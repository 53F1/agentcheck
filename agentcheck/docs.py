"""Documentación de la API en /docs, en español e inglés.

En la plantilla, [[texto||text]] es un texto en los dos idiomas y @@CLAVE@@ un valor.
"""

from __future__ import annotations

import html
import json
import re

from .config import Settings
from .page import BASE_CSS, EMAIL

# Respuesta real del 18-12-2026, para que se vea el formato antes de probar nada.
EXAMPLE = {
    "url": "https://example.com/", "checked_at": "2026-12-18T23:54:22+00:00", "reachable": True,
    "ip": "104.20.23.154", "dns_ms": 6.3, "tcp_ms": 2.1,
    "tls": {"valid": True, "version": "TLSv1.3", "expires_at": "2027-02-22T23:53:08+00:00", "days_left": 65},
    "http_status": 200, "total_ms": 211.4, "error": None, "score": 100,
    "report_hash": "0xe0bb41638de4592539d9c09e2101cbb3356e347c4e4bf5d9097c8fb11dbe4b79",
}

# Archivo con fallos a propósito para probar el validador.
BROKEN = {
    "type": "https://eips.ethereum.org/EIPS/eip-8004#registration-v1",
    "name": "Mi agente", "description": "", "image": "https://example.com/logo.png",
    "endpoints": [{"name": "web", "endpoint": "https://example.com/"}],
    "x402Support": False, "active": "true", "registrations": [],
}

TEMPLATE = r"""<!doctype html>
<html lang="[[es||en]]">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>[[API de AgentCheck: documentación||AgentCheck API: documentation]]</title>
<meta name="description" content="[[Inspecciona agentes y APIs desde tu código: una petición y recibes una nota de 0 a 100.||Inspect agents and APIs from your code: one request gets you a score from 0 to 100.]]">
<meta name="theme-color" content="#e8eef5">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<link rel="alternate" hreflang="es" href="@@URL@@/docs?lang=es">
<link rel="alternate" hreflang="en" href="@@URL@@/docs?lang=en">
<style>
@@BASE@@
h1{font-size:clamp(2.3rem,4.6vw,3.4rem)}
.lead{color:var(--soft);max-width:36rem;margin:1.2rem 0 0}
.top{padding-block:clamp(1.5rem,4vw,3rem) clamp(2.5rem,5vw,4rem)}
.part{padding-block:clamp(3rem,6vw,5rem)}
.part:nth-of-type(odd){background:#f8fafc}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:2.5rem clamp(2.5rem,6vw,5rem);align-items:start}
h2{font-size:clamp(1.7rem,3.2vw,2.35rem)}
h3{margin:2.5rem 0 .9rem;font-size:1.25rem;font-weight:600;line-height:1.3}
.part p{color:var(--soft);margin-top:1rem;max-width:36rem}
.route{font:1rem/1.5 var(--mono);color:var(--blue);margin-bottom:.7rem;overflow-wrap:anywhere}
code{font-family:var(--mono);font-size:.85em;overflow-wrap:anywhere}

/* Panel para probar */
.box{background:var(--paper);border:1px solid var(--line);border-radius:.6rem;overflow:hidden}
.box form{display:flex;gap:.35rem;padding:.35rem;border-bottom:1px solid var(--line)}
input,textarea{flex:1;min-width:0;width:100%;border:0;background:none;color:var(--ink);font:inherit;padding:.6rem .8rem}
textarea{display:block;font:.9rem/1.6 var(--mono);height:20rem;resize:vertical;padding:1rem 1.15rem}
input:focus,textarea:focus{outline:2px solid var(--blue);outline-offset:-2px;border-radius:.4rem}
.go{border:0;border-radius:.4rem;background:var(--blue);color:#fff;padding:.6rem 1.25rem;transition:background .3s}
.go:hover{background:#34548a}.go:disabled{cursor:progress;background:#6f87ac}
.bar{display:flex;align-items:center;flex-wrap:wrap;gap:.2rem 1.1rem;padding:.6rem 1.15rem;font-size:1rem;color:var(--soft)}
.bar button{background:none;border:0;padding:.15rem 0;color:var(--soft);border-bottom:2px solid transparent}
.bar button:hover{color:var(--ink)}
.bar [aria-pressed=true]{color:var(--ink);border-color:var(--blue)}
.bar .end{margin-left:auto;color:var(--blue)}
.bar .go,.bar .go:hover{background:var(--blue);color:#fff;border:0;padding:.45rem 1.1rem}.bar .go:hover{background:#34548a}
pre{margin:0;padding:.3rem 1.15rem 1.1rem;overflow-x:auto;font:.875rem/1.7 var(--mono);color:var(--ink)}
.out{border-top:1px solid var(--line);background:#fbfcfe}
.out pre{padding-inline:0}
.line{display:block;padding-inline:1.15rem;width:max-content;min-width:100%;transition:background .2s}
#result .line{width:auto;white-space:pre-wrap;overflow-wrap:anywhere}
.line.on{background:#dce7f4}
.k{color:#34568c}.s{color:#2d7358}.n{color:#8a5a1c}
.note b{color:var(--ink);font-weight:600}
.note.ok b{color:var(--g)}.note.warn b{color:var(--o)}.note.bad b{color:var(--r)}

/* Cien puntos en fila, como el círculo de la portada */
.points{display:flex;align-items:end;gap:1px;height:2.6rem;margin:.2rem 1.15rem .9rem}
.points i{flex:1;min-width:0;height:100%;border-radius:1px;background:var(--c);transition:height .5s,background .5s}
.points i.lost{height:35%;background:#cf4450}
.points i.wait{height:20%;background:#a3b8d3}

dl{margin:0}
.fields div{display:grid;grid-template-columns:8.2rem minmax(0,1fr);gap:1rem;padding:.6rem .6rem;margin-inline:-.6rem;border-radius:.4rem;line-height:1.45}
.fields div:hover{background:#dce7f4}
dt{font:.9rem/1.6 var(--mono)}
dd{margin:0;color:var(--soft);font-size:1.0625rem}
.rules{display:grid;grid-template-columns:1fr 1fr;gap:1.2rem 1.5rem}
.rules div{padding-left:.9rem;border-left:3px solid var(--c);line-height:1.4}
.rules dt{font:600 1.1875rem/1.4 var(--sans)}
.rules dt span{font-weight:400;color:var(--soft)}
.codes div{grid-template-columns:3.5rem minmax(0,1fr)}
.codes div:hover{background:none}
.try{font-size:1.0625rem}
.try button{background:none;border:0;padding:0;color:var(--blue);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.2em}
footer{padding-block:2rem 2.5rem;display:flex;flex-wrap:wrap;gap:.6rem 2rem;font-size:1.0625rem}
footer span{margin-right:auto;color:var(--soft)}
@media(max-width:58rem){.two{grid-template-columns:minmax(0,1fr)}}
@media(max-width:40rem){nav{gap:.85rem;font-size:1rem}nav .logo{font-size:1.0625rem;gap:.45rem}.fields div{grid-template-columns:minmax(0,1fr);gap:0}.codes div{grid-template-columns:3rem minmax(0,1fr)}.rules{column-gap:1rem}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
</style>
</head>
<body>
<header class="w">
<nav><a class="logo" href="/?lang=@@LANG@@">@@LOGO@@AgentCheck</a><a href="/?lang=@@LANG@@">[[Inicio||Home]]</a><a href="/?lang=@@LANG@@#contacto">[[Contacto||Contact]]</a>@@SWITCH@@</nav>
</header>
<main>
<div class="w top">
<h1>[[Inspecciona desde tu código||Inspect from your code]]</h1>
<p class="lead">[[Envías una dirección y recibes una nota de 0 a 100 con todo lo que se ha medido.||Send an address and get back a score from 0 to 100 with everything that was measured.]] @@PRICE@@</p>
</div>

<section class="part" id="check"><div class="w two">
<div>
<div class="route">POST /v1/check</div>
<h2>[[Inspeccionar una dirección||Inspect an address]]</h2>
<p>[[Cambia la dirección del panel y envíala: verás la respuesta real. El código se actualiza solo para que puedas copiarlo.||Change the address in the panel and send it to see the real response. The code updates itself so you can copy it.]]</p>
<h3>[[Qué devuelve||What you get back]]</h3>
<dl class="fields" id="fields">
<div data-f="score"><dt>score</dt><dd>[[La nota, de 0 a 100.||The score, from 0 to 100.]]</dd></div>
<div data-f="reachable"><dt>reachable</dt><dd>[[Si acepta conexiones.||Whether it accepts connections.]]</dd></div>
<div data-f="http_status"><dt>http_status</dt><dd>[[El código que responde. <code>null</code> si no contesta.||The status code it answers with. <code>null</code> if there is no answer.]]</dd></div>
<div data-f="tls"><dt>tls</dt><dd>[[El certificado: si es válido y cuántos días le quedan. <code>null</code> si no se pudo mirar o la dirección es <code>http://</code>.||The certificate: whether it is valid and how many days are left. <code>null</code> if it couldn't be read or the address is <code>http://</code>.]]</dd></div>
<div data-f="dns_ms tcp_ms total_ms"><dt>*_ms</dt><dd>[[Milisegundos hasta encontrar el servidor, en conectar y en total.||Milliseconds to find the server, to connect, and in total.]]</dd></div>
<div data-f="error"><dt>error</dt><dd>[[Qué ha fallado, o <code>null</code>.||What went wrong, or <code>null</code>. The text is in Spanish, so rely on the other fields in your code.]]</dd></div>
<div data-f="url checked_at ip"><dt>url, ip…</dt><dd>[[Qué se miró, cuándo y en qué servidor.||What was inspected, when, and on which server.]]</dd></div>
<div data-f="report_hash"><dt>report_hash</dt><dd>[[Huella del informe. Si alguien cambia un dato, deja de coincidir.||Fingerprint of the report. If anyone changes a value, it no longer matches.]]</dd></div>
</dl>
</div>
<div class="box">
<form id="form"><input id="url" value="https://example.com/" aria-label="[[Dirección que quieres inspeccionar||Address to inspect]]" inputmode="url" autocapitalize="off" spellcheck="false" maxlength="2048" required><button class="go" id="go">[[Enviar||Send]]</button></form>
<div class="bar" id="langs"><button type="button" data-code="curl" aria-pressed="true">curl</button><button type="button" data-code="powershell" aria-pressed="false">PowerShell</button><button type="button" data-code="python" aria-pressed="false">Python</button><button type="button" data-code="node" aria-pressed="false">Node.js</button><button type="button" class="end" id="copy">[[Copiar||Copy]]</button></div>
<pre id="code" tabindex="0"></pre>
<div class="out">
<div class="bar note" id="note" role="status">[[Respuesta de ejemplo||Sample response]]</div>
<div class="points" id="points" aria-hidden="true"></div>
<pre id="reply" tabindex="0"></pre>
</div>
</div>
</div></section>

<section class="part" id="score"><div class="w two">
<div>
<h2>[[Cómo se calcula la nota||How the score works]]</h2>
<p>[[Son reglas fijas: con los mismos datos, cualquiera obtiene la misma nota.||The rules are fixed: given the same data, anyone gets the same score.]]</p>
</div>
<dl class="rules">
<div style="--c:#34568c"><dt>[[Conexión||Connection]] <span>40</span></dt><dd>[[Acepta la conexión. Si no, la nota es 0.||It accepts the connection. If not, the score is 0.]]</dd></div>
<div style="--c:#4579b4"><dt>[[Respuesta||Response]] <span>30</span></dt><dd>[[Código menor que 400. Con un 4xx, 10 puntos; con un 5xx, ninguno.||Status below 400. A 4xx earns 10 points, a 5xx none.]]</dd></div>
<div style="--c:#4c97b3"><dt>[[Certificado||Certificate]] <span>20</span></dt><dd>[[Válido y con 14 días o más por delante. Si le quedan menos, 10 puntos.||Valid with 14 days or more left. With fewer, 10 points.]]</dd></div>
<div style="--c:#55a597"><dt>[[Velocidad||Speed]] <span>10</span></dt><dd>[[Menos de 1 segundo en total. Menos de 3, 5 puntos.||Under 1 second in total. Under 3, 5 points.]]</dd></div>
</dl>
</div></section>

<section class="part" id="validate"><div class="w two">
<div>
<div class="route">POST /v1/validate-registration</div>
<h2>[[Revisar un archivo de registro||Check a registration file]]</h2>
<p>[[Comprueba que el archivo de tu agente sigue el formato de ERC-8004 antes de publicarlo. Es gratis.||Make sure your agent's file follows the ERC-8004 format before you publish it. It's free.]]</p>
<p>[[<code>errors</code> son fallos que hay que corregir. <code>warnings</code> son consejos. Si no hay errores, <code>valid</code> es <code>true</code>.||<code>errors</code> are problems you need to fix. <code>warnings</code> are advice. With no errors, <code>valid</code> is <code>true</code>. The messages are in Spanish.]]</p>
<p>[[Solo revisa el formato: no visita las direcciones ni consulta la cadena.||It only checks the format: it doesn't visit the addresses or look anything up on the chain.]]</p>
<p class="try">[[Prueba con||Try]] <button type="button" id="broken">[[un archivo con fallos||a file with mistakes]]</button> [[o con||or]] <button type="button" id="ours">[[el de AgentCheck||AgentCheck's own]]</button>.</p>
</div>
<div class="box">
<textarea id="doc" aria-label="[[Archivo de registro en JSON||Registration file as JSON]]" spellcheck="false"></textarea>
<div class="out">
<div class="bar"><span class="note" id="verdict" role="status">[[Edítalo o pega el tuyo.||Edit it or paste your own.]]</span><button type="button" class="go end" id="validate-go">[[Revisar||Check]]</button></div>
<pre id="result" tabindex="0" hidden></pre>
</div>
</div>
</div></section>

<section class="part" id="limits"><div class="w two">
<div>
<h2>[[Límites y errores||Limits and errors]]</h2>
<p>@@RATE@@</p>
<p>[[Solo direcciones públicas, con <code>http://</code> o <code>https://</code> y en los puertos 80 y 443. No se siguen las redirecciones: un 301 se devuelve tal cual.||Public addresses only, with <code>http://</code> or <code>https://</code>, on ports 80 and 443. Redirects aren't followed: a 301 is returned as it is.]]</p>
<p>[[Que una web esté caída no es un error de la API: recibes un 200 con nota baja.||A site being down is not an API error: you get a 200 with a low score.]]</p>
<p>[[Llámala desde tu servidor. Los navegadores bloquean las peticiones hechas desde otras webs.||Call it from your server. Browsers block requests made from other websites.]]</p>
</div>
<dl class="fields codes">
<div><dt>400</dt><dd>[[Dirección no permitida. El motivo va en <code>detail</code>.||Address not allowed. The reason is in <code>detail</code>.]]</dd></div>
@@PAID@@<div><dt>411</dt><dd>[[Falta la cabecera <code>Content-Length</code>.||The <code>Content-Length</code> header is missing.]]</dd></div>
<div><dt>413</dt><dd>[[La petición pasa de 64 KB.||The request is over 64 KB.]]</dd></div>
<div><dt>422</dt><dd>[[El JSON está mal escrito o falta <code>url</code>.||The JSON is malformed or <code>url</code> is missing.]]</dd></div>
<div><dt>429</dt><dd>[[Demasiadas peticiones. Espera los segundos que indica <code>Retry-After</code>.||Too many requests. Wait for the number of seconds in <code>Retry-After</code>.]]</dd></div>
<div><dt>503</dt><dd>[[Hay muchas inspecciones a la vez. Repite en unos segundos.||Many inspections are running at once. Try again in a few seconds.]]</dd></div>
</dl>
</div></section>
</main>
<footer class="w"><span>[[¿Dudas?||Questions?]] <a href="mailto:@@EMAIL@@">@@EMAIL@@</a></span><a href="/openapi.json">OpenAPI</a><a href="/agent-registration.json">[[Archivo de registro||Registration file]]</a><a href="/health">[[Estado||Status]]</a></footer>
<script>
const $ = id => document.getElementById(id);
const base = @@BASEURL@@, example = @@EXAMPLE@@, broken = @@BROKEN@@;

// JSON con colores, una línea por <span>. Solo textContent: los datos vienen de fuera.
function show(target, data) {
  const lines = JSON.stringify(data, null, 2).split("\n");
  let parent = "";
  target.replaceChildren(...lines.map(text => {
    const line = document.createElement("span");
    line.className = "line";
    const key = /^( *)"([^"]+)":/.exec(text);
    if (key && key[1].length === 2) parent = key[2];
    line.dataset.key = /^[{}]/.test(text) ? "" : parent;
    for (const part of text.match(/"(?:[^"\\]|\\.)*"|[^"]+/g) || []) {
      const span = document.createElement("span");
      const isKey = key && line.textContent.trim() === "";
      span.className = part[0] === '"' ? (isKey ? "k" : "s") : /\d|true|false|null/.test(part) ? "n" : "";
      span.textContent = part;
      line.append(span);
    }
    return line;
  }));
}

const rules = [ [40, "#34568c"], [30, "#4579b4"], [20, "#4c97b3"], [10, "#55a597"] ];
for (const [count, color] of rules)
  for (let i = 0; i < count; i++) {
    const line = document.createElement("i");
    line.style.setProperty("--c", color);
    $("points").append(line);
  }
// Mismas reglas que score() en checker.py.
function points(r) {
  const s = r.http_status, t = r.tls;
  const won = [r.reachable ? 40 : 0, s === null || s >= 500 ? 0 : s < 400 ? 30 : 10,
    !t || !t.valid ? 0 : t.days_left >= 14 ? 20 : 10,
    s === null ? 0 : r.total_ms < 1000 ? 10 : r.total_ms < 3000 ? 5 : 0];
  let at = 0;
  rules.forEach(([count], n) => { for (let i = 0; i < count; i++) $("points").children[at++].className = i < won[n] ? "" : "lost"; });
}
function note(target, tone, strong, rest) {
  const b = document.createElement("b");
  b.textContent = strong;
  target.classList.remove("ok", "warn", "bad");
  if (tone) target.classList.add(tone);
  target.replaceChildren(b, rest || "");
}

let code = "curl";
const snippets = {
  curl: body => `curl ${base}/v1/check \\\n  -H "Content-Type: application/json" \\\n  -d '${body.replaceAll("'", "'\\''")}'`,
  powershell: body => `Invoke-RestMethod ${base}/v1/check \`\n  -Method Post -ContentType "application/json" \`\n  -Body '${body.replaceAll("'", "''")}'`,
  python: (body, url) => `import requests\n\nr = requests.post(\n    "${base}/v1/check",\n    json={"url": ${url}},\n    timeout=60,\n)\nr.raise_for_status()\nprint(r.json()["score"])`,
  node: (body, url) => `const res = await fetch("${base}/v1/check", {\n  method: "POST",\n  headers: {"Content-Type": "application/json"},\n  body: JSON.stringify({url: ${url}}),\n});\nif (!res.ok) throw new Error(await res.text());\nconsole.log((await res.json()).score);`,
};
const address = () => {
  const url = $("url").value.trim();
  return !url || /^[a-z][a-z0-9+.-]*:\/\//i.test(url) ? url : "https://" + url;
};
function write() {
  const url = JSON.stringify(address());
  $("code").textContent = snippets[code](`{"url": ${url}}`, url);
}
$("url").addEventListener("input", write);
$("langs").addEventListener("click", event => {
  const b = event.target.closest("[data-code]");
  if (!b) return;
  code = b.dataset.code;
  for (const other of document.querySelectorAll("[data-code]")) other.setAttribute("aria-pressed", other === b);
  write();
});
$("copy").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText($("code").textContent); $("copy").textContent = "[[Copiado||Copied]]"; }
  catch { $("copy").textContent = "[[No se ha podido copiar||Couldn't copy]]"; }
  setTimeout(() => $("copy").textContent = "[[Copiar||Copy]]", 1800);
});

const offline = "[[No hay conexión con AgentCheck||Can't reach AgentCheck]]";
async function post(path, body) {
  const start = performance.now();
  const res = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body});
  return {ok: res.ok, status: res.status, data: await res.json().catch(() => ({})), ms: Math.round(performance.now() - start)};
}
$("form").addEventListener("submit", async event => {
  event.preventDefault();
  $("go").disabled = true;
  note($("note"), "", "[[Inspeccionando…||Inspecting…]]");
  for (const line of $("points").children) line.className = "wait";
  try {
    const r = await post("/v1/check", JSON.stringify({url: address()}));
    note($("note"), r.ok ? "ok" : "bad", String(r.status), r.ok ? ` [[en||in]] ${r.ms} ms, [[nota||score]] ${r.data.score}` : "");
    show($("reply"), r.data);
    if (r.ok) points(r.data);
  } catch { note($("note"), "bad", offline); }
  $("go").disabled = false;
});

$("fields").addEventListener("pointerover", event => {
  const row = event.target.closest("[data-f]"), keys = row ? row.dataset.f.split(" ") : [];
  for (const line of $("reply").children) line.classList.toggle("on", keys.includes(line.dataset.key));
});
$("fields").addEventListener("pointerleave", () => { for (const line of $("reply").children) line.classList.remove("on"); });

async function validate() {
  let body;
  try { body = JSON.stringify(JSON.parse($("doc").value)); }
  catch { $("result").hidden = true; return note($("verdict"), "bad", "[[No es JSON válido||Not valid JSON]]"); }
  $("validate-go").disabled = true;
  try {
    const r = await post("/v1/validate-registration", body);
    const d = r.data, count = (n, one, many) => n + " " + (n === 1 ? one : many);
    if (!r.ok) note($("verdict"), "bad", String(r.status));
    else note($("verdict"), !d.valid ? "bad" : d.warnings.length ? "warn" : "ok", d.valid ? "[[Válido||Valid]]" : "[[No es válido||Not valid]]",
      ": " + count(d.errors.length, "[[error||error]]", "[[errores||errors]]") + ", " + count(d.warnings.length, "[[aviso||warning]]", "[[avisos||warnings]]"));
    show($("result"), d);
    $("result").hidden = false;
  } catch { note($("verdict"), "bad", offline); }
  $("validate-go").disabled = false;
}
const load = data => $("doc").value = JSON.stringify(data, null, 2);
$("validate-go").addEventListener("click", validate);
$("broken").addEventListener("click", () => { load(broken); validate(); });
$("ours").addEventListener("click", async () => {
  try { load(await (await fetch("/agent-registration.json")).json()); } catch { return note($("verdict"), "bad", offline); }
  validate();
});

load(broken);
write();
show($("reply"), example);
</script>
</body>
</html>
"""


def _js(value: object) -> str:
    """JSON que se puede meter dentro de <script> sin cerrarlo."""
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")


def render(settings: Settings, logo: str, english: bool = False) -> str:
    price = (
        f"[[Cuesta {settings.price} por inspección, con x402.||It costs {settings.price} per inspection, with x402.]]"
        if settings.x402_enabled else "[[Gratis, sin clave y sin registro.||Free, no key and no sign-up.]]"
    )
    paid = (
        "<div><dt>402</dt><dd>[[Falta el pago. Usa un cliente x402.||Payment required. Use an x402 client.]]</dd></div>\n"
        if settings.x402_enabled else ""
    )
    limit = settings.rate_limit_per_minute
    rate = (
        f"[[Hasta {limit} peticiones por minuto desde la misma conexión.||Up to {limit} requests per minute from the same connection.]]"
        if limit else "[[Sin límite de peticiones por minuto.||No limit on requests per minute.]]"
    )
    other, label = ("es", "ES, versión en español") if english else ("en", "EN, English version")
    page = TEMPLATE.replace("@@PRICE@@", html.escape(price)).replace("@@PAID@@", paid).replace("@@RATE@@", rate)
    page = re.sub(r"\[\[(.*?)\|\|(.*?)\]\]", lambda m: m[2 if english else 1], page)
    for key, value in {
        "BASE": BASE_CSS, "LOGO": logo, "EMAIL": EMAIL, "URL": html.escape(settings.public_url),
        "LANG": "en" if english else "es", "BASEURL": _js(settings.public_url),
        "EXAMPLE": _js(EXAMPLE), "BROKEN": _js({**BROKEN, "name": "My agent"} if english else BROKEN),
        "SWITCH": f'<a href="/docs?lang={other}" hreflang="{other}" lang="{other}" aria-label="{label}">{other.upper()}</a>',
    }.items():
        page = page.replace(f"@@{key}@@", value)
    return page
