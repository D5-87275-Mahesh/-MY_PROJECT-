from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('download_table_json/', views.download_table_json, name='download_table_json'),
]
