
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import csv

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(DATA_DIR, "patients.json")

BG_COLOR = "#F4F8FB"
PRIMARY = "#1976D2"
DARK_BLUE = "#0D47A1"
GREEN = "#2E7D32"
RED = "#C62828"
ORANGE = "#EF6C00"
WHITE = "#FFFFFF"
TEXT = "#263238"


def load_patients():

    if os.path.exists(FILE_NAME):

        try:
            with open(FILE_NAME, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []

        except (json.JSONDecodeError, OSError):
            return []

    return []


def save_patients():

    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(patients, file, indent=4, ensure_ascii=False)
    except OSError as error:
        messagebox.showerror("Save Error", f"Could not save patient data:\n{error}")
        return False
    return True


def valid_age(value):
    return value.isdigit() and 0 < int(value) <= 120


def update_status(message, color=PRIMARY):

    status_label.config(
        text=message,
        fg=color
    )


def clear_form():

    patient_id_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)

    gender_combo.set("")

    phone_entry.delete(0, tk.END)
    address_entry.delete(0, tk.END)
    disease_entry.delete(0, tk.END)
    doctor_entry.delete(0, tk.END)
    appointment_entry.delete(0, tk.END)

    search_entry.delete(0, tk.END)

    for item in table.selection():
        table.selection_remove(item)

    update_status("Form cleared", ORANGE)


def register_patient():

    patient_id = patient_id_entry.get().strip()
    name = name_entry.get().strip()
    age = age_entry.get().strip()
    gender = gender_combo.get().strip()
    phone = phone_entry.get().strip()
    address = address_entry.get().strip()
    disease = disease_entry.get().strip()
    doctor = doctor_entry.get().strip()
    appointment = appointment_entry.get().strip()

    if patient_id == "" or name == "" or age == "":
        messagebox.showwarning(
            "Warning",
            "Patient ID, Name and Age are required!"
        )
        return

    if not valid_age(age):

        messagebox.showerror(
            "Error",
            "Age must be a whole number between 1 and 120."
        )

        return

    for patient in patients:

        if patient["id"] == patient_id:

            messagebox.showerror(
                "Error",
                "Patient ID already exists!"
            )

            return

    patient = {
        "id": patient_id,
        "name": name,
        "age": age,
        "gender": gender,
        "phone": phone,
        "address": address,
        "disease": disease,
        "doctor": doctor,
        "appointment": appointment
    }

    patients.append(patient)

    if not save_patients():
        patients.pop()
        return
    display_patients()
    clear_form()

    update_status(
        "Patient registered successfully!",
        GREEN
    )

    messagebox.showinfo(
        "Success",
        "Patient registered successfully!"
    )


def display_patients():

    for row in table.get_children():
        table.delete(row)

    query = search_entry.get().strip().casefold() if "search_entry" in globals() else ""
    visible_patients = [p for p in patients if not query or query in " ".join(str(v) for v in p.values()).casefold()]

    for patient in visible_patients:

        table.insert(
            "",
            tk.END,
            values=(
                patient.get("id", ""), patient.get("name", ""),
                patient.get("age", ""), patient.get("gender", ""),
                patient.get("phone", ""), patient.get("doctor", ""),
                patient.get("appointment", "")
            )
        )

    update_status(
        f"Showing {len(visible_patients)} of {len(patients)} patient(s)",
        PRIMARY
    )


def search_patient():

    search_id = search_entry.get().strip().casefold()

    if search_id == "":

        messagebox.showwarning(
            "Warning",
            "Enter Patient ID to search."
        )

        return

    for patient in patients:

        if patient.get("id", "").casefold() == search_id:

            patient_id_entry.delete(0, tk.END)
            name_entry.delete(0, tk.END)
            age_entry.delete(0, tk.END)
            gender_combo.set("")
            phone_entry.delete(0, tk.END)
            address_entry.delete(0, tk.END)
            disease_entry.delete(0, tk.END)
            doctor_entry.delete(0, tk.END)
            appointment_entry.delete(0, tk.END)

            patient_id_entry.insert(0, patient.get("id", ""))
            name_entry.insert(0, patient.get("name", ""))
            age_entry.insert(0, patient.get("age", ""))
            gender_combo.set(patient.get("gender", ""))
            phone_entry.insert(0, patient.get("phone", ""))
            address_entry.insert(0, patient.get("address", ""))
            disease_entry.insert(0, patient.get("disease", ""))
            doctor_entry.insert(0, patient.get("doctor", ""))
            appointment_entry.insert(0, patient.get("appointment", ""))

            update_status(
                "Patient found successfully!",
                GREEN
            )

            messagebox.showinfo(
                "Patient Found",
                "Patient found successfully!"
            )

            return

    update_status(
        "Patient not found!",
        RED
    )

    messagebox.showerror(
        "Error",
        "Patient not found!"
    )


def update_patient():

    patient_id = patient_id_entry.get().strip()

    if patient_id == "":

        messagebox.showwarning(
            "Warning",
            "Enter Patient ID."
        )

        return

    for patient in patients:

        if patient["id"] == patient_id:

            new_age = age_entry.get().strip()

            if not valid_age(new_age):

                messagebox.showerror(
                    "Error",
                    "Age must be a whole number between 1 and 120."
                )

                return

            patient["name"] = name_entry.get().strip()
            patient["age"] = new_age
            patient["gender"] = gender_combo.get().strip()
            patient["phone"] = phone_entry.get().strip()
            patient["address"] = address_entry.get().strip()
            patient["disease"] = disease_entry.get().strip()
            patient["doctor"] = doctor_entry.get().strip()
            patient["appointment"] = appointment_entry.get().strip()

            if not save_patients():
                return
            display_patients()

            update_status(
                "Patient information updated!",
                GREEN
            )

            messagebox.showinfo(
                "Success",
                "Patient updated successfully!"
            )

            return

    messagebox.showerror(
        "Error",
        "Patient not found!"
    )


def delete_patient():

    patient_id = patient_id_entry.get().strip()

    if patient_id == "":

        messagebox.showwarning(
            "Warning",
            "Enter Patient ID."
        )

        return

    for patient in patients:

        if patient["id"] == patient_id:

            answer = messagebox.askyesno(
                "Confirm Delete",
                "Are you sure you want to delete this patient?"
            )

            if answer:

                patients.remove(patient)
                if not save_patients():
                    patients.append(patient)
                    return
                display_patients()
                clear_form()

                update_status(
                    "Patient deleted successfully!",
                    RED
                )

                messagebox.showinfo(
                    "Success",
                    "Patient deleted successfully!"
                )

            return

    messagebox.showerror(
        "Error",
        "Patient not found!"
    )


def export_patients():
    """Export all patient records to a spreadsheet-friendly CSV file."""
    export_path = os.path.join(DATA_DIR, "patients_export.csv")
    fields = ("id", "name", "age", "gender", "phone", "address", "disease", "doctor", "appointment")
    try:
        with open(export_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(patients)
    except (OSError, csv.Error) as error:
        messagebox.showerror("Export Error", f"Could not export patient data:\n{error}")
        return
    update_status(f"Exported {len(patients)} patient record(s)", GREEN)
    messagebox.showinfo("Export Complete", f"Patient data saved to:\n{export_path}")


def select_patient(event):

    selected = table.focus()

    if not selected:
        return

    values = table.item(
        selected,
        "values"
    )

    if not values:
        return

    patient_id_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)
    gender_combo.set("")
    phone_entry.delete(0, tk.END)
    address_entry.delete(0, tk.END)
    disease_entry.delete(0, tk.END)
    doctor_entry.delete(0, tk.END)
    appointment_entry.delete(0, tk.END)

    patient_id_entry.insert(0, values[0])
    name_entry.insert(0, values[1])
    age_entry.insert(0, values[2])
    gender_combo.set(values[3])
    phone_entry.insert(0, values[4])
    doctor_entry.insert(0, values[5])
    appointment_entry.insert(0, values[6])

    for patient in patients:

        if patient["id"] == values[0]:

            address_entry.insert(
                0,
                patient.get("address", "")
            )

            disease_entry.insert(
                0,
                patient.get("disease", "")
            )

            break

    update_status(
        "Patient selected from table",
        PRIMARY
    )


root = tk.Tk()

root.title(
    "Hospital Registration System"
)

root.geometry(
    "1200x750"
)

root.minsize(
    1000,
    650
)

root.configure(
    bg=BG_COLOR
)

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    background=WHITE,
    foreground=TEXT,
    rowheight=35,
    fieldbackground=WHITE,
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background=DARK_BLUE,
    foreground=WHITE,
    font=("Arial", 10, "bold"),
    padding=8
)

style.map(
    "Treeview",
    background=[
        ("selected", PRIMARY)
    ],
    foreground=[
        ("selected", WHITE)
    ]
)

style.configure(
    "TCombobox",
    padding=7,
    font=("Arial", 10)
)

header = tk.Frame(
    root,
    bg=DARK_BLUE,
    height=90
)

header.pack(
    fill="x"
)

header.pack_propagate(False)

icon_label = tk.Label(
    header,
    text="✚",
    font=("Arial", 32, "bold"),
    bg=DARK_BLUE,
    fg=WHITE
)

icon_label.pack(
    side="left",
    padx=(30, 10)
)

title_label = tk.Label(
    header,
    text="HOSPITAL REGISTRATION SYSTEM",
    font=("Arial", 24, "bold"),
    bg=DARK_BLUE,
    fg=WHITE
)

title_label.pack(
    side="left"
)

subtitle_label = tk.Label(
    header,
    text="Patient Management Portal",
    font=("Arial", 10),
    bg=DARK_BLUE,
    fg="#BBDEFB"
)

subtitle_label.place(
    x=82,
    y=62
)

main_frame = tk.Frame(
    root,
    bg=BG_COLOR
)

main_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=20
)

form_frame = tk.LabelFrame(
    main_frame,
    text="  Patient Registration  ",
    font=("Arial", 13, "bold"),
    bg=WHITE,
    fg=DARK_BLUE,
    bd=1,
    relief="solid",
    padx=20,
    pady=15
)

form_frame.pack(
    fill="x"
)


def create_label(text, row, column):

    label = tk.Label(
        form_frame,
        text=text,
        font=("Arial", 10, "bold"),
        bg=WHITE,
        fg=TEXT
    )

    label.grid(
        row=row,
        column=column,
        padx=10,
        pady=9,
        sticky="w"
    )

    return label


create_label("Patient ID", 0, 0)

patient_id_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

patient_id_entry.grid(
    row=0,
    column=1,
    padx=10,
    pady=9,
    ipady=5
)

create_label("Patient Name", 0, 2)

name_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

name_entry.grid(
    row=0,
    column=3,
    padx=10,
    pady=9,
    ipady=5
)

create_label("Age", 1, 0)

age_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

age_entry.grid(
    row=1,
    column=1,
    padx=10,
    pady=9,
    ipady=5
)

create_label("Gender", 1, 2)

gender_combo = ttk.Combobox(
    form_frame,
    values=[
        "Male",
        "Female",
        "Other"
    ],
    width=26,
    state="readonly"
)

gender_combo.grid(
    row=1,
    column=3,
    padx=10,
    pady=9,
    ipady=2
)

create_label("Phone", 2, 0)

phone_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

phone_entry.grid(
    row=2,
    column=1,
    padx=10,
    pady=9,
    ipady=5
)

create_label("Address", 2, 2)

address_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

address_entry.grid(
    row=2,
    column=3,
    padx=10,
    pady=9,
    ipady=5
)

create_label("Disease", 3, 0)

disease_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

disease_entry.grid(
    row=3,
    column=1,
    padx=10,
    pady=9,
    ipady=5
)

create_label("Doctor", 3, 2)

doctor_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

doctor_entry.grid(
    row=3,
    column=3,
    padx=10,
    pady=9,
    ipady=5
)

create_label("Appointment", 4, 0)

appointment_entry = tk.Entry(
    form_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

appointment_entry.grid(
    row=4,
    column=1,
    padx=10,
    pady=9,
    ipady=5
)

button_frame = tk.Frame(
    main_frame,
    bg=BG_COLOR
)

button_frame.pack(
    pady=15
)


def create_button(
    parent,
    text,
    command,
    color,
    column
):

    button = tk.Button(
        parent,
        text=text,
        command=command,
        width=17,
        font=("Arial", 10, "bold"),
        bg=color,
        fg=WHITE,
        activebackground=color,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=5,
        pady=9
    )

    button.grid(
        row=0,
        column=column,
        padx=6
    )

    return button


create_button(
    button_frame,
    "Register Patient",
    register_patient,
    PRIMARY,
    0
)

create_button(
    button_frame,
    "Update Patient",
    update_patient,
    GREEN,
    1
)

create_button(
    button_frame,
    "Delete Patient",
    delete_patient,
    RED,
    2
)

create_button(
    button_frame,
    "Clear Form",
    clear_form,
    ORANGE,
    3
)

search_frame = tk.Frame(
    main_frame,
    bg=WHITE,
    bd=1,
    relief="solid"
)

search_frame.pack(
    fill="x",
    pady=(0, 15),
    padx=5
)

search_label = tk.Label(
    search_frame,
    text="🔎  Search Patient ID",
    font=("Arial", 10, "bold"),
    bg=WHITE,
    fg=TEXT
)

search_label.pack(
    side="left",
    padx=(20, 10),
    pady=12
)

search_entry = tk.Entry(
    search_frame,
    width=28,
    font=("Arial", 10),
    relief="solid",
    bd=1
)

search_entry.pack(
    side="left",
    padx=5,
    pady=10,
    ipady=5
)

search_button = tk.Button(
    search_frame,
    text="Search",
    command=search_patient,
    width=12,
    font=("Arial", 10, "bold"),
    bg=PRIMARY,
    fg=WHITE,
    activebackground=DARK_BLUE,
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    pady=7
)

search_button.pack(
    side="left",
    padx=5
)

show_all_button = tk.Button(
    search_frame,
    text="Show All",
    command=display_patients,
    width=12,
    font=("Arial", 10, "bold"),
    bg="#546E7A",
    fg=WHITE,
    activebackground="#37474F",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    pady=7
)

show_all_button.pack(
    side="left",
    padx=5
)

export_button = tk.Button(
    search_frame,
    text="Export CSV",
    command=export_patients,
    width=12,
    font=("Arial", 10, "bold"),
    bg=GREEN,
    fg=WHITE,
    activebackground="#1B5E20",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    pady=7
)
export_button.pack(side="right", padx=12)

table_frame = tk.Frame(
    main_frame,
    bg=WHITE,
    bd=1,
    relief="solid"
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=5
)

table_title = tk.Label(
    table_frame,
    text="  Registered Patients",
    font=("Arial", 13, "bold"),
    bg=WHITE,
    fg=DARK_BLUE,
    anchor="w"
)

table_title.pack(
    fill="x",
    padx=10,
    pady=10
)

table_container = tk.Frame(
    table_frame,
    bg=WHITE
)

table_container.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=(0, 10)
)

scrollbar = ttk.Scrollbar(
    table_container,
    orient="vertical"
)

scrollbar.pack(
    side="right",
    fill="y"
)

columns = (
    "ID",
    "Name",
    "Age",
    "Gender",
    "Phone",
    "Doctor",
    "Appointment"
)

table = ttk.Treeview(
    table_container,
    columns=columns,
    show="headings",
    yscrollcommand=scrollbar.set,
    selectmode="browse"
)

scrollbar.config(
    command=table.yview
)

for column in columns:

    table.heading(
        column,
        text=column
    )

table.column(
    "ID",
    width=80,
    anchor="center"
)

table.column(
    "Name",
    width=180,
    anchor="center"
)

table.column(
    "Age",
    width=70,
    anchor="center"
)

table.column(
    "Gender",
    width=100,
    anchor="center"
)

table.column(
    "Phone",
    width=140,
    anchor="center"
)

table.column(
    "Doctor",
    width=180,
    anchor="center"
)

table.column(
    "Appointment",
    width=170,
    anchor="center"
)

table.pack(
    fill="both",
    expand=True
)

table.bind(
    "<ButtonRelease-1>",
    select_patient
)

status_frame = tk.Frame(
    root,
    bg="#ECEFF1",
    height=35
)

status_frame.pack(
    fill="x",
    side="bottom"
)

status_frame.pack_propagate(False)

status_label = tk.Label(
    status_frame,
    text="System Ready",
    font=("Arial", 9, "bold"),
    bg="#ECEFF1",
    fg=PRIMARY,
    anchor="w"
)

status_label.pack(
    padx=20,
    fill="both"
)

patients = load_patients()

display_patients()

root.mainloop()

