"""
Travel guide metadata: SEO title/description, hero, FAQ and related-guide cards.

Facts used here (confirmed by the community, Nov 2026):
- Cali -> Córdoba: ~2.5 h by road (Cali–Buenaventura road; Córdoba is BEFORE Buenaventura)
- Brujita Córdoba -> San Cipriano: 15-20 min, $12.500 per one-way trip incl. insurance
  ($25.000 round trip), 6am-6pm
- Brujitas are independent operators; the service may not run some days
- Brujitas leave from BOTH Zaragoza and Córdoba (owner, 2026-12-25); similar travel time and frequency
- Parking: private lots in Zaragoza, by the bridge, and in Córdoba (not run by the community)
- Reserve entry: $10.000 per person
- Lodging + 3 meals: $140.000 per person/night when booked via WhatsApp from the site
- Community guide with equipment (life jacket + float tube): $75.000 per person
- Packages: "Paquete Estadía" $140.000 (lodging + 3 meals, per person/night, deposit $20.000 pp)
  and "Paquete Estadía + Guía" $215.000 (per person, 1 night, deposit $25.000 pp).
  Deposit paid by Nequi (see packages.py), balance paid on arrival. Deposit is not
  refunded but can be moved to another date with notice. Entry and brujita NOT included.
  Package cards live in templates/includes/_packages.html.
(Prices confirmed by the community on 2026-12-10.)
Keep prices here, in templates/guides/prices.html and templates/visitors/services.html in sync.
"""

from datetime import date

from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _

from .packages import NEQUI_NUMBER, PAYPAL_EMAIL

# The ONE place to change when prices are reviewed: shown as "Precios actualizados: <mes año>"
# on the home page and in the packages block (templates/includes/_packages.html).
PRICES_UPDATED = date(2026, 12, 10)

# Shared by the help and prices guides.
DEPOSIT_FAQ = (
    _("¿Cuánto es el anticipo para reservar?"),
    format_lazy(
        "{} Nequi: {}. {} {} {} {}",
        _("Para reservar consignas por Nequi $20.000 por persona por cada noche, más $5.000 por persona si quieres la salida con guía. El resto lo pagas al llegar a la reserva."),
        NEQUI_NUMBER,
        _("También puedes pagar por PayPal, con un sobrecosto de $3.500 por reserva, a esta cuenta:"),
        PAYPAL_EMAIL,
        _("o pide un link de pago por WhatsApp."),
        _("Después envía por WhatsApp el comprobante, con el nombre y el teléfono de quien queda en la reserva."),
    ),
)

# Brujitas and parking are run by third parties: say so, and promise nothing about them.
BRUJITA_DAYS_FAQ = (
    _("¿Las brujitas funcionan todos los días?"),
    _(
        "Las brujitas son de operadores independientes. Su horario habitual es de 6am a 6pm, pero "
        "el servicio puede cambiar o no prestarse algún día, y no depende de nosotros."
    ),
)
OPEN_FAQ = (
    _("¿San Cipriano está abierto hoy?"),
    _(
        "Sí. San Cipriano siempre está abierto: es una comunidad donde vive gente, no un parque que "
        "cierra. Lo que puede cambiar es el servicio de las brujitas, que son independientes y "
        "normalmente van de 6am a 6pm."
    ),
)
PALENQUE_FAQ = (
    _("¿San Cipriano es un parque?"),
    _(
        "San Cipriano no es un parque que abre y cierra. Es un palenque: una pequeña comunidad "
        "afrodescendiente que vive junto al río. Los palenques son pueblos libres fundados por "
        "africanos que escaparon de la esclavitud. Cuando vienes, visitas el lugar donde vive su gente."
    ),
)
WHO_RUNS_FAQ = (
    _("¿Quién maneja las brujitas y la entrada a la reserva?"),
    _(
        "Las brujitas y el acceso a la reserva son servicios independientes: no los manejamos ni los "
        "reservamos nosotros. Lo que ofrecemos son los paquetes de hospedaje y de guía, directamente "
        "con los locales."
    ),
)
CALL_FAQ = (
    _("¿Puedo llamar por teléfono?"),
    _(
        "Por favor escribe antes de llamar: un mensaje de texto o una nota de voz es la forma más "
        "fácil y rápida de contactarnos."
    ),
)
PARKING_FAQ = (
    _("¿Dónde dejo el carro para ir a San Cipriano?"),
    _(
        "Puedes parquear en Zaragoza, junto al puente, o en Córdoba: de ambos salen brujitas a San "
        "Cipriano. Son parqueaderos privados que no controlamos: "
        "cada uno fija su precio (en promedio $15.000 por día y $15.000 por noche)."
    ),
)

GUIDES = {
    "how_to_get": {
        "url_name": "guides:how_to_get",
        "image": "images/gallery/estacion-nueva.jpg",
        "emoji": "📍",
        "title": _("Cómo llegar a San Cipriano desde Cali (2026)"),
        "meta_description": _(
            "Cómo llegar a San Cipriano paso a paso: desde Cali son unas 2,5 horas por la vía a "
            "Buenaventura hasta Córdoba y luego 15-20 minutos en brujita. Rutas en carro y bus, "
            "horarios y parqueadero."
        ),
        "h1": _("Cómo llegar a San Cipriano"),
        "lead": _(
            "San Cipriano queda en el Pacífico colombiano, en el municipio de Buenaventura. No hay "
            "carretera hasta el pueblo: el último tramo se hace en brujita. Aquí tienes la ruta paso a paso."
        ),
        "card_title": _("Cómo llegar"),
        "card_desc": _("Ruta desde Cali y Buenaventura en carro o bus, paso a paso."),
        "faqs": [
            (
                _("¿Cuánto tiempo se demora de Cali a San Cipriano?"),
                _(
                    "Unas 2,5 horas por carretera desde Cali hasta Córdoba, más 15-20 minutos en "
                    "brujita hasta San Cipriano. En total, cuenta con unas 3 horas de viaje."
                ),
            ),
            (
                _("¿Se puede llegar en carro hasta San Cipriano?"),
                _(
                    "No. El carro se deja en un parqueadero privado en Zaragoza, junto al puente, o en Córdoba. "
                    "El último tramo hasta San Cipriano se hace en brujita, sobre los rieles que atraviesan la selva."
                ),
            ),
            (
                _("¿A qué hora funcionan las brujitas?"),
                _(
                    "Las brujitas operan de 6am a 6pm. Cada trayecto cuesta $12.500 COP por persona "
                    "($25.000 ida y vuelta) e incluye el seguro."
                ),
            ),
        ],
    },
    "prices": {
        "url_name": "guides:prices",
        "image": "images/gallery/hotel-restaurante.jpg",
        "emoji": "💰",
        "title": _("Precios San Cipriano 2026: cuánto cuesta ir"),
        "meta_description": _(
            "¿Cuánto cuesta ir a San Cipriano en 2026? Entrada $10.000, brujita $12.500 por trayecto "
            "con seguro, hospedaje con 3 comidas $140.000 por noche y guía con equipo $75.000 "
            "por persona."
        ),
        "h1": _("Precios de San Cipriano 2026"),
        "lead": _(
            "Los precios oficiales de la comunidad para que armes tu presupuesto sin sorpresas. "
            "Reservando directamente por WhatsApp no pagas intermediarios."
        ),
        "card_title": _("Precios 2026"),
        "card_desc": _("Entrada, brujita, hospedaje, comida y presupuestos de ejemplo."),
        "faqs": [
            (
                _("¿Cuánto cuesta la entrada a San Cipriano?"),
                _(
                    "La entrada a la reserva cuesta $10.000 COP por persona. La brujita se paga "
                    "aparte: $12.500 COP por trayecto ($25.000 ida y vuelta), con seguro incluido."
                ),
            ),
            (
                _("¿Cuánto cuesta un pasadía en San Cipriano?"),
                _(
                    "Entrada y brujita ida y vuelta suman $35.000 COP por persona. Con almuerzo (desde "
                    "$25.000 COP), un pasadía queda desde unos $60.000 COP por persona, sin contar "
                    "el transporte hasta Córdoba."
                ),
            ),
            (
                _("¿Cuánto cuesta dormir en San Cipriano?"),
                _(
                    "El plan de hospedaje con 3 comidas cuesta $140.000 COP por persona por noche "
                    "reservando por WhatsApp desde esta página. Si quieres guía con equipo "
                    "(chaleco salvavidas y flotador), se suman $75.000 COP por persona."
                ),
            ),
            (
                _("¿Cuánto cuesta el guía en San Cipriano?"),
                _(
                    "El recorrido con guía de la comunidad cuesta $75.000 COP por persona e "
                    "incluye el equipo: chaleco salvavidas y flotador."
                ),
            ),
            DEPOSIT_FAQ,
        ],
    },
    "brujitas": {
        "url_name": "guides:brujitas",
        "image": "images/gallery/brujita-operador.jpg",
        "emoji": "🚃",
        "title": _("Brujitas de San Cipriano: precio y horario"),
        "meta_description": _(
            "Todo sobre las brujitas de San Cipriano: el transporte sobre rieles impulsado por moto "
            "que cruza la selva en 15-20 minutos. Precio $12.500 por trayecto con seguro, horario "
            "6am-6pm y consejos."
        ),
        "h1": _("Las brujitas de San Cipriano"),
        "lead": _(
            "Pequeños carros sobre rieles impulsados por motocicleta: la única forma de llegar a "
            "San Cipriano y una aventura en sí misma."
        ),
        "card_title": _("Las brujitas"),
        "card_desc": _("Qué son, cuánto cuestan, horario y consejos para el viaje."),
        "faqs": [
            (
                _("¿Cuánto cuesta la brujita en San Cipriano?"),
                _("$12.500 COP por persona por trayecto ($25.000 ida y vuelta), con seguro incluido."),
            ),
            BRUJITA_DAYS_FAQ,
            (
                _("¿Cuánto dura el viaje en brujita?"),
                _("Entre 15 y 20 minutos desde la estación de Córdoba hasta San Cipriano. Desde Zaragoza tarda casi lo mismo."),
            ),
            (
                _("¿Es seguro montar en brujita?"),
                _(
                    "Sí. Los operadores son de la comunidad, conocen bien la vía y el pasaje incluye "
                    "un seguro. Solo debes sujetarte bien y seguir sus indicaciones."
                ),
            ),
        ],
    },
    "things_to_do": {
        "url_name": "guides:things_to_do",
        "image": "images/gallery/pozos-naturales.jpg",
        "emoji": "🌊",
        "title": _("Qué hacer en San Cipriano: 8 planes imperdibles"),
        "meta_description": _(
            "Qué hacer en San Cipriano: nadar en ríos cristalinos, bajar el río en flotador, caminar "
            "a cascadas, ver más de 200 especies de aves, viajar en brujita y probar la cocina del "
            "Pacífico. Cerca de Cali."
        ),
        "h1": _("Qué hacer en San Cipriano"),
        "lead": _(
            "Ríos de agua cristalina, selva tropical y una comunidad que te recibe como en casa: "
            "estos son los planes que no te puedes perder."
        ),
        "card_title": _("Qué hacer"),
        "card_desc": _("Ríos, tubing, cascadas, aves, cocina del Pacífico y cultura."),
        "faqs": [
            (
                _("¿Qué se puede hacer en San Cipriano?"),
                _(
                    "Nadar en ríos cristalinos, bajar el río en flotador, caminar hasta cascadas, "
                    "avistar aves, viajar en brujita y probar la cocina del Pacífico, entre otros "
                    "planes de naturaleza."
                ),
            ),
            (
                _("¿San Cipriano es un buen plan para niños?"),
                _(
                    "Sí, es apto para familias. Los niños deben estar siempre supervisados por un "
                    "adulto y usar chaleco salvavidas en las actividades acuáticas."
                ),
            ),
            (
                _("¿Se necesita guía en San Cipriano?"),
                _(
                    "Para los senderos y las cascadas recomendamos ir con guías de la comunidad: "
                    "conocen la selva y las normas de seguridad del río. El guía con equipo "
                    "(chaleco salvavidas y flotador) cuesta $75.000 COP por persona."
                ),
            ),
        ],
    },
    "help": {
        "url_name": "guides:help",
        "image": "images/gallery/entrada-bienvenidos.jpg",
        "emoji": "🤝",
        "title": _("Atención al cliente San Cipriano: precios, reservas y ayuda"),
        "meta_description": _(
            "Centro de ayuda para visitar San Cipriano: precios oficiales 2026, cómo reservar por "
            "WhatsApp, qué incluye cada plan, formas de pago y horarios. Te atiende directamente "
            "la comunidad."
        ),
        "h1": _("Centro de ayuda al visitante"),
        "lead": _(
            "Resolvemos tus dudas antes y durante tu visita. Aquí tienes los precios oficiales, "
            "cómo reservar y cómo contactar directamente a la comunidad."
        ),
        "card_title": _("Ayuda y reservas"),
        "card_desc": _("Precios oficiales, cómo reservar y contacto directo."),
        "faqs": [
            OPEN_FAQ,
            PALENQUE_FAQ,
            WHO_RUNS_FAQ,
            CALL_FAQ,
            (
                _("¿Cómo reservo mi visita a San Cipriano?"),
                _(
                    "Elige tu paquete, tus fechas y el número de personas en el formulario de WhatsApp. "
                    "Consigna el anticipo por Nequi y envía el comprobante con el nombre y el teléfono "
                    "de quien queda en la reserva. El resto lo pagas al llegar."
                ),
            ),
            DEPOSIT_FAQ,
            (
                _("¿Qué pasa si no puedo viajar en la fecha reservada?"),
                _(
                    "El anticipo no se devuelve, pero puedes usarlo en otra fecha si nos avisas con "
                    "anticipación por WhatsApp."
                ),
            ),
            (
                _("¿Los paquetes incluyen la entrada y la brujita?"),
                _(
                    "No. La entrada a la reserva ($10.000 por persona) y la brujita ($12.500 por "
                    "trayecto, con seguro) se pagan aparte."
                ),
            ),
            (
                _("¿Qué incluye el plan de $140.000?"),
                _(
                    "Hospedaje por una noche y 3 comidas (desayuno, almuerzo y cena), por persona. "
                    "La entrada a la reserva ($10.000) y la brujita ($12.500 por trayecto) se pagan "
                    "aparte."
                ),
            ),
            (
                _("¿Qué incluye el guía de $75.000?"),
                _(
                    "Un recorrido con guía de la comunidad y el equipo: chaleco salvavidas y "
                    "flotador. El precio es por persona."
                ),
            ),
            (
                _("¿Cómo se paga en San Cipriano?"),
                _(
                    "En efectivo o por Nequi. En San Cipriano no hay cajeros y la señal de celular "
                    "es limitada, así que lleva efectivo suficiente."
                ),
            ),
        ],
    },
    "from_buenaventura": {
        "url_name": "guides:from_buenaventura",
        "image": "images/gallery/estacion-brujita.jpg",
        "emoji": "🧭",
        "published": date(2026, 12, 10),
        "title": _("San Cipriano desde Buenaventura: cómo llegar (2026)"),
        "meta_description": _(
            "Cómo llegar a San Cipriano desde Buenaventura: la brujita se toma en Córdoba, sobre "
            "la vía Cali–Buenaventura. Viaje de 15-20 minutos, horario de 6am a 6pm y precios "
            "oficiales."
        ),
        "h1": _("Cómo llegar a San Cipriano desde Buenaventura"),
        "lead": _(
            "San Cipriano pertenece al municipio de Buenaventura. Si estás en el puerto o vienes "
            "del Pacífico, el camino también pasa por Córdoba, donde se toma la brujita."
        ),
        "card_title": _("Desde Buenaventura"),
        "card_desc": _("Cómo llegar a Córdoba y a la brujita si vienes del puerto."),
        "faqs": [
            (
                _("¿San Cipriano queda en Buenaventura?"),
                _(
                    "Sí. San Cipriano está en zona rural del municipio de Buenaventura, Valle del Cauca. "
                    "Se llega desde Córdoba o Zaragoza, sobre la vía Cali–Buenaventura, tomando "
                    "la brujita."
                ),
            ),
            (
                _("¿Dónde se toma la brujita si vengo de Buenaventura?"),
                _(
                    "En Zaragoza o en la estación de Córdoba, sobre la vía Cali–Buenaventura. El "
                    "viaje hasta San Cipriano dura entre 15 y 20 minutos desde Córdoba, y casi lo mismo desde "
                    "Zaragoza. Salen casi con la misma frecuencia."
                ),
            ),
            (
                _("¿Cuánto tiempo hay de Buenaventura a San Cipriano?"),
                _(
                    "De Buenaventura a Córdoba son unos 20 km por la vía a Cali: alrededor de 30 minutos "
                    "en carro, o más si hay tráfico de camiones. A eso se suman 15-20 minutos en brujita "
                    "desde Córdoba hasta San Cipriano."
                ),
            ),
        ],
    },
    "what_to_bring": {
        "url_name": "guides:what_to_bring",
        "image": "images/gallery/flotadores.jpg",
        "emoji": "🎒",
        "published": date(2026, 12, 10),
        "title": _("Qué llevar a San Cipriano: lista completa para tu viaje"),
        "meta_description": _(
            "Qué llevar a San Cipriano: traje de baño, zapatos para agua, ropa manga larga, "
            "efectivo o Nequi y más. Lo que está prohibido y por qué no usar protector solar en "
            "el río."
        ),
        "h1": _("Qué llevar a San Cipriano"),
        "lead": _(
            "Una lista práctica, basada en las recomendaciones de la comunidad, para que no te "
            "falte nada en el río ni en la selva."
        ),
        "card_title": _("Qué llevar"),
        "card_desc": _("Lista de equipaje, qué está prohibido y cómo pagar."),
        "faqs": [
            (
                _("¿Se puede usar protector solar en San Cipriano?"),
                _(
                    "No se permite ningún protector solar en el río, ni siquiera biodegradable: es para "
                    "proteger el río y a las personas. Tampoco uses repelente químico en el río, porque "
                    "contamina el agua. Protégete con ropa manga larga y gorra o sombrero."
                ),
            ),
            (
                _("¿Qué zapatos llevar a San Cipriano?"),
                _("Zapatos para agua: protegen tus pies en las piedras del río."),
            ),
            (
                _("¿Qué está prohibido llevar a San Cipriano?"),
                _(
                    "Armas de fuego, parlantes grandes, plástico de un solo uso y mascotas. Tampoco se "
                    "permite ingresar al río bajo efectos de alcohol o drogas."
                ),
            ),
            (
                _("¿Tengo que llevar mi propio chaleco salvavidas?"),
                _(
                    "El guía con equipo ($75.000 por persona) y el Paquete Estadía + Guía incluyen "
                    "chaleco salvavidas y flotador. También se pueden alquilar por separado con los "
                    "locales que prestan el servicio, y cada uno maneja su precio, pero no es lo "
                    "recomendado: lo mejor es ir con el guía con equipo."
                ),
            ),
        ],
    },
    "is_safe": {
        "url_name": "guides:is_safe",
        "image": "images/gallery/seguro-brujitas.jpg",
        "emoji": "🛡️",
        "published": date(2026, 12, 10),
        "title": _("¿Es seguro visitar San Cipriano? Normas y recomendaciones"),
        "meta_description": _(
            "Normas de seguridad para visitar San Cipriano: chaleco salvavidas obligatorio, "
            "senderos solo con guías de la comunidad, niños siempre supervisados y brujita con "
            "seguro."
        ),
        "h1": _("Seguridad en San Cipriano: normas para tu visita"),
        "lead": _(
            "Estas son las normas que la comunidad pide cumplir para disfrutar el río y la selva "
            "con tranquilidad."
        ),
        "card_title": _("¿Es seguro visitar San Cipriano?"),
        "card_desc": _("Normas del río, guías, niños, brujita y parqueadero."),
        "faqs": [
            (
                _("¿Es obligatorio el chaleco salvavidas en San Cipriano?"),
                _(
                    "Sí. El chaleco salvavidas es obligatorio en todas las actividades acuáticas, y los "
                    "niños deben usarlo en todo momento cerca del agua."
                ),
            ),
            (
                _("¿Puedo recorrer los senderos sin guía?"),
                _(
                    "No. El recorrido por la reserva solo se realiza con guías autorizados de la "
                    "comunidad. El guía con equipo cuesta $75.000 por persona."
                ),
            ),
            (
                _("¿La brujita tiene seguro?"),
                _(
                    "Sí. El pasaje de la brujita incluye seguro: $12.500 por trayecto ($25.000 ida y "
                    "vuelta)."
                ),
            ),
            PARKING_FAQ,
        ],
    },
    "best_time": {
        "url_name": "guides:best_time",
        "image": "images/gallery/cascada.jpg",
        "emoji": "🗓️",
        "published": date(2026, 12, 10),
        "title": _("Mejor época para visitar San Cipriano"),
        "meta_description": _(
            "¿Cuándo ir a San Cipriano? Horario de las brujitas, a qué hora llegar y cómo "
            "reservar, más lo que hay que saber sobre temporadas, lluvias y fines de semana."
        ),
        "h1": _("Mejor época para visitar San Cipriano"),
        "lead": _(
            "Lo que está confirmado para planear tus fechas, y lo que todavía estamos confirmando "
            "con la comunidad."
        ),
        "card_title": _("Mejor época"),
        "card_desc": _("Temporadas, días de la semana y horarios para planear tu viaje."),
        "faqs": [
            (
                _("¿A qué hora conviene llegar a San Cipriano?"),
                _(
                    "Las brujitas operan de 6am a 6pm. Si vas a dormir, se recomienda llegar antes de las "
                    "4pm para instalarte."
                ),
            ),
            (
                _("¿Cuándo llueve en San Cipriano?"),
                _("Llueve casi todo el año. Los meses menos lluviosos son enero, febrero y marzo, y los más lluviosos, septiembre, octubre y noviembre (datos del IDEAM)."),
            ),
            (
                _("¿Con cuánta anticipación debo reservar?"),
                _(
                    "Te sugerimos reservar con una semana de anticipación para aprovechar los descuentos; "
                    "pregunta por ellos en WhatsApp. Tu reserva queda confirmada al pagar el anticipo. "
                    "Aun en temporada alta siempre hay un hogar que te recibe."
                ),
            ),
        ],
    },
    "with_kids": {
        "url_name": "guides:with_kids",
        "image": "images/gallery/visitantes.jpeg",
        "emoji": "👨‍👩‍👧",
        "published": date(2026, 12, 10),
        "title": _("San Cipriano con niños: guía para familias"),
        "meta_description": _(
            "San Cipriano con niños: normas de seguridad en el río, chaleco salvavidas, qué "
            "llevar, el viaje en brujita y los paquetes para la familia. Lo que necesitas saber "
            "antes de ir."
        ),
        "h1": _("San Cipriano con niños"),
        "lead": _(
            "Ríos cristalinos, selva y un viaje en brujita: un plan de naturaleza para toda la "
            "familia, siempre con las normas de seguridad de la comunidad."
        ),
        "card_title": _("Con niños"),
        "card_desc": _("Normas para menores, qué llevar y cómo planear el viaje en familia."),
        "faqs": [
            (
                _("¿Los niños pagan entrada en San Cipriano?"),
                _(
                    "Los niños menores de 5 años no pagan entrada. Desde los 5 años pagan la tarifa "
                    "normal: $10.000 por persona. La brujita la opera una empresa independiente, así que "
                    "su tarifa para niños se consulta en la estación de Córdoba."
                ),
            ),
            (
                _("¿Hay chalecos salvavidas para niños?"),
                _(
                    "Sí, hay chalecos salvavidas en tallas para niños. El guía con equipo y el Paquete "
                    "Estadía + Guía incluyen chaleco salvavidas y flotador."
                ),
            ),
            (
                _("¿Desde qué edad se puede ir a San Cipriano?"),
                _(
                    "No hay una edad mínima: los niños pueden ir siempre bajo la responsabilidad del "
                    "adulto que los acompaña. Para el recorrido con guía y para bajar el río en flotador "
                    "sugerimos que tengan al menos 10 años. Los menores deben estar siempre supervisados "
                    "y usar chaleco salvavidas cerca del agua."
                ),
            ),
        ],
    },
}

# Order used for the "related guides" block and the footer.
GUIDE_ORDER = [
    "help", "how_to_get", "prices", "brujitas", "things_to_do",
    "from_buenaventura", "what_to_bring", "is_safe", "best_time", "with_kids",
]

# Price list used on the prices guide and in its Offer schema (COP, per person unless noted).
PRICE_LIST = [
    {"name": _("Entrada a la reserva"), "price": "$10.000", "low": 10000, "high": None,
     "note": _("Por persona. Menores de 5 años no pagan")},
    {"name": _("Brujita (por trayecto)"), "price": "$12.500", "low": 12500, "high": None,
     "note": _("Por persona, incluye seguro. Ida y vuelta: $25.000")},
    {"name": _("Paquete Estadía (hospedaje + 3 comidas)"), "price": "$140.000", "low": 140000,
     "high": None, "note": _("Por persona, por noche. Reservas con $20.000 por persona por noche"),
     "highlight": True},
    {"name": _("Paquete Estadía + Guía (hospedaje, 3 comidas, guía, chaleco y flotador)"),
     "price": "$215.000", "low": 215000, "high": None,
     "note": _("Por persona, 1 noche. Reservas con $25.000 por persona"), "highlight": True},
    {"name": _("Guía con equipo (chaleco salvavidas y flotador)"), "price": "$75.000",
     "low": 75000, "high": None, "note": _("Por persona")},
    {"name": _("Comida"), "price": "$25.000 - $45.000", "low": 25000, "high": 45000,
     "note": _("Por comida")},
    {"name": _("Parqueadero"), "price": "$15.000", "low": 15000, "high": None,
     "note": _("Promedio por vehículo; día y noche se cobran por separado")},
]

# Home page: short answers. The first three are repeated in its FAQPage data.
HOME_ANSWERS = [
    (_("¿Cómo llegar a San Cipriano desde Cali?"), _(
        "Son unas 2,5 horas por la vía Cali–Buenaventura hasta Zaragoza o Córdoba. Allí dejas el carro "
        "y tomas la brujita: 15 a 20 minutos por la selva."), "guides:how_to_get", "images/gallery/entrada-bienvenidos.jpg"),
    (_("¿Cuánto cuesta visitar San Cipriano?"), _(
        "Pasadía: $35.000 por persona, con entrada y brujita ida y vuelta. Dormir con 3 comidas: $140.000 "
        "por persona por noche. Salida con guía, chaleco y flotador: $75.000 por persona."), "guides:prices", "images/gallery/alimentacion.jpg"),
    (_("¿Qué hacer en San Cipriano?"), _(
        "Nadar en ríos cristalinos, bajar el río en flotador, caminar a cascadas, ver aves y ranas y "
        "probar la cocina del Pacífico."), "guides:things_to_do", "images/gallery/cascada.jpg"),
    (_("¿Cuánto cuesta la brujita y funciona todos los días?"), _(
        "$12.500 por trayecto, $25.000 ida y vuelta con seguro. Va normalmente de 6am a 6pm, pero es de "
        "operadores independientes: algún día puede no haber servicio."), "guides:brujitas", "images/gallery/brujita-operador.jpg"),
    (*PARKING_FAQ, "guides:how_to_get", "images/gallery/parqueadero.jpg"),
    (_("¿Qué debo llevar?"), _(
        "Traje de baño, zapatos para agua, gorra, manga larga, toalla y efectivo: no hay cajeros. Deja en "
        "casa mascotas, parlantes grandes, protector solar y repelente: contaminan el río."), "guides:what_to_bring", "images/gallery/flotadores.jpg"),
]
