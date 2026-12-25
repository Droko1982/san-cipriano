"""
Site assistant ("bot"): fixed answers to the questions visitors ask most.

There is no AI or paid service behind it: static/js/assistant.js matches what the visitor
types against KEYWORDS and shows the answer. Answers taken from the guide FAQs are referenced
by their Spanish question, so a price is only edited once (apps/content/guides.py).
"""

from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext_lazy as _

from .guides import CALL_FAQ, GUIDES, OPEN_FAQ, PALENQUE_FAQ, PARKING_FAQ, WHO_RUNS_FAQ

DAY_TRIP_QUESTION = _("¿Cuánto cuesta ir de pasadía?")
DAY_TRIP_ANSWER = _(
    "$35.000 por persona: brujita ida y vuelta con seguro ($25.000) y entrada a la reserva "
    "($10.000). Se pagan allá directamente. Si quieres guía con chaleco salvavidas y flotador, "
    "son $75.000 más por persona."
)

# (id, FAQ reference or (question, answer), link, keywords in the 6 site languages)
# FAQ reference = (guide key, exact Spanish question). Keywords: lowercase, no accents,
# matched from the start of a word ("nin" matches "nino" and "ninos").
TOPICS = [
    ("open", OPEN_FAQ, "guides:help",
     "abierto|abierta|abren|abre|abrir|cierra|cierran|cerrado|cerrada|a que hora abre|a que hora cierra|"
     "horario del parque|horario de atencion|festivo|navidad|diciembre 25|25 de diciembre|ano nuevo|semana santa|"
     "hay servicio|estan atendiendo|open|opening|closed|closing|what time do you open|what time does it close|christmas|holiday|"
     "ouvert|ferme|fermeture|noel|geoffnet|offen|geschlossen|offnungszeit|weihnacht|aperto|aperti|chiuso|chiude|"
     "natale|aberto|fechado|fecha as|natal"),
    ("palenque", PALENQUE_FAQ, "content:about",
     "palenque|es un parque|parque natural|parque nacional|que es san cipriano|quienes viven|quien vive|comunidad|historia|"
     "is it a park|national park|what is san cipriano|community|history|un parc|parc national|histoire|communaute|"
     "ein park|nationalpark|geschichte|gemeinde|un parco|parco nazionale|storia|comunita|um parque|comunidade"),
    ("who_runs", WHO_RUNS_FAQ, "guides:help",
     "quien maneja|quien opera|quienes manejan|independiente|son de ustedes|manejan ustedes|ustedes manejan|reservar brujita|"
     "reservar la brujita|reservar las brujitas|who runs|independent|qui gere|independant|wer betreibt|unabhangig|"
     "chi gestisce|indipendent|quem administra|independente"),
    ("call", CALL_FAQ, "guides:help",
     "llamar|llamada|llamarlos|llamo|telefono|celular de|numero de contacto|nota de voz|audio|can i call|call you|phone|voice message|"
     "appeler|telephone|anrufen|telefon|sprachnachricht|chiamare|telefono|ligar|telefone"),
    ("day_trip", (DAY_TRIP_QUESTION, DAY_TRIP_ANSWER), "guides:prices",
     "pasadia|pasar el dia|por el dia|un dia|solo el dia|ida y vuelta el mismo dia|day trip|"
     "for the day|one day|journee|tagesausflug|giornata|bate-volta|bate volta|um dia"),
    ("brujita_price", ("brujitas", "¿Cuánto cuesta la brujita en San Cipriano?"), "guides:brujitas",
     "brujita|bruja|motobalinera|transporte|transport|trayecto|pasaje|ticket|fahrt|trasporto"),
    ("brujita_hours", ("brujitas", "¿Las brujitas funcionan todos los días?"), "guides:brujitas",
     "horario|a que hora|hasta que hora|todos los dias|funciona|opera|schedule|"
     "every day|what time|operat|running|horaire|tous les jours|heure|uhr|jeden tag|taglich|"
     "fahrplan|orari|ogni giorno|tutti i giorni|todos os dias|que horas"),
    ("brujita_where", ("from_buenaventura", "¿Dónde se toma la brujita si vengo de Buenaventura?"),
     "guides:brujitas",
     "donde se toma|donde tomo|donde sale|donde salen|de donde sale|de donde salen|donde cojo|cordoba|where do|"
     "leave from|ou prendre|d ou part|wo fahrt|wo fahren|da dove part|onde pego|onde sai|de onde sai"),
    ("brujita_time", ("brujitas", "¿Cuánto dura el viaje en brujita?"), "guides:brujitas",
     "cuanto dura|duracion|how long|duration|combien de temps|duree|wie lange|dauer|quanto dura|duracao"),
    ("entrance", ("prices", "¿Cuánto cuesta la entrada a San Cipriano?"), "guides:prices",
     "entrada|ingreso|entrar|entrance|entry|admission|entree|eintritt|ingresso|boleta"),
    ("stay", ("help", "¿Qué incluye el plan de $140.000?"), "guides:prices",
     "hospedaje|hospedar|dormir|noche|alojamiento|hotel|cabana|habitacion|quedarme|quedarnos|estadia|"
     "140|lodging|sleep|night|stay|room|accommodation|hebergement|nuit|chambre|ubernacht|unterkunft|"
     "zimmer|nacht|alloggio|notte|camera|hospedagem|noite|quarto|pousada"),
    ("guide", ("help", "¿Qué incluye el guía de $75.000?"), "guides:prices",
     "guia|guiado|tour|recorrido|75|guide|fuhr|guida|visita guidata"),
    ("included", ("help", "¿Los paquetes incluyen la entrada y la brujita?"), "guides:help",
     "incluye|incluido|incluyen|paquete|include|package|inclus|forfait|paket|enthalten|inklusiv|"
     "pacchett|inclu|pacote"),
    ("book", ("help", "¿Cómo reservo mi visita a San Cipriano?"), "guides:help",
     "reservar|reservo|reserva para|reservacion|como reserv|book|reservation|reserver|buchen|buchung|prenot"),
    ("deposit", ("help", "¿Cuánto es el anticipo para reservar?"), "guides:help",
     "anticipo|abono|adelanto|consign|comprobante|transferir|transferencia|cuenta|nequi|paypal|pay pal|link de pago|separar|donde pago|"
     "deposit|transfer|receipt|proof of payment|account|acompte|virement|anzahlung|uberweis|acconto|caparra|"
     "bonifico|sinal|comprovante"),
    ("change", ("help", "¿Qué pasa si no puedo viajar en la fecha reservada?"), "guides:help",
     "cancelar|cancel|cambiar la fecha|cambiar fecha|devuel|devolucion|reembolso|refund|change the date|"
     "annul|rembours|stornier|erstatt|rimborso|annull|reagendar"),
    ("pay", ("help", "¿Cómo se paga en San Cipriano?"), "guides:help",
     "reciben nequi|aceptan nequi|internet|wifi|senal|signal|efectivo|tarjeta|cajero|como pago|formas de pago|cash|card|atm|how to pay|carte|especes|"
     "bargeld|karte|zahlen|contanti|carta|bancomat|dinheiro|cartao|pix"),
    ("advance", ("best_time", "¿Con cuánta anticipación debo reservar?"), "guides:best_time",
     "anticipacion|cupo|disponib|temporada alta|descuento|availab|in advance|discount|disponible|"
     "remise|verfugbar|rabatt|disponibil|sconto|vaga|desconto"),
    ("get_there", ("how_to_get", "¿Cuánto tiempo se demora de Cali a San Cipriano?"), "guides:how_to_get",
     "como llego|como llegar|llegar|desde cali|ruta|bus|ubicacion|donde queda|direccion|mapa|get there|"
     "from cali|where is|route|directions|arriver|depuis cali|hinkommen|anreise|von cali|arrivare|"
     "da cali|dove|chegar|onde fica"),
    ("buenaventura", ("from_buenaventura", "¿Cuánto tiempo hay de Buenaventura a San Cipriano?"),
     "guides:from_buenaventura", "buenaventura"),
    ("parking", PARKING_FAQ, "guides:how_to_get",
     "parque|parken|carro|moto propia|vehiculo|estacionar|estacionamiento|zaragoza|parking|park|car|voiture|"
     "garer|auto|parkplatz|parcheggio|macchina|estaciona"),
    ("food", ("prices", "¿Cuánto cuesta un pasadía en San Cipriano?"), "guides:prices",
     "comida|comer|almuerzo|almorzar|restaurante|desayuno|cena|food|lunch|meal|eat|dinner|breakfast|"
     "manger|dejeuner|repas|essen|mahlzeit|mittag|mangiare|pranzo|pasti|comer|almoco|refeic"),
    ("kids", ("with_kids", "¿Los niños pagan entrada en San Cipriano?"), "guides:with_kids",
     "nino|nina|menor|hijo|bebe|kid|child|baby|enfant|kind|bambin|crianca|filho"),
    ("kids_age", ("with_kids", "¿Desde qué edad se puede ir a San Cipriano?"), "guides:with_kids",
     "edad|anos|age|old|alter|eta|idade"),
    ("jacket", ("what_to_bring", "¿Tengo que llevar mi propio chaleco salvavidas?"), "guides:what_to_bring",
     "chaleco|flotador|neumatico|salvavidas|life jacket|vest|tube|tubing|float|gilet|bouee|schwimm|"
     "giubbotto|ciambella|colete|boia"),
    ("bring", ("what_to_bring", "¿Qué zapatos llevar a San Cipriano?"), "guides:what_to_bring",
     "que llevar|que llevo|zapato|ropa|bring|shoes|wear|pack|apporter|chaussure|mitbring|schuhe|"
     "portare|scarpe|levar|sapato|roupa"),
    ("forbidden", ("what_to_bring", "¿Qué está prohibido llevar a San Cipriano?"), "guides:what_to_bring",
     "prohibido|mascota|perro|gato|parlante|licor|alcohol|cerveza|pet|dog|speaker|allowed|forbidden|"
     "interdit|chien|animaux|verboten|hund|haustier|vietato|cane|animali|proibido|cachorro"),
    ("sunscreen", ("what_to_bring", "¿Se puede usar protector solar en San Cipriano?"),
     "guides:what_to_bring", "protector|bloqueador|repelente|sunscreen|repellent|creme solaire|"
     "sonnencreme|crema solare|protetor"),
    ("weather", ("best_time", "¿Cuándo llueve en San Cipriano?"), "guides:best_time",
     "llueve|lluvia|clima|temporada|epoca|rain|weather|season|pluie|meteo|saison|regen|wetter|pioggia|"
     "piove|chuva|epoca"),
    ("safe", ("brujitas", "¿Es seguro montar en brujita?"), "guides:is_safe",
     "seguro|seguridad|peligro|safe|danger|securite|sicher|gefahr|sicur|pericol|perigo"),
    ("todo", ("things_to_do", "¿Qué se puede hacer en San Cipriano?"), "guides:things_to_do",
     "que hacer|que se puede hacer|actividad|cascada|rio|things to do|activit|waterfall|river|faire|"
     "wasserfall|fluss|cosa fare|cascat|fiume|o que fazer|cachoeira"),
    ("prices", (_("¿Cuáles son los precios?"), _(
        "Por persona: entrada $10.000, brujita $25.000 ida y vuelta con seguro ($12.500 por trayecto), "
        "guía con chaleco y flotador $75.000. Para dormir: $140.000 por noche con desayuno, almuerzo "
        "y cena.")), "guides:prices",
     "precio|cuesta|cuanto|vale|valor|costo|tarifa|cotiza|price|cost|how much|rate|prix|coute|combien|"
     "tarif|preis|kostet|wie viel|prezz|costa|quanto|preco|custa"),
]

# Shown as buttons when the assistant opens.
QUICK_TOPICS = ["open", "day_trip", "brujita_price", "brujita_hours", "entrance", "stay", "guide", "deposit", "book", "parking"]


def _guide_faq(guide_key, spanish_question):
    with translation.override("es"):
        for question, answer in GUIDES[guide_key]["faqs"]:
            if str(question) == spanish_question:
                return question, answer
    raise LookupError(f"FAQ not found in guides.py: {guide_key} / {spanish_question}")


# Resolved at import so a renamed FAQ fails in the tests, not in front of a visitor.
_RESOLVED = [
    (tid, *(source if not isinstance(source[0], str) else _guide_faq(*source)), link, keywords.split("|"))
    for tid, source, link, keywords in TOPICS
]


def get_topics():
    """Topics in the active language, ready for json_script."""
    return [
        {"id": tid, "q": str(q), "a": str(a), "url": reverse(link), "k": keywords, "quick": tid in QUICK_TOPICS}
        for tid, q, a, link, keywords in _RESOLVED
    ]
