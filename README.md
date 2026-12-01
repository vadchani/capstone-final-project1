# NetPulse | Django Fundamentals & Admin

NetPulse is a local network inventory lab built with Django 5.2, SQLite, Django Admin, server-rendered templates, and plain CSS. Status is maintained by an administrator; the application does not probe devices. The `netpulse_django` **project** owns configuration and root routing. The `devices` **app** owns the inventory model, migration, Admin rules, views, templates, styles, tests, and seed command.

![NetPulse dashboard showing device status totals and inventory by location](evidence/dashboard.png)

## Start the lab

Open this folder as its own VS Code workspace. Use Python 3.12 (verified) and run these commands from the directory containing `manage.py`:

```console
python --version
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell, or `source .venv/bin/activate` on Linux/macOS. Use `python3` to create the environment on Linux if `python` is unavailable.

```console
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8085
```

`migrate` applies the committed schema to this project's own SQLite file. After intentionally editing a model, use `python manage.py makemigrations devices`, review the generated migration, then migrate. `createsuperuser` prompts privately in your terminal; never share the password. The database, virtual environment, and local signing key are ignored by Git. This is a loopback-only development lab, not a production deployment.

## Walk through the workflow

1. Open [Admin](http://127.0.0.1:8085/admin/), sign in, and find **Devices**. Add creates a record; Change opens the list, where you can search by ID/name/IP or filter by type/status. Open a record to edit or delete it. Skip adding manual records for the exact baseline below.
2. Visit the [overview](http://127.0.0.1:8085/) before seeding: all four counters should be zero on a fresh database. [Inventory](http://127.0.0.1:8085/devices/) has an empty state. **Add Device** opens the protected Admin creation form or redirects to login.
3. In a second activated terminal, run the following. Repeat seeding safely: `get_or_create` matches by unique device ID and uses defaults only on insert. It never restores edited fields or deletes learner records.

```console
python manage.py seed_devices
python manage.py seed_devices
python manage.py check
python manage.py test
```

Verified fresh-database output:

```text
Created: 15; existing: 0; current total: 15
Created: 0; existing: 15; current total: 15
System check identified no issues (0 silenced).
Ran 6 tests ... OK
```

The dashboard then shows **15 total, 11 online, 4 offline, 5 locations**, with five devices of each type. Existing records or edits can change the totals. Tests use an isolated database, not the lab inventory.

## MTV and ORM

Browser GET -> project URL -> app URL -> view -> `Device` model/queryset -> SQLite -> Django template -> HTML response. The overview aggregates counts; the inventory combines a case-insensitive search across ID, name, IP, and location with exact type/status filters. GET changes the URL, not records.

Run `python manage.py shell` and try:

```python
from devices.models import Device
Device.objects.all()                              # SELECT rows
Device.objects.count()                            # SELECT COUNT(*) -> 15
Device.objects.filter(status="Online").count()     # WHERE status = ... -> 11
Device.objects.filter(device_type="Router").count()  # 5
Device.objects.filter(location="Chennai").count()    # 3
Device.objects.filter(device_name__icontains="gateway").count()  # LIKE -> 5
```

Querysets are lazy until evaluated. `count()` asks SQLite for a count without fetching every row. The overview uses `COUNT(DISTINCT location)` so three devices in one city count as one location.

## Submission evidence

- Capture Admin home showing Devices with Add and Change, using your own local login. Do not include passwords.
- Capture the seeded overview with the four baseline counters.
- In Inventory search `Chennai`, select `Switch` and `Offline`, then Apply: only `MAA-SW` remains. Clear restores all 15. Click Add Device; capture the signed-in creation form.
- Capture both seed outputs and the passing test summary. Admin search, filtering, and the authenticated Add form are also covered by isolated tests.