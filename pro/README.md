# CareDesk — Hospital Patient Management

A responsive hospital patient management website built with Python, SQLite, HTML, CSS, and JavaScript. It runs locally and requires no Python packages to install.

## Features

- Dashboard cards for total patients, today's appointments, and assigned doctors
- Patient registration, editing, deletion, and search by ID, name, phone, condition, or doctor
- CSV import with row validation and duplicate-ID skipping
- CSV export that opens in Excel and other spreadsheet apps
- SQLite database created automatically as `hospital.db`
- One-time import of existing `patients.json` records from the Tkinter version
- Responsive layout for desktop and mobile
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

The first run creates `hospital.db` beside `app.py`. If a `patients.json` file exists, its valid records are imported without overwriting existing database entries.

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
