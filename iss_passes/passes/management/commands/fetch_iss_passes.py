# from django.core.management.base import BaseCommand
# from passes.services import fetch_from_n2yo, fetch_from_playwright, save_iss_passes, save_passes_to_json

# class Command(BaseCommand):
#     help = "Fetch ISS pass prediction data from N2YO (with Playwright fallback)."

#     def handle(self, *args, **kwargs):
#         self.stdout.write("Fetching ISS data from N2YO...")
#         data = fetch_from_n2yo()
#         if not data:
#             self.stdout.write("N2YO API failed, using Playwright fallback...")
#             data = fetch_from_playwright()
#         save_iss_passes(data)
#         save_passes_to_json(data)
#         self.stdout.write(self.style.SUCCESS("ISS pass data updated successfully."))

import json
from datetime import datetime, UTC
from django.core.management.base import BaseCommand, CommandError
from passes.models import ISSOverpassEvent
from passes.services import fetch_from_n2yo, fetch_from_playwright, save_iss_passes
from pathlib import Path


class Command(BaseCommand):
    help = (
        "Fetch, import, or export ISS pass data.\n\n"
        "Usage examples:\n"
        "  python manage.py fetch_iss_passes --fetch\n"
        "  python manage.py fetch_iss_passes --export data/iss_passes.json\n"
        "  python manage.py fetch_iss_passes --import data/iss_passes.json"
    )

    def add_arguments(self, parser):
        group = parser.add_mutually_exclusive_group(required=True)
        group.add_argument("--fetch", action="store_true", help="Fetch live ISS pass data from N2YO")
        group.add_argument("--import", dest="import_path", type=str, help="Import data from a JSON file")
        group.add_argument("--export", dest="export_path", type=str, help="Export data to a JSON file")

    def handle(self, *args, **options):
        if options["fetch"]:
            self.handle_fetch()
        elif options["import_path"]:
            self.handle_import(options["import_path"])
        elif options["export_path"]:
            self.handle_export(options["export_path"])

    
    # Fetch Mode
    def handle_fetch(self):
        """Fetch ISS pass data from N2YO or fallback to Playwright."""
        self.stdout.write("Fetching ISS pass data from N2YO...")
        data = fetch_from_n2yo()
        if not data:
            self.stdout.write("N2YO API failed, switching to Playwright fallback...")
            data = fetch_from_playwright()

        if not data:
            raise CommandError("Failed to fetch ISS data from both sources.")

        save_iss_passes(data)

        # Also export to JSON file for Iommi view
        json_path = Path("data/iss_passes.json")
        json_path.parent.mkdir(exist_ok=True)
        with open(json_path, "w") as f:
            json.dump({"passes": data}, f, indent=4, default=str)

        self.stdout.write(self.style.SUCCESS(f"ISS data fetched and saved to {json_path}"))


    # Import Mode

    def handle_import(self, json_path):
        """Import ISS overpass data from a JSON file."""
        path = Path(json_path)
        if not path.exists():
            raise CommandError(f"File not found: {json_path}")

        self.stdout.write(f"Importing ISS pass data from {json_path}...")

        try:
            with open(path, "r") as f:
                data = json.load(f)
        except Exception as e:
            raise CommandError(f"Failed to read {json_path}: {e}")

        records = data.get("passes", data if isinstance(data, list) else [])
        created, updated = 0, 0

        for rec in records:
            try:
                start_time = datetime.fromtimestamp(int(rec["startUTC"]), tz=UTC)
                end_time = datetime.fromtimestamp(int(rec["endUTC"]), tz=UTC)
                obj, created_flag = ISSOverpassEvent.objects.update_or_create(
                    location=rec.get("location", "Unknown"),
                    start_time=start_time,
                    defaults=dict(
                        end_time=end_time,
                        max_elevation=rec.get("maxEl", 0),
                        duration=rec.get("duration", 0),
                        visibility=rec.get("vis", "Unknown"),
                    ),
                )
                if created_flag:
                    created += 1
                else:
                    updated += 1
            except Exception as e:
                self.stderr.write(f"Skipped record: {e}")

        self.stdout.write(self.style.SUCCESS(f"Import completed: {created} created, {updated} updated."))


    # Export Mode

    def handle_export(self, output_path):
        """Export ISS overpass data to a JSON file."""
        path = Path(output_path)
        path.parent.mkdir(exist_ok=True)

        self.stdout.write(f"Exporting ISS pass data to {path}...")

        events = ISSOverpassEvent.objects.all().order_by("-start_time")

        data = []
        for e in events:
            data.append(
                {
                    "location": e.location,
                    "startUTC": int(e.start_time.timestamp()),
                    "endUTC": int(e.end_time.timestamp()),
                    "maxEl": e.max_elevation,
                    "duration": e.duration,
                    "vis": e.visibility,
                }
            )

        with open(path, "w") as f:
            json.dump({"passes": data}, f, indent=4)

        self.stdout.write(self.style.SUCCESS(f"Exported {len(data)} records to {path}"))
