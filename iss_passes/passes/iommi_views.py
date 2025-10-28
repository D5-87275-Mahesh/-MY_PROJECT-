import json
from datetime import datetime
from pathlib import Path
from django.conf import settings
from django.shortcuts import render
from dateutil import tz
from iommi import Form, Field, Table, Column
import pytz

def load_passes():
    """
    Loads ISS overpass data from a JSON file and converts Unix timestamps 
    to UTC datetime objects for easier filtering and manipulation.
    """
    p = Path(settings.PASSES_JSON)
    if not p.exists():
        return []
    with open(p, 'r') as f:
        data = json.load(f)
        
    # Standardize data structure from different JSON formats
    if isinstance(data, dict) and 'records' in data:
        records = data['records']
    elif isinstance(data, list):
        records = data
    else:
        records = data.get('passes', [])
        
    # Convert Unix timestamps to UTC datetime objects
    for rec in records:
        for key in ('startUTC', 'endUTC', 'maxUTC'):
            if key in rec and rec[key] is not None:
                try:
                    rec[f"{key}_dt"] = datetime.fromtimestamp(int(rec[key]), tz=pytz.UTC)
                except Exception:
                    rec[f"{key}_dt"] = None
    return records

def to_local_str(dt):
    """Converts a UTC datetime object to a local timezone string for display."""
    if not dt:
        return ''
    # Convert to the desired local timezone (Asia/Kolkata)
    local = dt.astimezone(tz.gettz('Asia/Kolkata'))
    return local.strftime('%Y-%m-%d %H:%M:%S %Z')

def iss_passes_view(request):
    """
    Function-Based View (FBV) to display an iommi filter form and table.
    
    Data is loaded from a JSON file, and filtering is performed manually 
    in Python before binding to the iommi Table.
    """
    records = load_passes()
    # Collect unique locations for the select field choices
    locations = sorted({r.get('location', 'Unknown') for r in records})

    # 1. Define and Bind the Form
    form = Form(
    fields__from_time=Field.datetime(label='From Time (local)', required=False),
    fields__to_time=Field.datetime(label='To Time (local)', required=False),
    fields__location=Field.choice(
        label='Location',
        choices=[('', '---')] + [(l, l) for l in locations],
        required=False,
    ),

    #Modern Iommi way to define the submit button
    actions__submit=dict(display_name='Filter'),

    attrs__action='.',  # Submit to same URL
).bind(request=request)

    # 2. Manual Filtering Logic
    filtered = records
    if form.is_bound and form.is_valid():
        cleaned = form.get_cleaned_value()
        from_time_raw = cleaned.get('from_time')
        to_time_raw = cleaned.get('to_time')
        loc = cleaned.get('location')
        
        local_tz = tz.gettz('Asia/Kolkata')
        
        # Filter by start time
        if from_time_raw:
            from_dt = datetime.fromisoformat(from_time_raw)
            from_dt = from_dt.replace(tzinfo=local_tz).astimezone(pytz.UTC)
            filtered = [r for r in filtered if r.get('startUTC_dt') and r['startUTC_dt'] >= from_dt]
            
        # Filter by end time
        if to_time_raw:
            to_dt = datetime.fromisoformat(to_time_raw)
            to_dt = to_dt.replace(tzinfo=local_tz).astimezone(pytz.UTC)
            filtered = [r for r in filtered if r.get('endUTC_dt') and r['endUTC_dt'] <= to_dt]
            
        # Filter by location
        if loc:
            filtered = [r for r in filtered if r.get('location') == loc]

    # 3. Define the Table
    table = Table(
        columns__location=Column(header='Location'),
        columns__start=Column(header='Start (local)'),
        columns__end=Column(header='End (local)'),
        columns__maxEl=Column(header='Max Elevation (deg)'),
        columns__duration=Column(header='Duration (s)'),
    )

    # 4. Prepare the Final Rows for the Table
    rows = []
    for r in filtered:
        rows.append({
            'location': r.get('location', 'Unknown'),
            # Use utility function to display local time
            'start': to_local_str(r.get('startUTC_dt')),
            'end': to_local_str(r.get('endUTC_dt')),
            'maxEl': r.get('maxEl'),
            'duration': r.get('duration'),
        })

    # 5. Render to a Django template
    return render(request, 'issapp/index.html', {
        'form': form,
        'table': table.bind(rows=rows), # Bind with the list of dictionaries
    })
