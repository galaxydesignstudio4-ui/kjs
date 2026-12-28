# King Jesus School website

## Run on your computer (Python 3.10+)
    pip install -r requirements.txt
    python app.py
Open http://localhost:5000. Staff area: http://localhost:5000/admin
Default staff login: username `admin`, password `admin`.

The first run creates `instance/school.db` from `database.sql`. The SQL dump contains the website's current settings and sample content, while the live SQLite database and secret key remain ignored by Git.

## Edit
Text, pictures, cards and news: edit them in the staff dashboard. Layout: templates/   Colours and layout: static/style.css   Server and database: app.py
Replace the sample address, phone, email, mission and subject lists with the real ones.

To refresh `database.sql` after changing the live database:

    python -c "import sqlite3,pathlib; db=sqlite3.connect('instance/school.db'); pathlib.Path('database.sql').write_text('\n'.join(db.iterdump())+'\n', encoding='utf-8')"

## Before going online
- Use a host with HTTPS and a disk that keeps files (the database is in instance/).
- Set PRODUCTION=1 and run with a production server, e.g. `pip install waitress` then `waitress-serve app:app`.
- Behind a host's proxy, configure ProxyFix so the login limit sees real visitor addresses.
- Back up instance/school.db often. Never share the instance folder.

GitHub Pages only hosts static files, so a Flask/SQLite app needs a Python host such as Render, Railway or PythonAnywhere. Push this repository to GitHub, then deploy it to one of those hosts.

## Deploy to Render

The repository includes `render.yaml` for a Render Web Service with a persistent 1 GB disk.

1. Push this repository to GitHub.
2. In Render, select **New > Blueprint**.
3. Connect GitHub and select this repository.
4. Review the `king-jesus-school` service and select **Apply**.
5. Wait for the first deploy to finish, then open the generated Render URL.

The persistent disk keeps `instance/school.db`, uploaded pictures and `instance/secret.key` across deploys. The Starter plan is required for the disk.
