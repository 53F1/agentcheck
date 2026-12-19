"""Versión en inglés de la página: cada texto de page.PAGE con su traducción.

Si cambias un texto en page.py, cámbialo también aquí: translate() falla si no lo encuentra.
"""

from __future__ import annotations

import re

TEXTS = [
    ('<html lang="es">', '<html lang="en">'),
    ("¿Tu agente pasa la inspección?", "Would your agent pass inspection?"),
    ("Puede llevar días caído sin que nadie te avise. Pon su dirección y mira qué funciona, qué falla y qué nota saca.",
     "It could be down for days without anyone telling you. Enter its address to see what works, what fails and how it scores."),
    ("Dirección de tu agente, API o web", "Address of your agent, API or website"),
    ("tu-agente.com", "your-agent.com"),
    (">Inspeccionar</button>", ">Inspect</button>"),
    ("¿No tienes una a mano? Prueba con <button", "Don't have one handy? Try <button"),
    (">una web sana</button>", ">a healthy site</button>"),
    (">un certificado caducado</button> o <button", ">an expired certificate</button> or <button"),
    (">una página que no existe</button>", ">a page that doesn't exist</button>"),
    (">puntos en juego<", ">points to earn<"),
    ("Cuatro pruebas, cien puntos", "Four tests, one hundred points"),
    ("Cada línea del círculo es un punto.", "Each line in the circle is one point."),
    ("<b>Conexión</b>", "<b>Connection</b>"),
    ("¿Existe y acepta visitas?", "Does it exist and accept visits?"),
    ("<b>Respuesta</b>", "<b>Response</b>"),
    ("¿Contesta sin errores?", "Does it answer without errors?"),
    ("<b>Certificado</b>", "<b>Certificate</b>"),
    ("¿Es válido y no caduca ya?", "Is it valid and not about to expire?"),
    ("<b>Velocidad</b>", "<b>Speed</b>"),
    ("¿Tarda menos de un segundo?", "Does it take less than a second?"),
    # Datos
    ("<em>1 de cada 5</em> agentes no lleva a ningún sitio.", "<em>1 in 5</em> agents leads nowhere."),
    ("Miré la dirección que dieron 2.500 agentes al registrarse en Base. Cada cuadro es uno de ellos, por orden de "
     "llegada. En los rojos no hay nada que visitar.",
     "I looked at the address 2,500 agents gave when they registered on Base. Each square is one of them, in order of "
     "arrival. Behind the red ones there is nothing to visit."),
    ("2.500 cuadros, uno por agente. 521 están en rojo.", "2,500 squares, one per agent. 521 are red."),
    ("</b> en rojo, de 2.500", "</b> in red, out of 2,500"),
    ("Muestra al azar entre los primeros 99.000 agentes, 18 de diciembre de 2026",
     "Random sample of the first 99,000 agents, 18 December 2026"),
    ("dejaron la dirección en blanco.", "left the address blank."),
    ("pusieron algo que no es una dirección de internet. Hay varios <code>undefined</code>, un dibujo y hasta un "
     "programa en Python.",
     "entered something that isn't an internet address. There are several <code>undefined</code>, a drawing and even a "
     "Python program."),
    ("apuntan a un dominio de ejemplo o a <code>localhost</code>, el ordenador de quien los programó.",
     "point to an example domain or to <code>localhost</code>, the computer of whoever built them."),
    # Contacto
    ("¿Tienes muchos agentes? Escríbeme.", "Running a lot of agents? Write to me."),
    ("Cuéntame cuántos son y dónde están registrados, y vemos cuáles fallan. Te contesto yo, no un formulario.",
     "Tell me how many there are and where they're registered, and we'll see which ones fail. I answer every email myself."),
    (">Copiar el correo</button>", ">Copy email</button>"),
    ('"Copiar el correo"', '"Copy email"'),
    ('"Copiado"', '"Copied"'),
    ('"No se ha podido copiar"', '"Couldn\'t copy"'),
    ("@@@X_USER@@ en X", "@@@X_USER@@ on X"),
    ("También puedes inspeccionar desde tu código:", "You can also run inspections from your code:"),
    ("Documentación de la API", "API documentation"),
    # Resultados
    ('.replace(".", ",") + " s"', '+ " s"'),
    ('"Conecta en "', '"Connects in "'),
    ('"Sin respuesta"', '"No answer"'),
    ('"Todo correcto ("', '"All good ("'),
    ('"Redirige a otra dirección ("', '"Redirects to another address ("'),
    ('"Esa página no existe (404)"', '"That page doesn\'t exist (404)"'),
    ('"Rechaza la visita ("', '"Refuses the visit ("'),
    ('"Error del servidor ("', '"Server error ("'),
    ('"No usa HTTPS"', '"Doesn\'t use HTTPS"'),
    ('"No se pudo comprobar"', '"Couldn\'t be checked"'),
    ('"No es válido"', '"Not valid"'),
    ('"Válido, caduca en "', '"Valid, expires in "'),
    ('" día" : " días"', '" day" : " days"'),
    ('"Nada que medir"', '"Nothing to measure"'),
    ('"Contesta en "', '"Answers in "'),
    ('" de " + tests[id]', '" of " + tests[id]'),
    ('"de 100"', '"out of 100"'),
    ('"Pasa" : bad ? "No pasa" : "A revisar"', '"Pass" : bad ? "Fail" : "Needs work"'),
    ('"Inspeccionando…"', '"Inspecting…"'),
    ('"Esta inspección es de pago: pídela desde la API con un cliente x402."',
     '"This inspection is paid: request it through the API with an x402 client."'),
    ('"Demasiadas seguidas. Espera un minuto y repite."', '"Too many in a row. Wait a minute and try again."'),
    ('"Revisa la dirección y repite."', '"Check the address and try again."'),
    ('"No hay conexión con AgentCheck. Repite en un momento."', '"Can\'t reach AgentCheck. Try again in a moment."'),
    ('"Conviene revisar: "', '"Worth checking: "'),
    ('"Todo en orden."', '"Everything in order."'),
    ('"sin nota"', '"no score"'),
    ('"No se ha podido inspeccionar"', '"Couldn\'t inspect it"'),
]

# Mensajes de la API: los que escriben checker.py y app.py...
SERVER = {
    "El nombre no resuelve en DNS": "The domain name doesn't exist",
    "Tiempo de espera agotado": "It took too long to answer",
    "Fallo de conexión": "Connection failed",
    "Certificado no válido": "Invalid certificate",
    "URL demasiado larga o con espacios o caracteres de control": "The address is too long or contains spaces",
    "URL mal formada": "That address isn't well formed",
    "Solo se admiten URLs http:// o https://": "Only http:// and https:// addresses are supported",
    "No incluyas credenciales en la URL": "Don't include credentials in the address",
    "Solo se admiten los puertos 80 y 443": "Only ports 80 and 443 are supported",
    "Codifica en porcentaje los caracteres no ASCII de la ruta": "Percent-encode the special characters in the path",
    "El destino apunta a una red privada o reservada": "That address points to a private or reserved network",
    "Servicio ocupado; inténtalo en unos segundos": "Busy right now; try again in a few seconds",
    "Demasiadas peticiones": "Too many requests",
    "Falta Content-Length": "Content-Length is missing",
    "Petición demasiado grande": "The request is too large",
    "No existe": "Not found",
    "Método no permitido": "Method not allowed",
}
# ...y los de registration.py, que llevan el nombre del campo dentro.
REGISTRATION = [
    (r"El documento debe ser un objeto JSON", r"The document must be a JSON object"),
    (r"(\w+) debe ser un texto no vacío", r"\1 must be a non-empty string"),
    (r"(\w+) debe ser true o false", r"\1 must be true or false"),
    (r"(\w+) debe ser una lista de textos", r"\1 must be a list of strings"),
    (r"(\w+) debe ser una lista", r"\1 must be a list"),
    (r"type debe ser (.+)", r"type must be \1"),
    (r"El campo endpoints es de un borrador antiguo: ahora se llama services",
     r"The endpoints field comes from an old draft: it is now called services"),
    (r"services está vacío: nadie sabrá cómo usar el agente", r"services is empty: nobody will know how to use the agent"),
    (r"(services\[\d+\]) necesita name y endpoint", r"\1 needs name and endpoint"),
    (r"(services\[\d+\]) usa http:// sin cifrar", r"\1 uses unencrypted http://"),
    (r"registrations está vacío: añade agentId y agentRegistry tras registrarte",
     r"registrations is empty: add agentId and agentRegistry once you have registered"),
    (r"(registrations\[\d+\]) necesita agentId y agentRegistry \(eip155:cadena:0x\.\.\.\)",
     r"\1 needs agentId and agentRegistry (eip155:chain:0x...)"),
    (r"Sin supportedTrust el agente solo se usa para descubrimiento",
     r"Without supportedTrust the agent is only used for discovery"),
]
# Al revés: estos los escribe Pydantic en inglés.
INVALID_BODY = {
    "missing": "Falta este campo", "json_invalid": "El JSON está mal escrito", "string_type": "Debe ser un texto",
    "string_too_long": "Es demasiado largo", "model_attributes_type": "Debe ser un objeto JSON",
}


def message(text: str) -> str:
    """Un mensaje de la API en inglés. Puede llevar un detalle detrás de ": "."""
    if text in SERVER:
        return SERVER[text]
    for spanish, english in REGISTRATION:
        match = re.fullmatch(spanish, text)
        if match:
            return match.expand(english)
    head, colon, detail = text.partition(": ")
    return SERVER.get(head, head) + colon + detail


def translate(page: str) -> str:
    for spanish, english in TEXTS:
        if spanish not in page:
            raise ValueError(f"Texto sin traducir o cambiado: {spanish}")
        page = page.replace(spanish, english)
    return page


def prefers_english(accept_language: str) -> bool:
    """Español para quien lo prefiera antes que el inglés o no diga nada; inglés para el resto."""
    best, choice = 0.0, None
    for item in accept_language.lower().split(","):
        match = re.fullmatch(r"\s*([a-z]{2,3})(?:-[a-z0-9-]+)?\s*(?:;\s*q=([01](?:\.\d{0,3})?)\s*)?", item)
        if match and match[1] in ("es", "en"):
            weight = float(match[2] or 1)
            if weight > best:
                best, choice = weight, match[1]
    return choice != "es" if accept_language.strip(" *") else False


def api_in_english(accept_language: str) -> bool:
    """La API habla inglés salvo que pidan español: los programas no suelen decir su idioma."""
    return prefers_english(accept_language) or not accept_language.strip(" *")
