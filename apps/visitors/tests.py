"""Mandatory details (people, nights, question) and the site assistant.
Run: python manage.py test apps --settings=config.settings.local
"""

import json
import re
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

from django.conf import settings
from django.test import TestCase

from apps.content.assistant import get_topics
from apps.content.packages import NEQUI_NUMBER, quote, trip
from apps.core.templatetags.assistant import assistant

from .forms import VisitorInquiryForm
from .models import VisitorInquiry
from .questions import GENERIC_WORDS, MIN_WORDS, is_concrete_question

REJECTED = ["", "Hola", "Hola buenas tardes", "Quiero información por favor", "precio", ". . .",
            "Hola, más información sobre San Cipriano", "Hello I want information please", "a b c d"]
ACCEPTED = ["¿Tienen cupo para el 5 de enero?", "Do you have space on Saturday?", "¿Aceptan perros pequeños allá?",
            "Haben Sie am Samstag Platz?"]

# What visitors type -> topic that must answer
EXPECTED_TOPICS = {
    "cuanto cuesta la brujita": "brujita_price",
    "¿Cuánto vale la entrada?": "entrance",
    "precio pasadía": "day_trip",
    "cuánto cuesta ir a pasar el día": "day_trip",
    "¿Las brujitas funcionan todos los días?": "brujita_hours",
    "a qué hora sale la brujita": "brujita_hours",
    "cuanto cuesta dormir allá": "stay",
    "cuánto vale la noche": "stay",
    "cuanto cobra el guia": "guide",
    "dónde parqueo el carro": "parking",
    "hay parqueadero": "parking",
    "cómo llego desde cali": "get_there",
    "puedo llevar mi perro": "forbidden",
    "los niños pagan": "kids",
    "cuanto cuesta": "prices",
    "reciben nequi": "pay",
    "a qué nequi consigno": "deposit",
    "cómo envío el comprobante": "deposit",
    "cuánto es el anticipo": "deposit",
    "tienen cupo para enero": "advance",
    "hay wifi": "pay",
    "de dónde salen las brujitas": "brujita_where",
    "se puede parquear en Zaragoza": "parking",
    "puedo pagar con paypal": "deposit",
    "how much is the brujita": "brujita_price",
    "where can I park": "parking",
    "price per night": "stay",
    "does it run every day": "brujita_hours",
    "wo kann ich parken": "parking",
    "está abierto hoy?": "open",
    "a qué hora cierra el parque": "open",
    "abren el 25 de diciembre": "open",
    "are you open today": "open",
    "ist heute geöffnet": "open",
    "es un parque natural?": "palenque",
    "qué es un palenque": "palenque",
    "quién maneja las brujitas": "who_runs",
    "puedo reservar la brujita con ustedes": "who_runs",
    "los puedo llamar": "call",
    "hay parque para el carro": "parking",
    "xyz qwerty": None,
}


def inquiry(**changes):
    arrival = date.today() + timedelta(days=10)
    data = {
        "full_name": "Ana", "phone": "+57 300 123 4567", "email": "ana@example.com", "city": "Cali",
        "country": "Colombia", "estimated_arrival": arrival, "estimated_departure": arrival + timedelta(days=2),
        "number_of_people": 4, "number_of_children": 0, "services": ["hospedaje"], "package": "stay",
        "special_requests": "¿Tienen cupo para cuatro adultos?", "privacy_consent": "on",
    }
    data.update(changes)
    return data


class MandatoryDetailsTests(TestCase):
    def test_question_rule(self):
        for text in REJECTED:
            self.assertFalse(is_concrete_question(text), text)
        for text in ACCEPTED:
            self.assertTrue(is_concrete_question(text), text)

    def test_form_requires_people_dates_and_question(self):
        self.assertTrue(VisitorInquiryForm(inquiry()).is_valid())
        for field in ("number_of_people", "estimated_arrival", "estimated_departure", "special_requests", "package"):
            self.assertIn(field, VisitorInquiryForm(inquiry(**{field: ""})).errors)
        self.assertIn("number_of_people", VisitorInquiryForm(inquiry(number_of_people=0)).errors)

    def test_rejected_form_keeps_text_and_saves_nothing(self):
        response = self.client.post("/visitantes/planifica/", inquiry(special_requests="Hola información"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Escribe una pregunta concreta")
        self.assertContains(response, 'value="ana@example.com"')
        self.assertEqual(VisitorInquiry.objects.count(), 0)

    def test_valid_form_message_has_nights(self):
        response = self.client.post("/visitantes/planifica/", inquiry(), follow=True)
        self.assertContains(response, "Noches%3A%202")
        # 4 people, 2 nights: deposit 4 x 2 x 20.000
        self.assertContains(response, "$160.000")
        self.assertContains(response, NEQUI_NUMBER)

    def test_dates_must_match_package(self):
        self.assertIn("estimated_departure", VisitorInquiryForm(inquiry(package="guide")).errors)
        same_day = inquiry()["estimated_arrival"]
        self.assertTrue(VisitorInquiryForm(inquiry(package="guide", estimated_departure=same_day)).is_valid())
        self.assertIn("estimated_departure", VisitorInquiryForm(inquiry(estimated_departure=same_day)).errors)

    def test_prices_given_by_the_owner(self):
        self.assertEqual(quote("stay", 1), {"total": 140000, "deposit": 20000, "balance": 120000})
        self.assertEqual(quote("guide", 0), {"total": 75000, "deposit": 5000, "balance": 70000})
        self.assertEqual(quote("stay_guide", 1)["deposit"], 25000)
        self.assertEqual(quote("stay_guide", 2), {"total": 355000, "deposit": 45000, "balance": 310000})

    def test_api_requires_the_same_details(self):
        data = {k: str(v) if isinstance(v, date) else v for k, v in inquiry().items()}
        url = "/api/v1/visitors/inquiry/"
        bad = dict(data)
        bad.pop("number_of_people")
        self.assertEqual(self.client.post(url, bad, content_type="application/json").status_code, 400)
        self.assertEqual(self.client.post(url, data, content_type="application/json").status_code, 201)
        own_day_trip = dict(data, services=["entrada"], estimated_departure=data["estimated_arrival"])
        self.assertEqual(self.client.post(url, own_day_trip, content_type="application/json").status_code, 400)


class SiteTests(TestCase):
    maxDiff = None
    PAGES = ["/", "/ayuda/", "/visitantes/servicios/", "/visitantes/planifica/", "/visitantes/gracias/",
             "/precios-san-cipriano/", "/brujitas-san-cipriano/", "/como-llegar-a-san-cipriano/",
             "/es-seguro-visitar-san-cipriano/", "/san-cipriano-desde-buenaventura/", "/contenido/contacto/",
             "/contenido/preguntas/", "/no-existe/"]

    def test_no_direct_whatsapp_links(self):
        for prefix in ("", "/en", "/de"):
            for page in self.PAGES:
                response = self.client.get(prefix + page)
                self.assertIn(response.status_code, (200, 404), prefix + page)
                html = response.content.decode()
                self.assertIsNone(re.search(r'href="https://(wa\.me|api\.whatsapp)', html), prefix + page)
                self.assertIn('id="assistant-form"', html, prefix + page)

    def test_always_open_and_assistant_first(self):
        for page in ("/", "/ayuda/", "/contenido/preguntas/"):
            html = self.client.get(page).content.decode()
            self.assertIn("siempre está abierto", html, page)
            self.assertIn("Es un palenque", html, page)
            self.assertIn("data-ask-open", html, page)
        self.assertNotIn("06:00-18:00", html)
        self.assertContains(self.client.get("/contenido/contacto/"), "escribe antes de llamar")

    def test_calculator(self):
        two = trip(2, 2, 1)
        self.assertEqual(two["deposit"], 90000)  # owner's example: 45.000 per person
        self.assertEqual(two["balance"], 620000)
        self.assertEqual(two["trip"], two["deposit"] + two["balance"] + two["local"])
        self.assertEqual(trip(1, 0, 0)["trip"], 35000)
        for page in ("/", "/visitantes/servicios/", "/precios-san-cipriano/", "/ayuda/"):
            html = self.client.get(page).content.decode()
            self.assertEqual(html.count('id="calculadora"'), 1, page)
            self.assertIn("$250.000", html, page)  # starts with 1 person, 1 night
            self.assertIn('data-wa-people="1"', html, page)
            self.assertIn('data-wa-nights="1"', html, page)
            self.assertIn('data-copy="3113111669"', html, page)
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed")
        cases = [(1, 0, 0), (1, 0, 1), (2, 2, 1), (4, 1, 0), (100, 15, 1)]
        script = Path(settings.BASE_DIR) / "static" / "js" / "calculator.js"
        code = (
            f"const c=require({json.dumps(str(script))});const d={json.dumps(assistant({})['assistant_data'], default=str)};"
            f"console.log(JSON.stringify({json.dumps(cases)}.map(x=>c.trip(x[0],x[1],x[2],d))))"
        )
        out = json.loads(subprocess.run([node, "-e", code], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(out, [trip(*case) for case in cases])

    def test_assistant_answers(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed")
        script = Path(settings.BASE_DIR) / "static" / "js" / "assistant.js"
        payload = {
            "topics": get_topics(), "generic": GENERIC_WORDS, "minWords": MIN_WORDS,
            "asked": list(EXPECTED_TOPICS), "texts": REJECTED + ACCEPTED,
        }
        code = (
            "const a=require(process.argv[1]);let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{"
            "const d=JSON.parse(s);console.log(JSON.stringify({t:d.asked.map(q=>(a.findTopic(q,d.topics)||{}).id||null),"
            "c:d.texts.map(x=>a.isConcrete(x,d))}))})"
        )
        out = subprocess.run([node, "-e", code, str(script)], input=json.dumps(payload), capture_output=True,
                             text=True, encoding="utf-8", check=True, timeout=30)
        result = json.loads(out.stdout)
        self.assertEqual(dict(zip(EXPECTED_TOPICS, result["t"])), EXPECTED_TOPICS)
        self.assertEqual(result["c"], [False] * len(REJECTED) + [True] * len(ACCEPTED))

    def test_assistant_calculates_plans(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed")
        script = Path(settings.BASE_DIR) / "static" / "js" / "assistant.js"
        expected = {
            "cuánto valen 2 noches con guía para 4 personas": ["stay_guide", 2, 4],
            "somos 3 y queremos dos noches": ["stay", 2, 3],
            "una noche sin guía": ["stay", 1, 1],
            "salida con guía para 5 personas": ["guide", 0, 5],
            "two nights with guide for 2 people": ["stay_guide", 2, 2],
            "zwei Nächte für 3 Personen": ["stay", 2, 3],
            "cuánto cuesta la noche": None,
            "hay guía": None,
        }
        payload = {"data": assistant({})["assistant_data"], "asked": list(expected)}
        code = (
            "const a=require(process.argv[1]);let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{"
            "const {data,asked}=JSON.parse(s);console.log(JSON.stringify({p:asked.map(q=>{const r=a.parsePlan(q,data);"
            "return r&&[r.id,r.nights,r.people]}),q:['stay','stay_guide','guide'].map(k=>a.quote(k,2,4,data))}))})"
        )
        out = subprocess.run([node, "-e", code, str(script)], input=json.dumps(payload), capture_output=True,
                             text=True, encoding="utf-8", check=True, timeout=30)
        result = json.loads(out.stdout)
        self.assertEqual(dict(zip(expected, result["p"])), expected)
        # Browser and server calculate the same
        self.assertEqual(result["q"], [quote(k, 2, 4) for k in ("stay", "stay_guide", "guide")])
