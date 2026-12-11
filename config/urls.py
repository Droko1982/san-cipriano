"""
URL configuration for San Cipriano project.
Sitio web oficial de la comunidad de San Cipriano, Colombia.
"""

from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import RedirectView

from apps.core.views import BingSiteAuthView, GoogleVerificationView, RobotsTxtView, SitemapView

# Admin customization
admin.site.site_header = "San Cipriano - Administración"
admin.site.site_title = "San Cipriano Admin"
admin.site.index_title = "Panel de Administración Comunitaria"

# Non-i18n URLs
urlpatterns = [
    # SEO files (must be at root, no language prefix)
    path("sitemap.xml", SitemapView.as_view(), name="sitemap"),
    path("robots.txt", RobotsTxtView.as_view(), name="robots_txt"),
    path("BingSiteAuth.xml", BingSiteAuthView.as_view(), name="bing_site_auth"),

    # Google Search Console verification (dynamic URL)
    path("<str:verification_code>.html", GoogleVerificationView.as_view(), name="google_verification"),

    # /blog/ never existed on this site but gets external hits: send them home (301).
    re_path(r"^(?:(?:en|fr|de|it|pt)/)?blog(?:/.*)?$", RedirectView.as_view(url="/", permanent=True)),

    # Language switcher
    path("i18n/", include("django.conf.urls.i18n")),
]

# API Documentation (optional - only if drf_spectacular is installed)
try:
    from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    ]
except ImportError:
    pass

# API endpoints (optional)
try:
    urlpatterns += [
        path("api/v1/visitors/", include("apps.visitors.api_urls")),
        path("api/v1/content/", include("apps.content.api_urls")),
    ]
except Exception:
    pass

# i18n URLs (with language prefix)
urlpatterns += i18n_patterns(
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("visitantes/", include("apps.visitors.urls")),
    path("contenido/", include("apps.content.urls")),
    path("", include("apps.content.guide_urls")),
    prefix_default_language=False,
)

# Debug toolbar (development only, and only when enabled in INSTALLED_APPS)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

    if "debug_toolbar" in settings.INSTALLED_APPS:
        try:
            import debug_toolbar
            urlpatterns = [
                path("__debug__/", include(debug_toolbar.urls)),
            ] + urlpatterns
        except ImportError:
            pass
