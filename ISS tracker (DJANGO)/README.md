# ISS Pass Prediction App

## Setup
```bash
python -m venv .venv
source .venv/Scripts/activate   // wind
        .venv/bin/activate      // lin & mac
pip install -r requirements.txt
```
## Run Server
```bash
python manage.py runserver 
```
# with play wright Run Server
pytest --headed --browser chromium


Open http://127.0.0.1:8000/ to filter ISS passes by location and time.
# ISS pass prediction
N2YO Licence Key-> CE73YA-F2X6CK-B2W93W-5KSX
export N2YO_API_KEY="CE73YA-F2X6CK-B2W93W-5KSX"
## API parameters 
Request: /visualpasses/{id}/{observer_lat}/{observer_lng}/{observer_alt}/{days}/{min_visibility}
id → The NORAD catalog number of the satellite (e.g., ISS = 25544).
observer_lat → Latitude of your location in decimal degrees (−90 to +90).
observer_lng → Longitude of your location in decimal degrees (−180 to +180)
observer_alt → Your altitude above sea level in meters.
days → Number of upcoming days to predict visible passes.
min_visibility → Minimum visible duration (in seconds) a pass must last to be included.

for DB
Parameter	    Type	    Required	Comments
id	            integer	    Yes	        NORAD id
observer_lat	float	    Yes	        Observer's latitide (decimal degrees format)
observer_lng	float	    Yes	        Observer's longitude (decimal degrees format)
observer_alt	float	    Yes	        Observer's altitude above sea level in meters
days	        integer	    Yes	        Number of days of prediction (max 10)
min_visibility	integer	    Yes	        Minimum number of seconds the satellite should be considered optically visible during the pass to be returned as result

## Commands used 
python -m venv env
pip install requests
pip install -r requirements.txt
cd env/Scripts
Activate

pip install django 
django-admin startproject iss_project
python manage.py startapp issapp
python manage.py make migrations
python manage.py migrate
python manage.py collect_passes
python manage.py runserver

# After adding the playwright
pip install pytest-playwright
playwright install

pytest --headed --browser chromium


## Git Commands 
git init
git add .
git commit -m "..."
git branch main
git remote add origin https://gitlab.com/program_aum/interview-tasks/mahesh-chandra.git
git push -u origin main   // not worked 
git push -u origin master  //worked 


## Errors while debugging
Django’s built-in forms sometimes use forms.DateTimeField() or forms.DateTimeInput(),
but iommi uses a different API.
once deleting the data difficult to recreate the same table i failed 
In views passlist function troubled a lot 

The N2YO API is not designed to give you historical ISS data (like where the ISS was last month). It is

The header names mujst be matched in index.html and test_index_page.py files  

## Collect Data
python manage.py collect_passes

```
Open http://127.0.0.1:8000/ to filter ISS passes by location and time.