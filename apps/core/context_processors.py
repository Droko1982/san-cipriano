"""
Context processors for global template variables.
"""

import re
from urllib.parse import quote

from django.conf import settings
from django.utils.translation import get_language


def site_settings(request):
    """
    Add site configuration to all templates.
    Works without database - uses settings directly.
    """
    # Try to load from database if available, otherwise use settings
    config = None
    try:
        from .models import SiteConfiguration
        config = SiteConfiguration.get_config()
    except Exception:
        pass

    # Get dynamic visitor count from database
    visitor_count = getattr(settings, "VISITOR_COUNTER_INITIAL", 180)
    try:
        from apps.visitors.models import VisitorCounter
        counter = VisitorCounter.get_counter()
        visitor_count = counter.total_count
    except Exception:
        pass

    # Build translated URLs for language switcher
    languages_with_urls = []
    current_path = request.path

    # Get all language codes
    all_lang_codes = [code for code, name in getattr(settings, "LANGUAGES", [("es", "Español")])]

    # Strip any existing language prefix from the path
    # This regex matches /xx/ at the start where xx is a valid language code
    lang_prefix_pattern = r'^/(' + '|'.join(all_lang_codes) + ')/'
    base_path = re.sub(lang_prefix_pattern, '/', current_path)

    for lang_code, lang_name in getattr(settings, "LANGUAGES", [("es", "Español")]):
        # Spanish (default) has no prefix, other languages get prefix
        if lang_code == 'es':
            translated_path = base_path
        else:
            translated_path = f'/{lang_code}{base_path}'

        languages_with_urls.append({
            'code': lang_code,
            'name': lang_name,
            'url': translated_path,
        })

    community_whatsapp = getattr(config, "community_whatsapp", None) or getattr(settings, "COMMUNITY_WHATSAPP", "+573160592569")

    # Prefilled WhatsApp "quote request" so direct contacts already ask the
    # visitor for the details the community needs to quote (dates, people, services).
    quote_msg = (
        "Hola San Cipriano 🌿 Quiero una cotización para mi visita.\n\n"
        "📅 Fechas (llegada y salida): \n"
        "👥 Número de personas (y menores): \n"
        "🎯 Paquete o servicios que me interesan (Paquete Estadía, Paquete Estadía + Guía, otros): \n\n"
        "¡Gracias!"
    )
    _wa_number = community_whatsapp.lstrip("+").replace(" ", "")
    whatsapp_quote_url = f"https://wa.me/{_wa_number}?text={quote(quote_msg)}"

    # One prefilled message per package, so the community knows the package and
    # the deposit to ask for (prices confirmed 2026-12-10, see apps/content/guides.py).
    def _package_msg(package, deposit):
        return (
            f"Hola San Cipriano 🌿 Quiero reservar el {package}.\n\n"
            "📅 Fechas (llegada y salida): \n"
            "👥 Número de personas (y menores): \n\n"
            f"Por favor envíenme los datos de Nequi para pagar el anticipo de {deposit} por persona. ¡Gracias!"
        )

    whatsapp_package_stay_url = f"https://wa.me/{_wa_number}?text=" + quote(_package_msg(
        "Paquete Estadía ($140.000 por persona por noche: hospedaje + 3 comidas)", "$20.000"))
    whatsapp_package_guide_url = f"https://wa.me/{_wa_number}?text=" + quote(_package_msg(
        "Paquete Estadía + Guía ($215.000 por persona: hospedaje, 3 comidas y guía con chaleco y flotador)",
        "$25.000"))

    # Open Graph locales (language_TERRITORY): current page + the other site languages.
    og_map = {"es": "es_CO", "en": "en_US", "fr": "fr_FR", "de": "de_DE", "it": "it_IT", "pt": "pt_BR"}
    current_lang = (get_language() or "es")[:2]
    og_locale = og_map.get(current_lang, "es_CO")
    og_locale_alternates = [v for k, v in og_map.items() if v != og_locale]

    from apps.content.guides import PRICES_UPDATED

    return {
        "prices_updated": PRICES_UPDATED,
        "og_locale": og_locale,
        "og_locale_alternates": og_locale_alternates,
        "site_config": config,
        "site_name": getattr(config, "site_name", None) or getattr(settings, "SITE_NAME", "San Cipriano"),
        "site_tagline": getattr(config, "tagline", None) or getattr(settings, "SITE_TAGLINE", "Reserva Natural Comunitaria"),
        "community_whatsapp": community_whatsapp,
        "whatsapp_quote_url": whatsapp_quote_url,
        "whatsapp_package_stay_url": whatsapp_package_stay_url,
        "whatsapp_package_guide_url": whatsapp_package_guide_url,
        "available_languages": getattr(settings, "LANGUAGES", [("es", "Español")]),
        "languages_with_urls": languages_with_urls,
        "visitor_count": visitor_count,
    }
