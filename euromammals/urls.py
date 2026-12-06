"""euromammals URL Configuration

Authors: Luca Delucchi (Fondazione Edmund Mach), Claude (Anthropic)

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from django.conf.urls import include
from django.views.i18n import JavaScriptCatalog
from django.conf.urls.static import static
from django.conf import settings
import website.views as wviews

js_info_dict = {
    "domain": "django",
    "packages": None,
}

urlpatterns = [
    path("mammalsadmin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", wviews.homepage),
    path("contact/", wviews.contact_view),
    path("mailinglists/", wviews.mailing),
    path("logos/", wviews.logos),
    path("events/", wviews.events),
    path("event/<int:idd>/", wviews.event),
    path("pagers/", wviews.pagers),
    path("pubs/", wviews.publications),
    path("education/", wviews.educational),
    path("database/", wviews.database),
    path("euroboar/", wviews.project, {"projct": "EUROBOAR"}),
    path("eurolynx/", wviews.project, {"projct": "EUROLYNX"}),
    path("eurosmallmammals/", wviews.project, {"projct": "EUROSMALLMAMMALS"}),
    path("eurowildcat/", wviews.project, {"projct": "EUROWILDCAT"}),
    path("eurodeer/", wviews.project, {"projct": "EURODEER"}),
    path("eureddeer/", wviews.project, {"projct": "EUREDDEER"}),
    path("euroibex/", wviews.project, {"projct": "EUROIBEX"}),
    path("eurojackal/", wviews.project, {"projct": "EUROJACKAL"}),
    path("afrimove/", wviews.project, {"projct": "AfriMove"}),
    path("euroraccoon/", wviews.project, {"projct": "EURORACCOON"}),
    path("euroleporid/", wviews.project, {"projct": "EUROLEPORID"}),
    path("eurotter/", wviews.project, {"projct": "EUROTTER"}),
    path("i18n/", include("django.conf.urls.i18n")),
    path(
        "jsi18n/", JavaScriptCatalog.as_view(), js_info_dict, name="javascript_catalog"
    ),
    path("captcha/", include("captcha.urls")),
    path("termofuse/", wviews.term_of_use),
    path("metadata/<str:project>/", wviews.metadata),
    path("movement/<str:projct>/", wviews.movement),
    path("api/", include("api.urls")),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
