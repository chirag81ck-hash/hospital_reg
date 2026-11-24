# CareDesk — Hospital Patient Management

A responsive hospital patient management website built with Python, SQLite, HTML, CSS, and JavaScript. It runs locally and requires no Python packages to install.

## Features

- Dashboard cards for total patients, today's appointments, and assigned doctors
- Patient-condition breakdown and doctor caseload visualizations
- Live dashboard indicator for the local server and database connection
- Appointment counts for today and the next seven days
- Patient registration, editing, deletion, and search by ID, name, phone, condition, or doctor
- Appointment filters and sortable patient records
- Filter patient records by assigned doctor
- Doctor name suggestions from existing patient records
- CSV import preview with flexible column names (for example, `Patient ID`, `Full Name`, `Diagnosis`, and `Mobile Number`), row validation, duplicate-ID skipping, and a detailed result summary
- CSV export that opens in Excel and other spreadsheet apps
- CSV export respects the active search, appointment filter, and sort order
- Downloadable CSV import template with the expected column headers
- SQLite database created automatically as `hospital.db`
- Downloadable SQL backup of the local patient database
- Print-ready patient summaries from the patient details view
- One-time import of existing `patients.json` records from the Tkinter version
- Responsive layout for desktop and mobile
- Directory sort, appointment, doctor, and page-size preferences are remembered locally
- Server-side validation for patient ID, name, age, phone, and gender

## Requirements

- Python 3.9 or newer
- A modern web browser

No external libraries are required.

## Run the website

1. Open PowerShell or Command Prompt in this project folder.
2. Start the server:

   ```powershell
   python app.py
   ```

3. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.
4. Keep the terminal open while using the website. Press `Ctrl+C` to stop it.

If port `8000` is already in use, choose another local port, for example `python app.py --port 8001`, then open `http://127.0.0.1:8001`.

The first run creates `hospital.db` beside `app.py`. If a `patients.json` file exists, its valid records are imported without overwriting existing database entries.

## API reference

The local server exposes these JSON endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/stats` | Read dashboard totals |
| `GET` | `/api/health` | Check local server and database status |
| `GET` | `/api/appointments/upcoming?limit=5` | List the next scheduled patient appointments |
| `GET` | `/api/patients?q=term` | List or search patient records |
| `GET` | `/api/patients/{id}` | Read one patient by ID |
| `POST` | `/api/patients` | Register a patient |
| `PUT` | `/api/patients/{id}` | Update a patient's details |
| `DELETE` | `/api/patients/{id}` | Delete a patient |
| `POST` | `/api/patients/import` | Import validated patient rows from CSV data |
| `GET` | `/api/patients/export` | Download the patient list as CSV |
| `GET` | `/api/patients/template` | Download a blank CSV import template |
| `GET` | `/api/backup` | Download a SQL backup of the SQLite database |

CSV import requires `id`, `name`, and `age` headers. Optional headers are `gender`, `phone`, `address`, `disease`, `doctor`, and `appointment`. Duplicate IDs and invalid rows are skipped and reported.

## Project structure

```text
pro/
├── app.py             # Local HTTP server, API, validation, SQLite and CSV export
├── hos.py             # Original Tkinter desktop version
├── patients.json      # Legacy desktop data, if present
├── hospital.db        # Created on first web app launch
├── README.md
└── static/
    ├── index.html     # Website structure
    ├── style.css      # Base responsive styling
    ├── polish.css     # Directory and accessibility refinements
    ├── theme.css      # Professional clinical color theme
    └── app.js         # Dashboard and patient interactions
```

## Notes

This project is intended for a college demonstration on a trusted local computer. It does not include login, role permissions, HTTPS, backups, or production-grade medical data protections. Do not enter real patient information.
