"""
Authors: Luca Delucchi (Fondazione Edmund Mach), Claude (Anthropic)
"""

from django.urls import path

from . import views

urlpatterns = [
    path("metadata/<str:projct>/", views.metadata),
    path("metadata/<str:projct>/<int:area_id>/", views.metadata),
    path("animals/<str:projct>/", views.animals),
    path("track/<str:projct>/<int:animal_id>/", views.track),
]
