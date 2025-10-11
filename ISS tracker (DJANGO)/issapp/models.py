from django.db import models

class ISSPass(models.Model):
    norad_id = models.IntegerField()
    location = models.CharField(max_length=100)
    startUTC = models.BigIntegerField()
    endUTC = models.BigIntegerField()
    maxUTC = models.BigIntegerField(null=True, blank=True)
    maxEl = models.FloatField(null=True, blank=True)
    duration = models.IntegerField(null=True, blank=True)
    startVisibility = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.location} - {self.startUTC}"
