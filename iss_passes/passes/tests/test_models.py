import pytest
from passes.models import ISSOverpassEvent
from datetime import datetime, timedelta

@pytest.mark.django_db
def test_create_iss_event():
    start = datetime.now()
    end = start + timedelta(minutes=5)
    event = ISSOverpassEvent.objects.create(
        location='Bangalore',
        start_time=start,
        end_time=end,
        max_elevation=45.5,
        duration=300,
        visibility='good',
    )
    assert ISSOverpassEvent.objects.count() == 1
    assert str(event.location) == 'Bangalore'
