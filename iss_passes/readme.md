# ISS Pass Tracker — Django + Iommi + Playwright

## Overview

ISS Pass Tracker is a Django-based backend project that retrieves and displays **International Space Station (ISS)** overpass predictions.
It integrates:

* **N2YO API** for real-time data,
* **Playwright** for browser-based fallback scraping,
* **Iommi** for elegant form and table rendering, and
* **PostgreSQL** for persistent storage.

The application allows filtering ISS passes by **time and location** and visualizing them in a clean web interface.

---

## Project Structure

```
iss_passes/
│
├── manage.py
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
│
├── iss_passes/              
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── passes/                  
│   ├── __init__.py
│   ├── admin.py
│   ├── models.py
│   ├── views.py
│   ├── iommi_views.py
│   ├── forms.py
│   ├── urls.py
│   ├── management/
│   │   └── commands/
│   │       └── fetch_iss_passes.py
│   ├── scripts/
│   │   └── playwright_fetch.py
│   ├── templates/
│   │   └── passes_list.html
│   └── tests/
│       └── test_models.py
│
└── env/                   
```

---

## Prerequisites

Before running the project, ensure you have:

* Python 3.11+
* PostgreSQL installed and running
* Node.js (for Playwright setup)
* Docker (optional but recommended)

---

## Installation Steps

### Clone the Repository

```bash
git clone https://gitlab.com/<your-username>/iss_passes.git
cd iss_passes
```

### 2️⃣ Create and Activate Virtual Environment

```bash
python -m venv env
env\Scripts\activate       # Windows
# or
source env/bin/activate    # Linux / macOS
```

### Install Requirements

```bash
pip install -r requirements.txt
```

### Install Playwright Browsers

```bash
playwright install
```

---

## Environment Configuration

Create a `.env` file in the root directory with:

```
DEBUG=True
SECRET_KEY=your_secret_key
ALLOWED_HOSTS=*
DATABASE_URL=postgres://user:password@localhost:5432/iss_passes
```

*(The `.env` file is ignored by Git.)*

---

## 🏗️ Setting Up the Database

Run the following commands to apply migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

Create a superuser for admin access:

```bash
python manage.py createsuperuser
```

---

## Running the Application

Start the Django server:

```bash
python manage.py runserver
```

Visit [http://127.0.0.1:8000](http://127.0.0.1:8000) to access the web interface.

---

## Fetching ISS Data

Use the management command to fetch and save ISS pass predictions:

```bash
python manage.py fetch_iss_passes
```

### Data Flow

1. Attempts to fetch data via **N2YO API**.
2. If API fails, falls back to **Playwright web scraping**.
3. Data is stored in the PostgreSQL database.

---

## Frontend — Iommi

* **Iommi Forms** handle filtering by location and time range.
* **Iommi Tables** render database results dynamically.
* No manual HTML forms or views are required — Iommi automates them.

Access the Iommi view at your root URL `/` (configured in `passes/urls.py`).

---

## Docker Setup

To containerize and run the project:

### Build the Image

```bash
docker-compose up --build
```

### Access the App

Go to [http://localhost:8000](http://localhost:8000) once it’s up.

---

## Testing

Run all automated tests using **pytest**:

```bash
pytest
```

Tests include:

* Model validation
* Data insertion and retrieval
* Basic view rendering

---

## .gitignore

```
# Python
__pycache__/
*.py[cod]
*.log
*.pot
*.pyc
db.sqlite3

# Env
.env
env/
venv/

# Django
/staticfiles/
media/

# IDE / System
.vscode/
.idea/
.DS_Store
```

---

## Common Commands

`python manage.py runserver`        Start the development server 
`python manage.py fetch_iss_passes` Fetch and store ISS data     
`pytest`                            Run test suite               
`playwright install`                Install required browsers    
`docker-compose up`                 Run with Docker              

---

## Troubleshooting

Issues :
