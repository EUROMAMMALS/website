"""
Authors: Luca Delucchi (Fondazione Edmund Mach), Claude (Anthropic)
"""

from django.core.cache import cache
from django.http import HttpResponse, JsonResponse
from euromammals.functions import animal_track
from euromammals.functions import animals_with_gps
from euromammals.functions import metadata_per_group
from euromammals.functions import user_study_areas
from euromammals.functions import metadata_to_eml


# Create your views here.
def metadata(request, projct, area_id=None):
    """Function to return project"""
    format = request.GET.get("format", None)
    try:
        user_projs = list(
            [i.lower() for i in request.user.projects.values_list("name", flat=True)]
        )
    except Exception:
        user_projs = []
    if projct not in user_projs:
        return HttpResponse(
            content=f"Project {projct} not available for user {request.user}"
        )
    proj = projct.lower()
    if proj in ("eurodeer", "eureddeer"):
        ORDER = "Artiodactyla"
        FAMILY = "Cervidae"
        SPECIE = "Cervus elaphus"
        COMMON_NAME = "Roe Deer"
    elif proj == "euroboar":
        ORDER = "Artiodactyla"
        FAMILY = "Suidae"
        SPECIE = "Sus scrofa"
        COMMON_NAME = "Wild boar"
    elif proj == "eurolynx":
        ORDER = "Carnivora"
        FAMILY = "Felidae"
        SPECIE = "Felis lynx"
        COMMON_NAME = "Lynx"
    elif proj == "eurowildcat":
        ORDER = "Carnivora"
        FAMILY = "Felidae"
        SPECIE = "Felis silvestris"
        COMMON_NAME = "European Wildcat"
    elif proj == "euroibex":
        ORDER = "Artiodactyla"
        FAMILY = "Bovidae"
        SPECIE = "Capra aegagrus"
        COMMON_NAME = "Ibex"
    elif proj == "eurojackal":
        ORDER = "Carnivora"
        FAMILY = "Canidae"
        SPECIE = "Canis aureus"
        COMMON_NAME = "Jackal"
    elif proj == "euroraccoon":
        ORDER = "Carnivora"
        FAMILY = "Procyonidae"
        SPECIE = "Procyon lotor"
        COMMON_NAME = "Raccoon"

    proj = f"{proj}_db"
    data = metadata_per_group(
        proj,
        order_name=ORDER,
        family=FAMILY,
        species=SPECIE,
        common_name=COMMON_NAME,
        study_area_id=area_id,
    )
    if format in ("gbif", "GBIF") and not area_id:
        return HttpResponse(
            content="Error: GBIF format is available only for singular study area",
            content_type="application/json",
            status=500,
        )
    elif format in ("gbif", "GBIF") and area_id:
        data = metadata_to_eml(data)
        conttype = "text/xml"
    else:
        conttype = "application/json"
    return HttpResponse(content=data, content_type=conttype)


def _user_projects(request):
    """Return the lowercase names of the projects of the logged user"""
    try:
        return [i.lower() for i in request.user.projects.values_list("name", flat=True)]
    except Exception:
        return []


def animals(request, projct):
    """Return the animals with GPS data of a project"""
    projct = projct.lower()
    if projct not in _user_projects(request):
        return JsonResponse(
            {"error": f"Project {projct} not available for user {request.user}"},
            status=403,
        )
    dbname = f"{projct}_db"
    data = animals_with_gps(dbname, user_study_areas(request.user, dbname))
    if data is None:
        return JsonResponse(
            {"error": f"GPS data not available for project {projct}"}, status=404
        )
    return JsonResponse({"animals": data})


def track(request, projct, animal_id):
    """Return the GPS track of a single animal"""
    projct = projct.lower()
    if projct not in _user_projects(request):
        return JsonResponse(
            {"error": f"Project {projct} not available for user {request.user}"},
            status=403,
        )
    cache_key = f"movement_track_{projct}_{animal_id}"
    data = cache.get(cache_key)
    if data is None:
        data = animal_track(f"{projct}_db", animal_id)
        if data:
            cache.set(cache_key, data, 60 * 60 * 12)
    if data is None:
        return JsonResponse(
            {"error": f"GPS data not available for project {projct}"}, status=404
        )
    if not data:
        return JsonResponse({"error": f"Animal {animal_id} not found"}, status=404)
    areas = user_study_areas(request.user, f"{projct}_db")
    if areas is not None and data["animal"]["group_id"] not in areas:
        return JsonResponse(
            {"error": f"Animal {animal_id} is not in the study areas of your research group"},
            status=403,
        )
    return JsonResponse(data)
