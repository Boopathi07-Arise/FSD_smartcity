# SmartCity Django site

## Project structure

- `cityapp/` contains the Django app, models, views, forms, and migrations.
- `smartcity/` contains project settings and URL configuration.
- `templates/cityapp/` contains the site pages; `templates/registration/` contains account pages.
- `assets/smartcity/style.css` contains the site's stylesheet.
- `manage.py` runs Django commands, and `requirements.txt` lists dependencies.
- `db.sqlite3` stores local accounts and issue reports; it is excluded from version control.

## Run locally

Python 3.10 or newer is required.

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the site, `/accounts/login/` to log in,
and `/admin/` for the Django administration site. The superuser created above
can sign in to both. The logged-in dashboard is at `/dashboard/`. Issue reports
submitted by visitors are stored in SQLite and are manageable in the admin.
Users can optionally upload a JPEG, PNG, or WebP profile image when signing up,
then replace or remove it from **Profile** (`/accounts/profile/`). Images are
limited to 5 MB and stored under the configured media directory.
To use report CRUD, select **Staff sign in** in the navigation or **Sign in to
manage reports** on the home page. Sign in with a staff account (the superuser
created above is staff); after signing in, you will be taken to `/manage/reports/`.
This staff-only page provides create, list, edit, and delete actions. Non-staff
accounts cannot access it.

In VS Code, select **Django: run server** in Run and Debug (F5) to start the
site and open it in the browser. To stop the server, press Ctrl+C in the
terminal, or stop the debug session.

## Deploy to Render (free tier)

The root `render.yaml` configures a free Render web service. Push this project
to a Git provider, then in Render choose **New +** → **Blueprint** and connect
the repository. Render will install the dependencies, run migrations and
collect static files during the build, then start the app with Gunicorn. The
Blueprint generates a secret key and disables debug mode. Render's assigned
hostname is added to Django's allowed hosts automatically.

The free service uses SQLite and its temporary filesystem: user accounts,
reports, and uploaded profile images can be lost when the service restarts or
is redeployed. Uploaded images are served by Django for this small,
single-instance deployment; use persistent/object storage and a managed
database before relying on the app for production data or scaling it.
