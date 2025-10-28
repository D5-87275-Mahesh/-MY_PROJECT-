from django.db import models


class ISSOverpassEvent(models.Model):
    """
    Represents one ISS (International Space Station) overpass event
    fetched from N2YO API, Playwright, or any satellite tracking source.
    """

    LOCATION_CHOICES = [
        ("Bangalore", "Bangalore"),
        ("Chennai", "Chennai"),
        ("Delhi", "Delhi"),
    ]

    VISIBILITY_CHOICES = [
        ("visible", "Visible"),
        ("good", "Good"),
        ("daylight", "Daylight"),
        ("poor", "Poor"),
        ("unknown", "Unknown"),
    ]

    location = models.CharField(
        max_length=50,
        choices=LOCATION_CHOICES,
        db_index=True,
        help_text="Observer's location (city name)."
    )

    start_time = models.DateTimeField(
        help_text="Time when ISS pass starts (UTC)."
    )

    end_time = models.DateTimeField(
        help_text="Time when ISS pass ends (UTC)."
    )

    max_elevation = models.FloatField(
        help_text="Maximum elevation angle (degrees) during the pass."
    )

    duration = models.IntegerField(
        help_text="Total pass duration in seconds."
    )

    visibility = models.CharField(
        max_length=20,
        choices=VISIBILITY_CHOICES,
        default="unknown",
        help_text="Visibility condition of the pass."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Record creation timestamp."
    )

    class Meta:
        db_table = "iss_overpass_events"
        ordering = ["-start_time"]
        verbose_name = "ISS Overpass Event"
        verbose_name_plural = "ISS Overpass Events"

    def __str__(self):
        return f"{self.location} — {self.start_time:%Y-%m-%d %H:%M UTC}"

    @property
    def duration_minutes(self):
        """Return duration in minutes (rounded to 2 decimals)."""
        return round(self.duration / 60.0, 2)
