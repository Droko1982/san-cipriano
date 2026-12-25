"""
Is a visitor's question concrete enough to answer?

"Hola, información por favor" is rejected; "¿Hay cupo el 5 de enero?" is accepted.
The same rule runs in the browser (static/js/assistant.js) with the word list from here.
"""

import re
import unicodedata

MIN_WORDS = 3

# Greetings, courtesy and filler (es, en, fr, de, it, pt), lowercase without accents.
GENERIC_WORDS = (
    "hola holaa holis buenas buenos buen dia dias tarde tardes noches saludos gracias favor por "
    "informacion info informes informe mas quiero quisiera necesito deseo me interesa interesado interesada "
    "pueden puede podrian dar dame darme den enviar envien de del la el los las un una para sobre que "
    "san cipriano reserva visita visitar visitarlos ir conocer saber todo toda ustedes con en y a "
    "precio precios costo costos cuanto cuesta vale valor cotizacion pregunta consulta "
    "hello hi hey good morning afternoon evening please thanks thank you information more i want need "
    "would like to know about the visit price prices how much is it cost and some "
    "bonjour salut bonsoir merci svp plus je veux voudrais sur le les prix combien "
    "hallo guten tag morgen abend bitte danke informationen mehr ich mochte uber den die das preis preise "
    "ciao buongiorno buonasera grazie informazioni vorrei voglio su prezzo prezzi quanto costa per favore "
    "ola bom boa obrigado obrigada informacao informacoes mais quero gostaria preco precos custa"
).split()
_GENERIC = frozenset(GENERIC_WORDS)


def is_concrete_question(text):
    plain = "".join(
        c for c in unicodedata.normalize("NFD", (text or "").lower()) if not unicodedata.combining(c)
    )
    words = re.findall(r"[^\W_]+", plain)
    return len(words) >= MIN_WORDS and any(len(w) > 1 and w not in _GENERIC for w in words)
