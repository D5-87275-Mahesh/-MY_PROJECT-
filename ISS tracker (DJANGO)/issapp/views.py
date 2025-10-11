
from datetime import datetime
from dateutil import tz
import pytz
import requests

from django.utils.timezone import localtime
from django.utils.timezone import make_aware, localtime
from django.http import JsonResponse

from django.conf import settings
from django.shortcuts import render
from .models import ISSPass

# Predefined observer locations
OBSERVER_LOCATIONS = {
    "Bengaluru": {"lat": 12.9716, "lng": 77.5946, "alt": 900},
    "Chennai": {"lat": 13.0827, "lng": 80.2707, "alt": 6},
    "Delhi": {"lat": 28.6139, "lng": 77.2090, "alt": 216},
}

def to_local_str(dt):
    """Convert UTC datetime to local India time string."""
    if not dt:
        return ""
    local = dt.astimezone(tz.gettz("Asia/Kolkata"))
    return local.strftime("%Y-%m-%d %H:%M:%S %Z")

def fetch_iss_passes(norad_id, location_name, lat, lng, alt, days, min_visibility):
    """Fetch upcoming passes from N2YO API and save/update in PostgreSQL."""
    url = (
        f"https://api.n2yo.com/rest/v1/satellite/visualpasses/"
        f"{norad_id}/{lat}/{lng}/{alt}/{days}/{min_visibility}"
        f"&apiKey={settings.N2YO_API_KEY}"
    )
    try:
        res = requests.get(url, timeout=20)
        data = res.json()
    except Exception:
        return []

    passes = data.get("passes", [])
    saved_records = []

    for p in passes:
        obj, _ = ISSPass.objects.update_or_create(
            norad_id=norad_id,
            location=location_name,
            startUTC=p.get("startUTC"),
            defaults={
                "endUTC": p.get("endUTC"),
                "maxUTC": p.get("maxUTC"),
                "maxEl": p.get("maxEl"),
                "duration": p.get("duration"),
                "startVisibility": p.get("startVisibility"),
            }
        )
        saved_records.append(obj)

    return saved_records

def index(request):
    # Read global filter params from GET
    norad_id = int(request.GET.get("id", 25544))
    days = int(request.GET.get("days", 10))
    min_vis = int(request.GET.get("min_visibility", 200))

    now_ts = int(datetime.utcnow().timestamp())

    # Fetch upcoming passes for all 3 cities if DB has none for the next period
    for loc_name, loc_data in OBSERVER_LOCATIONS.items():
        future_exists = ISSPass.objects.filter(
            norad_id=norad_id,
            location=loc_name,
            startUTC__gte=now_ts
        ).exists()
        if not future_exists:
            fetch_iss_passes(
                norad_id,
                loc_name,
                loc_data["lat"],
                loc_data["lng"],
                loc_data["alt"],
                days,
                min_vis
            )

    # Load all stored passes (past and future)
    records = ISSPass.objects.filter(location__in=OBSERVER_LOCATIONS.keys()).order_by("startUTC")

    # Locations for dropdown (only predefined 3 cities)
    locations = list(OBSERVER_LOCATIONS.keys())

    # Apply GET filters
    from_time_raw = request.GET.get("from_time")
    to_time_raw = request.GET.get("to_time")
    loc_filter = request.GET.get("location", "")

    filtered = records

    # Filter by from_time
    if from_time_raw:
        try:
            from_dt = datetime.fromisoformat(from_time_raw).replace(tzinfo=tz.gettz("Asia/Kolkata"))
            filtered = [
                r for r in filtered
                if datetime.fromtimestamp(r.startUTC, tz=pytz.UTC) >= from_dt.astimezone(pytz.UTC)
            ]
        except Exception:
            pass

    # Filter by to_time
    if to_time_raw:
        try:
            to_dt = datetime.fromisoformat(to_time_raw).replace(tzinfo=tz.gettz("Asia/Kolkata"))
            filtered = [
                r for r in filtered
                if datetime.fromtimestamp(r.endUTC, tz=pytz.UTC) <= to_dt.astimezone(pytz.UTC)
            ]
        except Exception:
            pass

    # Filter by location
    if loc_filter in OBSERVER_LOCATIONS:
        filtered = [r for r in filtered if r.location == loc_filter]

    # Prepare data for template
    rows = []
    for r in filtered:
        start_dt = datetime.fromtimestamp(r.startUTC, tz=pytz.UTC)
        end_dt = datetime.fromtimestamp(r.endUTC, tz=pytz.UTC)
        rows.append({
            "location": r.location,
            "start_local": to_local_str(start_dt),
            "end_local": to_local_str(end_dt),
            "max_elevation": r.maxEl or "",
            "duration": r.duration or "",
            "visibility": r.startVisibility or "",
        })
    

    context = {
        "rows": rows,
        "locations": sorted(locations),
        "filters": {
            "from_time": from_time_raw or "",
            "to_time": to_time_raw or "",
            "location": loc_filter or "",
        },
        "total": len(rows),
    }

    return render(request, "issapp/index.html", context)

def get_visibility_status(duration):
    if not duration or duration <= 0:
        return "Not visible"
    elif duration < 30:
        return "Barely visible"
    else:
        return "Full visible"


def download_table_json(request):
    records = ISSPass.objects.all()
    data = []
    for r in records:
        start_dt = localtime(make_aware(datetime.utcfromtimestamp(r.startUTC), pytz.UTC)) if r.startUTC else None
        end_dt = localtime(make_aware(datetime.utcfromtimestamp(r.endUTC), pytz.UTC)) if r.endUTC else None

        visibility_status = get_visibility_status(r.startVisibility)  # Or r.duration

        data.append({
            'location': r.location,
            'start_local': start_dt.strftime('%Y-%m-%d %H:%M:%S') if start_dt else None,
            'end_local': end_dt.strftime('%Y-%m-%d %H:%M:%S') if end_dt else None,
            'maxEl': r.maxEl,
            'duration': r.duration,
            'visibility': visibility_status,
        })
    return JsonResponse(data, safe=False)


# from datetime import datetime
# from dateutil import tz
# import pytz
# from django.shortcuts import render
# from django.http import JsonResponse
# from issapp.models import ISSPass

# # Predefined locations
# OBSERVER_LOCATIONS = {
#     "Bengaluru": {"lat": 12.9716, "lng": 77.5946, "alt": 900},
#     "Chennai": {"lat": 13.0827, "lng": 80.2707, "alt": 6},
#     "Delhi": {"lat": 28.6139, "lng": 77.2090, "alt": 216},
# }

# def to_local_str(dt):
#     """Convert UTC datetime to local India time string."""
#     if not dt:
#         return ""
#     local = dt.astimezone(tz.gettz("Asia/Kolkata"))
#     return local.strftime("%Y-%m-%d %H:%M:%S %Z")

# def get_visibility_status(duration):
#     if not duration or duration <= 0:
#         return "Not visible"
#     elif duration < 30:
#         return "Barely visible"
#     else:
#         return "Full visible"

# def index(request):
#     records = ISSPass.objects.filter(location__in=OBSERVER_LOCATIONS.keys()).order_by("startUTC")

#     # Filters
#     loc_filter = request.GET.get("location", "")
#     filtered = records
#     if loc_filter in OBSERVER_LOCATIONS:
#         filtered = [r for r in filtered if r.location == loc_filter]

#     # Prepare table rows
#     rows = []
#     for r in filtered:
#         start_dt = datetime.fromtimestamp(r.startUTC, tz=pytz.UTC)
#         end_dt = datetime.fromtimestamp(r.endUTC, tz=pytz.UTC)
#         rows.append({
#             "location": r.location,
#             "start_local": to_local_str(start_dt),
#             "end_local": to_local_str(end_dt),
#             "max_elevation": r.maxEl or "",
#             "duration": r.duration or "",
#             "visibility": get_visibility_status(r.startVisibility),
#         })

#     context = {
#         "rows": rows,
#         "locations": sorted(OBSERVER_LOCATIONS.keys()),
#         "filters": {"location": loc_filter or ""},
#         "total": len(rows),
#     }

#     return render(request, "issapp/index.html", context)

# def download_table_json(request):
#     records = ISSPass.objects.all()
#     data = []
#     for r in records:
#         start_dt = datetime.fromtimestamp(r.startUTC, tz=pytz.UTC)
#         end_dt = datetime.fromtimestamp(r.endUTC, tz=pytz.UTC)
#         data.append({
#             "location": r.location,
#             "start_local": to_local_str(start_dt),
#             "end_local": to_local_str(end_dt),
#             "maxEl": r.maxEl,
#             "duration": r.duration,
#             "visibility": get_visibility_status(r.startVisibility),
#         })
#     return JsonResponse(data, safe=False)
