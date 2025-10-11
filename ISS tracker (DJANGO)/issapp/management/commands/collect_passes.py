# import os
# import json
# import requests
# from django.core.management.base import BaseCommand
# from django.conf import settings
# from pathlib import Path

# SAT_ID = 25544

# LOCATIONS = {
#     'Bangalore': (12.9715987, 77.5945627, 900),
#     'Chennai': (13.0826802, 80.2707184, 10),
#     'Delhi': (28.6139391, 77.2090212, 216),
# }

# def build_n2yo_url(sat_id: int, lat: float, lng: float, alt: float, days: int=10, min_elev: int=10, api_key: str=None) -> str:
#     api_key = api_key or os.getenv('N2YO_API_KEY')
#     base = f"https://api.n2yo.com/rest/v1/satellite/visualpasses/{sat_id}/{lat}/{lng}/{alt}/{days}/{min_elev}"
#     return f"{base}?apiKey={api_key}"

# class Command(BaseCommand):
#     help = 'Collect ISS passes for predefined locations and store locally'

#     def handle(self, *args, **options):
#         api_key = os.getenv('N2YO_API_KEY')
#         if not api_key:
#             self.stdout.write(self.style.ERROR('Please set N2YO_API_KEY environment variable.'))
#             return

#         out_path = Path(settings.PASSES_JSON)
#         existing = []
#         if out_path.exists():
#             try:
#                 with open(out_path, 'r') as f:
#                     existing = json.load(f)
#             except Exception:
#                 existing = []

#         if isinstance(existing, dict) and 'records' in existing:
#             existing = existing['records']
#         elif not isinstance(existing, list):
#             existing = existing.get('passes', []) if isinstance(existing, dict) else []

#         seen = {(r.get('location'), r.get('startUTC')) for r in existing}
#         new_records = []

#         for loc_name, (lat, lng, alt) in LOCATIONS.items():
#             url = build_n2yo_url(SAT_ID, lat, lng, alt, days=10, min_elev=10, api_key=api_key)
#             print(f'Fetching {loc_name} -> {url}')
#             try:
#                 r = requests.get(url, timeout=20)
#                 r.raise_for_status()
#                 payload = r.json()
#                 passes = payload.get('passes', [])
#                 for p in passes:
#                     rec = dict(p)
#                     rec['location'] = loc_name
#                     rec['startUTC'] = int(rec.get('startUTC')) if rec.get('startUTC') else None
#                     rec['endUTC'] = int(rec.get('endUTC')) if rec.get('endUTC') else None
#                     rec['maxUTC'] = int(rec.get('maxUTC')) if rec.get('maxUTC') else None
#                     key = (loc_name, rec.get('startUTC'))
#                     if key in seen:
#                         continue
#                     seen.add(key)
#                     new_records.append(rec)
#             except Exception as e:
#                 print('Failed to fetch for', loc_name, e)

#         all_records = existing + new_records
#         out_path.parent.mkdir(parents=True, exist_ok=True)
#         with open(out_path, 'w') as f:
#             json.dump({'records': all_records}, f, indent=2)
#         print(f'Wrote {len(new_records)} new records; total now {len(all_records)} to {out_path}')


# import os
# import json
# import requests
# from pathlib import Path
# from datetime import datetime, timedelta
# import pytz
# from django.core.management.base import BaseCommand
# from django.conf import settings
# from issapp.models import ISSPass

# # Predefined locations
# LOCATIONS = {
#     'Bangalore': (12.9715987, 77.5945627, 900),
#     'Chennai': (13.0826802, 80.2707184, 10),
#     'Delhi': (28.6139391, 77.2090212, 216),
# }

# SAT_ID = 25544
# DAYS = 10
# MIN_VISIBILITY = 10  # seconds

# def build_n2yo_url(sat_id, lat, lng, alt, days=DAYS, min_elev=MIN_VISIBILITY, api_key=None):
#     api_key = api_key or os.getenv('N2YO_API_KEY') or settings.N2YO_API_KEY
#     base = f"https://api.n2yo.com/rest/v1/satellite/visualpasses/{sat_id}/{lat}/{lng}/{alt}/{days}/{min_elev}"
#     return f"{base}?apiKey={api_key}"


# class Command(BaseCommand):
#     help = 'Fetch next 10 days ISS passes for predefined locations and update DB'

#     def handle(self, *args, **options):
#         api_key = os.getenv('N2YO_API_KEY') or settings.N2YO_API_KEY
#         if not api_key:
#             self.stdout.write(self.style.ERROR("Please set N2YO_API_KEY environment variable or in settings."))
#             return

#         all_records = []

#         for loc_name, (lat, lng, alt) in LOCATIONS.items():
#             url = build_n2yo_url(SAT_ID, lat, lng, alt, days=DAYS, min_elev=MIN_VISIBILITY, api_key=api_key)
#             print(f"Fetching passes for {loc_name}: {url}")
#             try:
#                 r = requests.get(url, timeout=20)
#                 r.raise_for_status()
#                 payload = r.json()
#                 passes = payload.get("passes", [])
#             except Exception as e:
#                 print(f"Failed to fetch for {loc_name}: {e}")
#                 continue

#             for p in passes:
#                 startUTC = int(p.get("startUTC")) if p.get("startUTC") else None
#                 endUTC = int(p.get("endUTC")) if p.get("endUTC") else None
#                 maxUTC = int(p.get("maxUTC")) if p.get("maxUTC") else None

#                 if startUTC is None:
#                     continue

#                 # Update or create record in DB
#                 obj, created = ISSPass.objects.update_or_create(
#                     norad_id=SAT_ID,
#                     location=loc_name,
#                     startUTC=startUTC,
#                     defaults={
#                         "endUTC": endUTC,
#                         "maxUTC": maxUTC,
#                         "maxEl": p.get("maxEl"),
#                         "duration": p.get("duration"),
#                         "startVisibility": p.get("startVisibility"),
#                     }
#                 )
#                 all_records.append({
#                     "location": loc_name,
#                     "startUTC": startUTC,
#                     "endUTC": endUTC,
#                     "maxUTC": maxUTC,
#                     "maxEl": p.get("maxEl"),
#                     "duration": p.get("duration"),
#                     "startVisibility": p.get("startVisibility"),
#                 })

#         # Optional: Save JSON backup
#         out_path = Path(settings.BASE_DIR) / "iss_passes_backup.json"
#         out_path.parent.mkdir(parents=True, exist_ok=True)
#         with open(out_path, "w") as f:
#             json.dump({"records": all_records}, f, indent=2)

#         print(f"Updated DB with {len(all_records)} records. JSON backup saved to {out_path}")


import os
import json
import requests
from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path
from datetime import datetime, timezone

SAT_ID = 25544
LOCATIONS = {
    'Bengaluru': (12.9716, 77.5946, 900),
    'Chennai': (13.0827, 80.2707, 10),
    'Delhi': (28.6139, 77.2090, 216),
}

def build_n2yo_url(sat_id, lat, lng, alt, days=10, min_elev=10, api_key=None):
    api_key = api_key or os.getenv('N2YO_API_KEY')
    return f"https://api.n2yo.com/rest/v1/satellite/visualpasses/{sat_id}/{lat}/{lng}/{alt}/{days}/{min_elev}?apiKey={api_key}"

class Command(BaseCommand):
    help = "Fetch ISS passes for the next 10 days and save one per location per day"

    def handle(self, *args, **options):
        api_key = os.getenv('N2YO_API_KEY') or settings.N2YO_API_KEY
        out_path = Path(settings.PASSES_JSON)
        existing = []

        if out_path.exists():
            try:
                existing = json.load(out_path).get('records', [])
            except Exception:
                existing = []

        # Track seen dates per location to avoid duplicates
        seen_dates = {}  # {location: set of YYYY-MM-DD strings}
        for r in existing:
            loc = r.get('location')
            startUTC = r.get('startUTC')
            if loc and startUTC:
                date_str = datetime.fromtimestamp(startUTC, tz=timezone.utc).strftime('%Y-%m-%d')
                seen_dates.setdefault(loc, set()).add(date_str)

        new_records = []

        for loc_name, (lat, lng, alt) in LOCATIONS.items():
            url = build_n2yo_url(SAT_ID, lat, lng, alt, days=10, min_elev=10, api_key=api_key)
            print(f"Fetching {loc_name} -> {url}")
            try:
                r = requests.get(url, timeout=20)
                r.raise_for_status()
                passes = r.json().get('passes', [])
                
                for p in passes:
                    rec_date = datetime.fromtimestamp(int(p['startUTC']), tz=timezone.utc).strftime('%Y-%m-%d')
                    if rec_date in seen_dates.get(loc_name, set()):
                        continue  # Skip if a pass for this date and location already exists

                    rec = dict(p)
                    rec['location'] = loc_name
                    rec['startUTC'] = int(rec.get('startUTC')) if rec.get('startUTC') else None
                    rec['endUTC'] = int(rec.get('endUTC')) if rec.get('endUTC') else None
                    rec['maxUTC'] = int(rec.get('maxUTC')) if rec.get('maxUTC') else None

                    seen_dates.setdefault(loc_name, set()).add(rec_date)
                    new_records.append(rec)
                    break  # Only keep one pass per day per location

            except Exception as e:
                print(f"Failed to fetch {loc_name}: {e}")

        all_records = existing + new_records
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, 'w') as f:
            json.dump({'records': all_records}, f, indent=2)

        print(f"Added {len(new_records)} new records. Total now: {len(all_records)}")
