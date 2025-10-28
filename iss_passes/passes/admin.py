from django.contrib import admin
from .models import ISSOverpassEvent

@admin.register(ISSOverpassEvent)
class ISSOverpassEventAdmin(admin.ModelAdmin):
    list_display = ('location', 'start_time', 'end_time', 'max_elevation', 'duration', 'visibility')
    list_filter = ('location', 'visibility')
