# Hospital Registration System

A desktop patient-management application built with Python, Tkinter, and JSON. It supports registering, finding, editing, and deleting patient records, with a table view of the saved records.

## Features

- Register patients with ID, name, age, gender, phone, address, condition, doctor, and appointment details.
- Search by patient ID and load the selected patient's information into the form.
- Update and delete patient records, with a confirmation before deletion.
- Prevent duplicate patient IDs and validate that age is numeric.
- View patient records in a scrollable table and select a row to edit its details.
- Receive status messages as records are loaded, selected, added, edited, or removed.
- Save records to `patients.json` so they remain available after the app closes.
- Use the redesigned interface with clearer form sections, styled controls, and a status bar.

## Requirements

- Python 3
- Tkinter (included with most standard Python installations)

The application uses only Python's standard library; no package installation is needed.

## Run

Open a terminal in the repository folder and run:

```powershell
python hospital.py
```

The application creates `patients.json` in the current working directory when it saves patient data. Keep this file to retain records between runs.

## Data format

The JSON file contains a list of patient records. Each record stores `id`, `name`, `age`, `gender`, `phone`, `address`, `disease`, `doctor`, and `appointment` fields. Treat this file as local application data and keep a backup if its contents matter.

## Project files

```text
.
├── hospital.py   # Tkinter application and patient record operations
├── patients.json # Created when records are saved
└── README.md     # Setup and feature documentation
```

## Note

This is an educational local desktop application. It has no authentication or production-grade protections for medical information; use sample data rather than real patient records.

## Author

Chirag Kumar
