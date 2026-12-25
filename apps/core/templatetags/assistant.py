"""Site assistant + mandatory-details WhatsApp form (rendered once, in base.html)."""

from django import template
from django.templatetags.static import static
from django.utils import translation
from django.utils.translation import gettext as _

from apps.content.assistant import DAY_TRIP_ANSWER, get_topics
from apps.content.guides import HOME_ANSWERS
from apps.content.packages import (
    GUIDE, LOCAL_COSTS, MAX_NIGHTS, NEQUI_NUMBER, NIGHT, PACKAGES, PAYPAL_EMAIL, PAYPAL_FEE, cop, deposit_rows, trip,
)
from apps.visitors.questions import GENERIC_WORDS, MIN_WORDS

register = template.Library()


def _packages():
    data = {}
    for key, (name, sleeps, guide) in PACKAGES.items():
        with translation.override("es"):
            spanish = str(name)
        data[key] = {"name": str(name), "es": spanish, "sleeps": sleeps, "guide": guide}
    return data


@register.inclusion_tag("includes/_deposit_table.html", takes_context=True)
def deposit_table(context):
    return {**context.flatten(), "rows": deposit_rows()}


@register.simple_tag
def home_answers():
    return HOME_ANSWERS[:3]


@register.inclusion_tag("includes/_quick_answers.html")
def quick_answers():
    return {"rows": HOME_ANSWERS}


@register.inclusion_tag("includes/_calculator.html", takes_context=True)
def calculator(context):
    """Starts with an example: 2 people, 2 nights and the guided outing."""
    people, nights = 2, 2
    q = {k: cop(v) for k, v in trip(people, nights, 1).items()}
    each = f"{people} {_('personas')}"
    q["stay_detail"] = f"{cop(NIGHT['price'])} × {nights} {_('noches')} × {each}"
    q["guide_detail"] = f"{cop(GUIDE['price'])} × {each}"
    q["local_detail"] = f"{cop(LOCAL_COSTS)} × {each}"
    return {
        **context.flatten(),
        "q": q,
        "nequi_digits": NEQUI_NUMBER.replace(" ", ""),
        "calculator_js": static("js/calculator.js"),
        "examples": [
            (0, 0, _("Pasadía")),
            (0, 1, _("Pasadía con guía")),
            (1, 0, _("1 noche")),
            (2, 1, _("2 noches con guía")),
            (3, 0, _("3 noches")),
        ],
    }


@register.inclusion_tag("includes/_assistant.html", takes_context=True)
def assistant(context):
    number = str(context.get("community_whatsapp") or "+573160592569")
    return {
        "nights_range": range(1, MAX_NIGHTS + 1),
        "nequi_number": NEQUI_NUMBER,
        "day_trip_answer": DAY_TRIP_ANSWER,
        "paypal_email": PAYPAL_EMAIL,
        "assistant_data": {
            "topics": get_topics(),
            "generic": GENERIC_WORDS,
            "minWords": MIN_WORDS,
            "number": "".join(c for c in number if c.isdigit()),
            "nequi": NEQUI_NUMBER,
            "paypal": PAYPAL_EMAIL,
            "paypalFee": PAYPAL_FEE,
            "night": NIGHT,
            "guide": GUIDE,
            "maxNights": MAX_NIGHTS,
            "local": LOCAL_COSTS,
            # "es" goes in the message to the community, "name" is what the visitor sees.
            "packages": _packages(),
            "text": {
                "noMatch": _(
                    "No tengo esa respuesta. Mira los temas de abajo. "
                    "Por WhatsApp solo atendemos reservas de los paquetes publicados."
                ),
                "more": _("Ver más"),
                "copied": _("Copiado"),
                "person1": _("persona"),
                "personN": _("personas"),
                "night1": _("noche"),
                "nightN": _("noches"),
                "bookRequest": _("Quiero reservar este paquete. ¿Tienen cupo para estas fechas?"),
                "bookThis": _("Reservar este plan"),
                "total": _("Precio total"),
                "deposit": _("Anticipo"),
                "withFee": _("incluye $3.500 de sobrecosto de PayPal"),
                "balance": _("Pagas al llegar"),
                "people": _("Personas"),
                "nights": _("Noches"),
                "apart": _("La entrada a la reserva ($10.000) y la brujita ($25.000 ida y vuelta) se pagan aparte."),
                "errPackage": _("Elige un paquete."),
                "errDate": _("Elige la fecha de llegada."),
                "errName": _("Escribe el nombre de quien queda en la reserva."),
                "errPhone": _("Número de teléfono inválido. Usa formato: +57 300 123 4567"),
                "errPeople": _("Escribe cuántas personas son (de 1 a 100)."),
                "errNights": _("Elige cuántas noches se quedan, o pasadía."),
                "errQuestion": _(
                    "Escribe una pregunta concreta, por ejemplo: ¿Tienen cupo para el 5 de enero?"
                ),
            },
        }
    }
