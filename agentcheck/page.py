"""Página de inicio: un único HTML sin dependencias externas."""

from __future__ import annotations

import html

from .config import Settings
from .english import translate
from .layout import X_USER, common, fill

EXPLORERS = {"1": "etherscan.io", "11155111": "sepolia.etherscan.io",
             "8453": "basescan.org", "84532": "sepolia.basescan.org"}

# Muestra del 18-12-2026: 2.500 de los primeros 99.000 agentes de Base, en orden de registro.
# Un bit por agente; 1 = su dirección está vacía, apunta a localhost o a un ejemplo, o no es una dirección.
SAMPLE = (
    "007fffffef810000133ffffe1ffff135e7bd97a3ffffb3dffbfcfffffffffffffffffba60177feff3ffffffeffffff00fffffffff"
    "f043f8000008023e00000086000002004000000000000020000001000200000000000000000000019a80108600000000000020000"
    "00000000000000000000000000000018000007ffffffffffffffffffffffffffffff0000000000130000000000000000000000000"
    "040000800000000004180600004000000000040000080000000000400020000800000000000000000000000000000000000000000"
    "000000020000001000000000000000000000000000000000000008000000000000000000000000000000000000000000000000000"
    "008c0c3800000000000000000000000000000000000000000000000000000000000000400060000200000000000000000020"
)

PAGE = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@TITLE@@</title>
<meta name="description" content="@@ABOUT@@">
@@HEAD@@
<style>
@@BASE@@

.hero{display:grid;align-items:center;grid-template-columns:minmax(0,1fr) minmax(0,28rem);gap:clamp(2.5rem,7vw,6.5rem);padding-block:clamp(1.5rem,5vw,4rem) 5rem}
h1{font-size:clamp(2.5rem,5vw,3.75rem)}
.lead{color:var(--soft);max-width:30rem;margin:1.4rem 0 2rem}
form{display:flex;gap:.35rem;padding:.35rem;background:var(--paper);border:1px solid var(--line);border-radius:.6rem;max-width:34rem;transition:border-color .3s}
input{flex:1;min-width:0;border:0;background:none;color:var(--ink);font:inherit;padding:.7rem .9rem;outline:0}
input::placeholder{color:var(--soft)}
form:focus-within{border-color:var(--blue);box-shadow:0 0 0 1px var(--blue)}
#go{border:0;border-radius:.4rem;background:var(--btn);color:#fff;padding:.7rem 1.35rem;transition:background .3s}
#go:hover{background:var(--btn2)}
#go:disabled{cursor:progress;background:var(--btn3)}
.try{margin-top:1.1rem;max-width:33rem;color:var(--soft);font-size:1.0625rem}
.try button{background:none;border:0;padding:0;color:var(--blue);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.2em}
.try button:hover,.also button:hover{color:var(--ink)}

/* Fondo: un campo de agentes que la onda del círculo va inspeccionando */
body{position:relative}
#field{position:absolute;inset:0 0 auto;width:100%;z-index:-1;pointer-events:none;
-webkit-mask:radial-gradient(circle at 74% 40%,#000 22%,#0007 48%,#0004 80%);mask:radial-gradient(circle at 74% 40%,#000 22%,#0007 48%,#0004 80%)}

/* Círculo de cien líneas, una por punto */
.sheet{align-self:start;scroll-margin-top:1rem}
.dial{position:relative;width:min(100%,25rem);aspect-ratio:1;margin-inline:auto}
.dial canvas{position:absolute;inset:0;width:100%;height:100%}
.mid{position:absolute;inset:0;display:grid;place-content:center;text-align:center;pointer-events:none;line-height:1}
.mid b{font-size:clamp(4rem,17vw,5.5rem);font-weight:500;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.mid span{font-size:1.1875rem;margin-top:.45rem;color:var(--soft)}
.mid span.ok{color:var(--g)}.mid span.warn{color:var(--o)}.mid span.bad{color:var(--r)}
.name{text-align:center;margin:1rem 0 1.5rem;min-height:3.4rem}
.name h2{font-size:1.375rem;line-height:1.25;letter-spacing:0;overflow-wrap:anywhere}
#when{color:var(--soft);font-size:1.0625rem;line-height:1.4;margin-top:.2rem}
.tests{display:grid;grid-template-columns:1fr 1fr;gap:1rem 1.5rem}
.test{min-width:0;min-height:4.2rem;line-height:1.35;padding-left:.9rem;border-left:3px solid var(--c);transition:opacity .3s}
.tests:hover .test:not(:hover){opacity:.5}
.test b{font-weight:600}
.test .pts{color:var(--soft);margin-left:.4rem;font-variant-numeric:tabular-nums;white-space:nowrap}
.test p{color:var(--soft);font-size:1rem;overflow-wrap:anywhere}
.tip{margin-top:1.4rem;text-align:center;font-size:1rem;color:var(--soft)}
.tip a{color:inherit}
.tip a:hover{color:var(--ink)}
.ok{color:var(--g)}.warn{color:var(--o)}.bad{color:var(--r)}
[hidden]{display:none!important}

/* Datos */
.facts{background:var(--band);padding-block:clamp(3.5rem,7vw,5.5rem)}
.facts h2,.call h2,.faq h2{font-size:clamp(1.9rem,3.8vw,2.9rem);max-width:22ch}
.facts h2 em{font-style:normal;color:var(--r)}
.facts .intro{max-width:38rem;margin:1.1rem 0 2rem;color:var(--soft)}
#grid{display:block;width:100%;height:auto}
.key{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.3rem 2rem;margin-top:1rem;font-size:1rem;color:var(--soft)}
.key b{color:var(--r);font-weight:600;font-variant-numeric:tabular-nums}
.why{display:grid;grid-template-columns:repeat(3,1fr);gap:2.5rem;margin-top:2.75rem;color:var(--soft)}
.why strong{display:block;font-size:2.25rem;font-weight:500;line-height:1.1;margin-bottom:.3rem;color:var(--ink)}
code{font-family:var(--mono);font-size:.85em}

/* Preguntas */
.faq{padding-block:clamp(3.5rem,7vw,5.5rem)}
.faq .w{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:2rem clamp(2rem,6vw,5rem);align-items:start}
details{border-bottom:1px solid var(--line)}
summary{padding:1rem 2rem 1rem 0;cursor:pointer;font-weight:600;line-height:1.4;list-style:none;position:relative}
summary::-webkit-details-marker{display:none}
summary::after{content:"";position:absolute;right:.4rem;top:1.45rem;width:.55rem;height:.55rem;border:solid var(--soft);border-width:0 2px 2px 0;transform:rotate(45deg);transition:transform .25s}
[open]>summary::after{transform:translateY(.25rem) rotate(225deg)}
summary:hover{color:var(--blue)}
details p{color:var(--soft);padding-bottom:1.2rem;max-width:38rem}

/* Contacto */
.call{background:var(--band2);padding-block:clamp(3.5rem,7vw,5.5rem) 3rem}
.call p{max-width:34rem;margin-top:1.1rem;color:var(--soft)}
.mail{display:inline-block;margin-top:1.6rem;font-size:clamp(1.35rem,3.4vw,2.1rem);line-height:1.2}
.also{display:flex;flex-wrap:wrap;gap:.5rem 2rem;margin-top:.9rem}
.also button{background:none;border:0;padding:0;color:var(--blue);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.2em}
.mail:hover,.also a:hover{color:var(--ink)}
.tech{display:grid;grid-template-columns:1.3fr 1fr;gap:2.5rem 5rem;border-top:1px solid var(--line);margin-top:clamp(3rem,6vw,4.5rem);padding-top:2rem;font-size:1rem}
.tech>*{min-width:0}
.tech p{margin:0 0 .8rem}
pre{margin:0 0 .8rem;overflow-x:auto;font:.85rem/1.65 var(--mono);color:var(--ink)}

@media(max-width:58rem){#field{-webkit-mask:radial-gradient(circle at 50% 62%,#000 12rem,#0005 24rem);mask:radial-gradient(circle at 50% 62%,#000 12rem,#0005 24rem)}.hero{grid-template-columns:minmax(0,1fr);padding-bottom:4rem}.tech,.faq .w{grid-template-columns:minmax(0,1fr)}}
@media(max-width:40rem){form{flex-direction:column}.why{grid-template-columns:1fr;gap:1.5rem}.tests{column-gap:1rem}.test .pts{display:block;margin:0}}
</style>
</head>
<body>
<canvas id="field" aria-hidden="true"></canvas>
@@HEADER@@
<main id="main">
<div class="w hero">
<div>
<h1>¿Tu agente pasa la inspección?</h1>
<p class="lead">Puede llevar días caído sin que nadie te avise. Pon su dirección y mira qué funciona, qué falla y qué nota saca.</p>
<form id="form">
<input id="url" aria-label="Dirección de tu agente, API o web" placeholder="tu-agente.com" inputmode="url" autocapitalize="off" autocomplete="url" spellcheck="false" maxlength="2048" required>
<button id="go">Inspeccionar</button>
</form>
<p class="try">@@PRICE@@ ¿No tienes una a mano? Prueba con <button type="button" data-url="https://github.com/">una web sana</button>, <button type="button" data-url="https://expired.badssl.com/">un certificado caducado</button> o <button type="button" data-url="https://github.com/53F1/no-existe">una página que no existe</button>.</p>
</div>
<div class="sheet" id="sheet">
<div class="dial"><canvas id="dial" aria-hidden="true"></canvas><div class="mid" aria-hidden="true"><b id="score">100</b><span id="verdict">puntos en juego</span></div></div>
<div class="name" role="status"><h2 id="title">Cuatro pruebas, cien puntos</h2><div id="when">Cada línea del círculo es un punto.</div></div>
<div class="tests">
<div class="test" id="conn" style="--c:var(--c1)"><b>Conexión</b><span class="pts">40</span><p>¿Existe y acepta visitas?</p></div>
<div class="test" id="http" style="--c:var(--c2)"><b>Respuesta</b><span class="pts">30</span><p>¿Contesta sin errores?</p></div>
<div class="test" id="tls" style="--c:var(--c3)"><b>Certificado</b><span class="pts">20</span><p>¿Es válido y no caduca ya?</p></div>
<div class="test" id="speed" style="--c:var(--c4)"><b>Velocidad</b><span class="pts">10</span><p>¿Tarda menos de un segundo?</p></div>
</div>
<p class="tip">[[¿Te ha servido? Puedes <a href="/support?lang=es">apoyar el proyecto</a>.||Was this useful? You can <a href="/support?lang=en">support the project</a>.]]</p>
</div>
</div>

<section class="facts" id="datos"><div class="w">
<h2><em>1 de cada 5</em> agentes no lleva a ningún sitio.</h2>
<p class="intro">Miré la dirección que dieron 2.500 agentes al registrarse en Base. Cada cuadro es uno de ellos, por orden de llegada. En los rojos no hay nada que visitar.</p>
<canvas id="grid" role="img" aria-label="2.500 cuadros, uno por agente. 521 están en rojo."></canvas>
<div class="key"><span><b id="found">521</b> en rojo, de 2.500</span><span>Muestra al azar entre los primeros 99.000 agentes, 18 de diciembre de 2026</span></div>
<div class="why">
<p><strong>482</strong>dejaron la dirección en blanco.</p>
<p><strong>28</strong>pusieron algo que no es una dirección de internet. Hay varios <code>undefined</code>, un dibujo y hasta un programa en Python.</p>
<p><strong>11</strong>apuntan a un dominio de ejemplo o a <code>localhost</code>, el ordenador de quien los programó.</p>
</div>
</div></section>

<section class="faq" id="preguntas"><div class="w">
<h2>[[Preguntas frecuentes||Common questions]]</h2>
<div>
<details open><summary>[[¿Qué se comprueba?||What gets checked?]]</summary><p>[[Que la dirección exista y acepte conexiones, que responda sin errores, que su certificado sea válido y que no tarde demasiado. No se mira si el agente hace bien su trabajo.||That the address exists and accepts connections, answers without errors, has a valid certificate and doesn't take too long. It doesn't look at whether the agent does its job well.]]</p></details>
<details><summary>[[¿Qué es un agente ERC-8004?||What is an ERC-8004 agent?]]</summary><p>[[Un programa apuntado en un registro público de Ethereum o de una red compatible para que otros lo encuentren. Al apuntarse da una dirección con sus datos, y esa dirección puede dejar de funcionar.||A program listed in a public registry on Ethereum or a compatible network so that others can find it. When it signs up it gives an address with its details, and that address can stop working.]]</p></details>
<details><summary>[[¿Sirve para una web o una API normal?||Does it work for a regular website or API?]]</summary><p>[[Sí. Vale cualquier dirección pública que empiece por <code>http://</code> o <code>https://</code>.||Yes. Any public address starting with <code>http://</code> or <code>https://</code> will do.]]</p></details>
<details><summary>[[¿Cuánto cuesta?||How much does it cost?]]</summary><p>@@PRICE@@ @@RATE@@</p></details>
<details><summary>[[¿Puede molestar a la web que inspecciono?||Can it bother the site I inspect?]]</summary><p>[[No debería: cada inspección es una sola visita, no sigue enlaces y se identifica como AgentCheck.||It shouldn't: each inspection is a single visit, follows no links and identifies itself as AgentCheck.]]</p></details>
<details><summary>[[¿Se guarda lo que inspecciono?||Do you keep what I inspect?]]</summary><p>[[No. Ni las direcciones ni los resultados. Más detalles en <a href="/privacy?lang=es">Privacidad</a>.||No. Neither the addresses nor the results. More in <a href="/privacy?lang=en">Privacy</a>.]]</p></details>
<details><summary>[[¿Me avisa si mi agente se cae?||Will it tell me if my agent goes down?]]</summary><p>[[Todavía no: cada inspección la pides tú. Si te interesa, <a href="#contacto">escríbeme</a>.||Not yet: you ask for each inspection yourself. If you'd like that, <a href="#contacto">write to me</a>.]]</p></details>
</div>
</div></section>

<section class="call" id="contacto"><div class="w">
<h2>¿Tienes muchos agentes? Escríbeme.</h2>
<p>Cuéntame cuántos son y dónde están registrados, y vemos cuáles fallan. Te contesto yo, no un formulario.</p>
<a class="mail" href="mailto:@@EMAIL@@">@@EMAIL@@</a>
<div class="also"><button type="button" id="copy">Copiar el correo</button><a href="https://x.com/@@X_USER@@" rel="me noopener">@@@X_USER@@ en X</a></div>
<div class="tech">
<div><p>También puedes inspeccionar desde tu código:</p>
<pre tabindex="0">curl @@URL@@/v1/check \\
  -H "Content-Type: application/json" \\
  -d '{"url": "https://example.com/"}'</pre>
<a href="/docs?lang=@@LANG@@">Documentación de la API</a></div>
<div><p>@@IDENTITY@@</p></div>
</div>
</div></section>
</main>
@@FOOTER@@
<script>
const $ = id => document.getElementById(id);
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const ms = n => n < 1000 ? Math.round(n) + " ms" : (n / 1000).toFixed(1).replace(".", ",") + " s";
const tests = {conn: 40, http: 30, tls: 20, speed: 10}, texts = {};
const rgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
// Los colores salen del CSS, que cambia entre día y noche.
const css = name => getComputedStyle(document.documentElement).getPropertyValue("--" + name).trim();
let IDLE, BUSY, LOST, DOT, HUES;
function colors() {
  [IDLE, BUSY, LOST, DOT] = ["idle", "c1", "lost", "dot"].map(name => rgb(css(name)));
  HUES = Object.fromEntries(Object.keys(tests).map((id, i) => [id, rgb(css("c" + (i + 1)))]));
}
colors();

// Cada línea persigue su largo y su color, y por eso todo se mueve con suavidad.
const lines = [];
let angle = -Math.PI / 2 + .04;
for (const id in tests) {
  for (let i = 0; i < tests[id]; i++) {
    lines.push({id, angle, size: 0, tint: [...IDLE], alpha: 1, state: ""});
    angle += (2 * Math.PI - .32) / 100;
  }
  angle += .08;
  texts[id] = $(id).querySelector("p").textContent;
  $(id).addEventListener("pointerenter", () => { focus = id; wake(); });
  $(id).addEventListener("pointerleave", () => { focus = ""; wake(); });
}
const dial = $("dial"), ink = dial.getContext("2d");
let focus = "", mode = "idle", pointer = null, ripple = null, last = 0, frame = 0, visible = true;
const apart = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));

function target(line, t) {
  const a = line.angle;
  let size = .13 + .045 * Math.sin(a * 3 - t * 1.1) + .03 * Math.sin(a * 5 + t * .8), tint = IDLE;
  if (line.state) {
    size = line.state === "won" ? .27 + .018 * Math.sin(a * 4 - t * 1.4) : .09;
    tint = line.state === "won" ? HUES[line.id] : LOST;
  } else if (mode === "busy") {
    const behind = ((t * 3.4 - a) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI), glow = Math.exp(-behind * 1.5);
    size = .08 + .24 * glow;
    tint = IDLE.map((c, i) => c + (BUSY[i] - c) * glow);
  }
  if (pointer !== null) size += .085 * Math.exp(-((apart(a, pointer) / .3) ** 2));
  return [size, tint];
}
// Cuadros del fondo. Las ondas salen del centro del círculo.
const field = $("field"), soil = field.getContext("2d"), waves = [];
let nextWave = 0;
const wave = (now, color, force) => waves.push({now, color, force});
// Los renglones de texto, para no poner cuadros detrás.
let lanes = [], lanesAt = -1e9;
function measure(home) {
  lanes = [];
  for (const item of document.querySelectorAll("nav a, nav button, h1, .lead, .try, .name h2, #when, .test b, .test .pts, .test p, .tip")) {
    const range = document.createRange();
    range.selectNodeContents(item);
    for (const r of range.getClientRects())
      lanes.push([r.left - home.left - 12, r.top - home.top - 5, r.right - home.left + 12, r.bottom - home.top + 5]);
  }
}
function drawField(now) {
  const hero = document.querySelector(".hero"), scale = devicePixelRatio, step = 30;
  const width = field.clientWidth, height = hero.offsetTop + hero.offsetHeight;
  if (field.width !== Math.round(width * scale) || field.height !== Math.round(height * scale)) {
    field.style.height = height + "px";
    field.width = Math.round(width * scale);
    field.height = Math.round(height * scale);
  }
  if (!calm && now > nextWave) {
    wave(now, [104, 143, 196], mode === "busy" ? .9 : .65);
    nextWave = now + (mode === "busy" ? 1300 : 5200);
  }
  while (waves.length && now - waves[0].now > 7000) waves.shift();
  const box = dial.getBoundingClientRect(), home = field.getBoundingClientRect();
  const cx = box.left - home.left + box.width / 2, cy = box.top - home.top + box.height / 2;
  if (now - lanesAt > 300) { measure(home); lanesAt = now; }
  soil.setTransform(scale, 0, 0, scale, 0, 0);
  soil.clearRect(0, 0, width, height);
  for (let row = 0, y = step / 2; y < height; y += step, row++)
    for (let col = 0, x = step / 2; x < width; x += step, col++) {
      const far = Math.hypot(x - cx, y - cy);
      if (far < box.width * .48 || lanes.some(l => x > l[0] && x < l[2] && y > l[1] && y < l[3])) continue;
      let lift = 0, color = null;
      for (const w of waves) {
        const gap = (far - box.width * .48 - (now - w.now) * .21) / 62;
        const force = gap > 3 || gap < -3 ? 0 : Math.exp(-gap * gap) * w.force * Math.exp(-far / 900);
        if (force > lift) { lift = force; color = w.color; }
      }
      // Uno de cada cinco, siempre los mismos.
      const down = (row * 2 + col) % 5 === 0;
      const size = 5 + 7 * lift, tint = down && lift ? LOST : color || DOT;
      soil.fillStyle = "rgba(" + tint + "," + (.2 + .55 * lift) + ")";
      soil.fillRect(x - size / 2, y - size / 2, size, size);
    }
}
function render(now) {
  drawField(now);
  frame = 0;
  const t = calm ? 0 : now / 1000, ease = calm ? 1 : 1 - Math.exp(-Math.min(.05, (now - last) / 1000) * 8);
  last = now;
  const side = Math.round(dial.clientWidth * devicePixelRatio);
  if (dial.width !== side) dial.width = dial.height = side;
  const R = side / 2;
  ink.clearRect(0, 0, side, side);
  if (ripple) {
    const p = (now - ripple.start) / 1400;
    if (p >= 1) ripple = null;
    else {
      ink.globalAlpha = .28 * (1 - p) ** 2;
      ink.strokeStyle = ripple.color;
      ink.lineWidth = R * .02;
      ink.beginPath();
      ink.arc(R, R, R * (.56 + .42 * (1 - (1 - p) ** 3)), 0, 7);
      ink.stroke();
    }
  }
  ink.lineCap = "round";
  ink.lineWidth = R * .0235;
  for (const line of lines) {
    const [size, tint] = target(line, t), alpha = focus && focus !== line.id ? .22 : 1;
    line.size += (size - line.size) * ease;
    line.alpha += (alpha - line.alpha) * ease;
    line.tint = line.tint.map((c, i) => c + (tint[i] - c) * ease);
    const x = Math.cos(line.angle), y = Math.sin(line.angle), from = R * .6, to = R * (.6 + line.size);
    ink.globalAlpha = line.alpha;
    ink.strokeStyle = "rgb(" + line.tint.map(Math.round) + ")";
    ink.beginPath();
    ink.moveTo(R + x * from, R + y * from);
    ink.lineTo(R + x * to, R + y * to);
    ink.stroke();
  }
  ink.globalAlpha = 1;
  if (!calm) wake();
}
function wake() { if (visible && !frame) frame = requestAnimationFrame(render); }
new IntersectionObserver(seen => { visible = seen[0].isIntersecting; wake(); }).observe(field);
addEventListener("resize", wake);
dial.addEventListener("pointermove", e => {
  const box = dial.getBoundingClientRect();
  pointer = Math.atan2(e.clientY - box.top - box.height / 2, e.clientX - box.left - box.width / 2);
  wake();
});
dial.addEventListener("pointerleave", () => { pointer = null; wake(); });
wake();

function reset() {
  for (const line of lines) line.state = "";
  for (const id in tests) {
    $(id).querySelector(".pts").textContent = tests[id];
    $(id).querySelector("p").textContent = texts[id];
  }
}
function center(number, text, tone) {
  $("score").textContent = number;
  $("verdict").textContent = text;
  $("verdict").className = tone || "";
}
function say(title, note) { $("title").textContent = title; $("when").textContent = note; }

// Mismas reglas que score() en checker.py.
function grade(r) {
  const s = r.http_status, t = r.tls, days = t && t.days_left;
  return {
    conn: [r.reachable ? 40 : 0, r.reachable ? "Conecta en " + ms(r.tcp_ms) : r.error],
    http: [s === null || s >= 500 ? 0 : s < 400 ? 30 : 10,
      s === null ? (r.reachable && r.error ? r.error : "Sin respuesta")
      : s < 300 ? "Todo correcto (" + s + ")" : s < 400 ? "Redirige a otra dirección (" + s + ")"
      : s === 404 ? "Esa página no existe (404)" : s < 500 ? "Rechaza la visita (" + s + ")" : "Error del servidor (" + s + ")"],
    tls: [!t || !t.valid ? 0 : days >= 14 ? 20 : 10,
      !t ? (r.url.startsWith("http:") ? "No usa HTTPS" : "No se pudo comprobar") : !t.valid ? "No es válido"
      : "Válido, caduca en " + days + (days === 1 ? " día" : " días")],
    speed: [s === null ? 0 : r.total_ms < 1000 ? 10 : r.total_ms < 3000 ? 5 : 0,
      s === null ? "Nada que medir" : "Contesta en " + ms(r.total_ms)],
  };
}
// Reparte los puntos uno a uno mientras sube la nota.
function paint(r) {
  const result = grade(r), steps = [];
  for (const id in tests)
    lines.filter(line => line.id === id).forEach((line, i) => steps.push([line, i < result[id][0], i ? null : id]));
  return new Promise(done => {
    const start = performance.now();
    let at = 0, won = 0;
    const timer = setInterval(() => {
      const until = calm ? 100 : Math.min(100, (performance.now() - start) / 18);
      for (; at < until; at++) {
        const [line, good, id] = steps[at];
        line.state = good ? "won" : "lost";
        won += good;
        if (id) {
          $(id).querySelector(".pts").textContent = result[id][0] + " de " + tests[id];
          $(id).querySelector("p").textContent = result[id][1];
        }
      }
      center(won, "de 100");
      wake();
      if (at < 100) return;
      clearInterval(timer);
      const good = r.score >= 90, bad = r.score < 50;
      center(r.score, good ? "Pasa" : bad ? "No pasa" : "A revisar", good ? "ok" : bad ? "bad" : "warn");
      if (!calm) {
        ripple = {start: performance.now(), color: css(good ? "g" : bad ? "lost" : "o")};
        wave(performance.now(), good ? [72, 150, 120] : bad ? [207, 68, 80] : [203, 148, 68], .95);
        nextWave = performance.now() + 5200;
      }
      done();
    }, 20);
  });
}

let busy = false;
async function inspect(url) {
  if (busy) return;
  busy = true;
  if (!/^[a-z][a-z0-9+.-]*:\\/\\//i.test(url)) url = "https://" + url;
  const name = url.replace(/^https?:\\/\\//, "").replace(/\\/$/, "");
  $("go").disabled = true;
  reset();
  say(name, "Inspeccionando…");
  mode = "busy";
  nextWave = 0;
  center("", "");
  wake();
  if (matchMedia("(max-width: 58rem)").matches) $("sheet").scrollIntoView({behavior: calm ? "auto" : "smooth"});
  let report = null, problem = "";
  try {
    const res = await fetch("/v1/check", {method: "POST", headers: {"Content-Type": "application/json", "Accept-Language": document.documentElement.lang}, body: JSON.stringify({url})});
    const data = await res.json().catch(() => ({}));
    if (res.ok) report = data;
    else problem = res.status === 402 ? "Esta inspección es de pago: pídela desde la API con un cliente x402."
      : res.status === 429 ? "Demasiadas seguidas. Espera un minuto y repite."
      : typeof data.detail === "string" ? data.detail : "Revisa la dirección y repite.";
  } catch { problem = "No hay conexión con AgentCheck. Repite en un momento."; }
  mode = "idle";
  if (report) {
    await paint(report);
    const result = grade(report), weak = Object.keys(tests).filter(id => result[id][0] < tests[id]);
    say(name, weak.length ? "Conviene revisar: " + weak.map(id => $(id).querySelector("b").textContent.toLowerCase()).join(", ") + "." : "Todo en orden.");
  } else { center("–", "sin nota"); say("No se ha podido inspeccionar", problem); }
  $("go").disabled = false;
  busy = false;
}
$("form").addEventListener("submit", event => { event.preventDefault(); inspect($("url").value.trim()); });
for (const b of document.querySelectorAll("[data-url]"))
  b.addEventListener("click", () => { if (!busy) { $("url").value = b.dataset.url; inspect(b.dataset.url); } });

// Un cuadro por agente de la muestra.
const bits = [..."@@SAMPLE@@"].map(c => parseInt(c, 16).toString(2).padStart(4, "0")).join("");
const grid = $("grid"), pen = grid.getContext("2d");
let shown = bits.length;
function draw() {
  const [dead, fine, blank] = ["lost", "cell", "cell0"].map(css);
  const cols = grid.clientWidth < 700 ? 50 : 100, size = grid.clientWidth * devicePixelRatio / cols;
  grid.width = size * cols;
  grid.height = size * bits.length / cols;
  let found = 0;
  for (let i = 0; i < bits.length; i++) {
    const red = i < shown && bits[i] === "1";
    found += red;
    pen.fillStyle = red ? dead : i < shown ? fine : blank;
    pen.fillRect(i % cols * size, Math.floor(i / cols) * size, size * .8, size * .8);
  }
  $("found").textContent = found;
}
draw();
addEventListener("resize", draw);
addEventListener("themechange", () => { colors(); draw(); wake(); });
if (!calm) new IntersectionObserver((seen, watcher) => {
  if (!seen[0].isIntersecting) return;
  watcher.disconnect();
  const start = performance.now();
  const timer = setInterval(() => {
    shown = Math.min(bits.length, Math.round((performance.now() - start) / 3500 * bits.length));
    draw();
    if (shown === bits.length) clearInterval(timer);
  }, 30);
}, {threshold: .35}).observe(grid);

$("copy").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText("@@EMAIL@@"); $("copy").textContent = "Copiado"; }
  catch { $("copy").textContent = "No se ha podido copiar"; }
  setTimeout(() => $("copy").textContent = "Copiar el correo", 1800);
});
</script>
</body>
</html>
"""


def _identity(settings: Settings, english: bool) -> str:
    if settings.agent_id is None or not settings.agent_registry:
        return ("AgentCheck publishes its registration file in the ERC-8004 format." if english
                else "AgentCheck publica su archivo de registro con el formato del estándar ERC-8004.")
    _, chain, contract = settings.agent_registry.split(":")
    name = f"{'agent' if english else 'agente'} {settings.agent_id}"
    if chain in EXPLORERS:
        link = f"https://{EXPLORERS[chain]}/nft/{contract}/{settings.agent_id}"
        name = f'<a href="{html.escape(link)}">{name}</a>'
    testnet = chain in ("11155111", "84532")
    if english:
        return f"AgentCheck is registered too: it's ERC-8004 {name}{', on a test network' if testnet else ''}."
    return f"AgentCheck también está registrado: es el {name} de ERC-8004{', en una red de pruebas' if testnet else ''}."


def render(settings: Settings, logo: str, english: bool = False) -> str:
    limit = settings.rate_limit_per_minute
    if english:
        title = "AgentCheck: inspection for agents and APIs"
        about = "Enter the address of your agent or API and see what works and what doesn't. Free, no sign-up."
        price = f"{settings.price} per inspection, with x402." if settings.x402_enabled else "Free, no sign-up."
        rate = f"Up to {limit} inspections per minute." if limit else ""
    else:
        title = "AgentCheck: inspección de agentes y APIs"
        about = "Pon la dirección de tu agente o tu API y mira qué funciona y qué falla. Gratis y sin registro."
        price = f"{settings.price} por inspección, con x402." if settings.x402_enabled else "Gratis y sin registro."
        rate = f"Hasta {limit} inspecciones por minuto." if limit else ""
    if settings.x402_enabled:
        about = about.rsplit(". ", 1)[0] + "."
    template = (translate(PAGE) if english else PAGE).replace("@@@X_USER@@", "@" + X_USER)
    return fill(template, english, {
        "IDENTITY": _identity(settings, english), "PRICE": html.escape(price), "RATE": rate, "SAMPLE": SAMPLE,
        **common(settings, logo, english, "/", title, about),
    })
