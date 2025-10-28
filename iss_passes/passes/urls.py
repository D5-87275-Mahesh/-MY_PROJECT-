from django.urls import path
from .iommi_views import iss_passes_view

urlpatterns = [
    path('', iss_passes_view, name='iss_passes'),
]
