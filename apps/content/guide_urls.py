"""
Travel guide URLs — keyword-rich slugs served at the site root
(e.g. /como-llegar-a-san-cipriano/) so each guide can rank for its search intent.
"""

from django.urls import path

from .views import GuideView

app_name = "guides"

urlpatterns = [
    path(
        "como-llegar-a-san-cipriano/",
        GuideView.as_view(template_name="guides/how_to_get.html", guide_key="how_to_get"),
        name="how_to_get",
    ),
    path(
        "precios-san-cipriano/",
        GuideView.as_view(template_name="guides/prices.html", guide_key="prices"),
        name="prices",
    ),
    path(
        "brujitas-san-cipriano/",
        GuideView.as_view(template_name="guides/brujitas.html", guide_key="brujitas"),
        name="brujitas",
    ),
    path(
        "que-hacer-en-san-cipriano/",
        GuideView.as_view(template_name="guides/things_to_do.html", guide_key="things_to_do"),
        name="things_to_do",
    ),
    path(
        "ayuda/",
        GuideView.as_view(template_name="guides/help.html", guide_key="help"),
        name="help",
    ),
    path(
        "san-cipriano-desde-buenaventura/",
        GuideView.as_view(template_name="guides/from_buenaventura.html", guide_key="from_buenaventura"),
        name="from_buenaventura",
    ),
    path(
        "que-llevar-a-san-cipriano/",
        GuideView.as_view(template_name="guides/what_to_bring.html", guide_key="what_to_bring"),
        name="what_to_bring",
    ),
    path(
        "es-seguro-visitar-san-cipriano/",
        GuideView.as_view(template_name="guides/is_safe.html", guide_key="is_safe"),
        name="is_safe",
    ),
    path(
        "mejor-epoca-para-visitar-san-cipriano/",
        GuideView.as_view(template_name="guides/best_time.html", guide_key="best_time"),
        name="best_time",
    ),
    path(
        "san-cipriano-con-ninos/",
        GuideView.as_view(template_name="guides/with_kids.html", guide_key="with_kids"),
        name="with_kids",
    ),
]
