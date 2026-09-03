import tkinter as tk
from tkinter import ttk, messagebox
import json
import os


# FILE NAME

FILE_NAME = "patients.json"


# LOAD PATIENT DATA

def load_patients():

    if os.path.exists(FILE_NAME):

        try:
            with open(FILE_NAME, "r") as file:
                return json.load(file)

        except json.JSONDecodeError:
            return []

    return []


# SAVE PATIENT DATA

def save_patients():

    with open(FILE_NAME, "w") as file:
        json.dump(patients, file, indent=4)


# CLEAR FORM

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


# REGISTER PATIENT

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


    # Required fields

    if patient_id == "" or name == "" or age == "":
        messagebox.showwarning(
            "Warning",
            "Patient ID, Name and Age are required!"
        )
        return


    # Validate age

    if not age.isdigit():

        messagebox.showerror(
            "Error",
            "Age must be a number!"
        )

        return


    # Check duplicate Patient ID

    for patient in patients:

        if patient["id"] == patient_id:

            messagebox.showerror(
                "Error",
                "Patient ID already exists!"
            )

            return


    # Create patient dictionary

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


    # Add patient

    patients.append(patient)


    # Save data

    save_patients()


    # Update table

    display_patients()


    # Clear form

    clear_form()


    messagebox.showinfo(
        "Success",
        "Patient registered successfully!"
    )

# DISPLAY PATIENTS

def display_patients():

    # Delete old rows

    for row in table.get_children():
        table.delete(row)


    # Insert patients

    for patient in patients:

        table.insert(
            "",
            tk.END,
            values=(
                patient["id"],
                patient["name"],
                patient["age"],
                patient["gender"],
                patient["phone"],
                patient["doctor"],
                patient["appointment"]
            )
        )


# SEARCH PATIENT

def search_patient():

    search_id = search_entry.get().strip()


    if search_id == "":

        messagebox.showwarning(
            "Warning",
            "Enter Patient ID to search."
        )

        return


    for patient in patients:

        if patient["id"] == search_id:

            clear_form()


            patient_id_entry.insert(
                0,
                patient["id"]
            )

            name_entry.insert(
                0,
                patient["name"]
            )

            age_entry.insert(
                0,
                patient["age"]
            )

            gender_combo.set(
                patient["gender"]
            )

            phone_entry.insert(
                0,
                patient["phone"]
            )

            address_entry.insert(
                0,
                patient["address"]
            )

            disease_entry.insert(
                0,
                patient["disease"]
            )

            doctor_entry.insert(
                0,
                patient["doctor"]
            )

            appointment_entry.insert(
                0,
                patient["appointment"]
            )


            messagebox.showinfo(
                "Found",
                "Patient found!"
            )

            return


    messagebox.showerror(
        "Error",
        "Patient not found!"
    )


# UPDATE PATIENT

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

            patient["name"] = name_entry.get().strip()
            patient["age"] = age_entry.get().strip()
            patient["gender"] = gender_combo.get().strip()
            patient["phone"] = phone_entry.get().strip()
            patient["address"] = address_entry.get().strip()
            patient["disease"] = disease_entry.get().strip()
            patient["doctor"] = doctor_entry.get().strip()
            patient["appointment"] = appointment_entry.get().strip()


            save_patients()

            display_patients()


            messagebox.showinfo(
                "Success",
                "Patient updated successfully!"
            )

            return


    messagebox.showerror(
        "Error",
        "Patient not found!"
    )


# DELETE PATIENT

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

                save_patients()

                display_patients()

                clear_form()


                messagebox.showinfo(
                    "Success",
                    "Patient deleted successfully!"
                )

            return


    messagebox.showerror(
        "Error",
        "Patient not found!"
    )


# SELECT PATIENT FROM TABLE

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


    clear_form()


    patient_id_entry.insert(
        0,
        values[0]
    )

    name_entry.insert(
        0,
        values[1]
    )

    age_entry.insert(
        0,
        values[2]
    )

    gender_combo.set(
        values[3]
    )

    phone_entry.insert(
        0,
        values[4]
    )

    doctor_entry.insert(
        0,
        values[5]
    )

    appointment_entry.insert(
        0,
        values[6]
    )


    # Find address and disease

    for patient in patients:

        if patient["id"] == values[0]:

            address_entry.insert(
                0,
                patient["address"]
            )

            disease_entry.insert(
                0,
                patient["disease"]
            )

            break


# MAIN WINDOW

root = tk.Tk()

root.title(
    "Hospital Registration System"
)

root.geometry(
    "1100x700"
)

root.minsize(
    950,
    600
)


# TITLE


title_label = tk.Label(
    root,
    text="HOSPITAL REGISTRATION SYSTEM",
    font=("Arial", 24, "bold")
)

title_label.pack(
    pady=15
)


# PATIENT FORM FRAME

form_frame = tk.LabelFrame(
    root,
    text="Patient Registration",
    font=("Arial", 12, "bold"),
    padx=15,
    pady=15
)

form_frame.pack(
    fill="x",
    padx=20,
    pady=5
)


# PATIENT ID

tk.Label(
    form_frame,
    text="Patient ID:"
).grid(
    row=0,
    column=0,
    padx=10,
    pady=8,
    sticky="w"
)

patient_id_entry = tk.Entry(
    form_frame,
    width=25
)

patient_id_entry.grid(
    row=0,
    column=1,
    padx=10,
    pady=8
)


# NAME

tk.Label(
    form_frame,
    text="Patient Name:"
).grid(
    row=0,
    column=2,
    padx=10,
    pady=8,
    sticky="w"
)

name_entry = tk.Entry(
    form_frame,
    width=25
)

name_entry.grid(
    row=0,
    column=3,
    padx=10,
    pady=8
)

# AGE

tk.Label(
    form_frame,
    text="Age:"
).grid(
    row=1,
    column=0,
    padx=10,
    pady=8,
    sticky="w"
)

age_entry = tk.Entry(
    form_frame,
    width=25
)

age_entry.grid(
    row=1,
    column=1,
    padx=10,
    pady=8
)


# GENDER

tk.Label(
    form_frame,
    text="Gender:"
).grid(
    row=1,
    column=2,
    padx=10,
    pady=8,
    sticky="w"
)

gender_combo = ttk.Combobox(
    form_frame,
    values=[
        "Male",
        "Female",
        "Other"
    ],
    width=22,
    state="readonly"
)

gender_combo.grid(
    row=1,
    column=3,
    padx=10,
    pady=8
)


# PHONE

tk.Label(
    form_frame,
    text="Phone:"
).grid(
    row=2,
    column=0,
    padx=10,
    pady=8,
    sticky="w"
)

phone_entry = tk.Entry(
    form_frame,
    width=25
)

phone_entry.grid(
    row=2,
    column=1,
    padx=10,
    pady=8
)


# ADDRESS

tk.Label(
    form_frame,
    text="Address:"
).grid(
    row=2,
    column=2,
    padx=10,
    pady=8,
    sticky="w"
)

address_entry = tk.Entry(
    form_frame,
    width=25
)

address_entry.grid(
    row=2,
    column=3,
    padx=10,
    pady=8
)


# DISEASE

tk.Label(
    form_frame,
    text="Disease:"
).grid(
    row=3,
    column=0,
    padx=10,
    pady=8,
    sticky="w"
)

disease_entry = tk.Entry(
    form_frame,
    width=25
)

disease_entry.grid(
    row=3,
    column=1,
    padx=10,
    pady=8
)


# DOCTOR

tk.Label(
    form_frame,
    text="Doctor:"
).grid(
    row=3,
    column=2,
    padx=10,
    pady=8,
    sticky="w"
)

doctor_entry = tk.Entry(
    form_frame,
    width=25
)

doctor_entry.grid(
    row=3,
    column=3,
    padx=10,
    pady=8
)

# APPOINTMENT

tk.Label(
    form_frame,
    text="Appointment:"
).grid(
    row=4,
    column=0,
    padx=10,
    pady=8,
    sticky="w"
)

appointment_entry = tk.Entry(
    form_frame,
    width=25
)

appointment_entry.grid(
    row=4,
    column=1,
    padx=10,
    pady=8
)

# BUTTON FRAME

button_frame = tk.Frame(
    root
)

button_frame.pack(
    pady=10
)


# REGISTER

tk.Button(
    button_frame,
    text="Register Patient",
    width=18,
    command=register_patient
).grid(
    row=0,
    column=0,
    padx=5
)


# UPDATE

tk.Button(
    button_frame,
    text="Update Patient",
    width=18,
    command=update_patient
).grid(
    row=0,
    column=1,
    padx=5
)


# DELETE

tk.Button(
    button_frame,
    text="Delete Patient",
    width=18,
    command=delete_patient
).grid(
    row=0,
    column=2,
    padx=5
)


# CLEAR

tk.Button(
    button_frame,
    text="Clear",
    width=18,
    command=clear_form
).grid(
    row=0,
    column=3,
    padx=5
)


# SEARCH FRAME

search_frame = tk.Frame(
    root
)

search_frame.pack(
    pady=10
)


tk.Label(
    search_frame,
    text="Search Patient ID:"
).grid(
    row=0,
    column=0,
    padx=5
)


search_entry = tk.Entry(
    search_frame,
    width=25
)

search_entry.grid(
    row=0,
    column=1,
    padx=5
)


tk.Button(
    search_frame,
    text="Search",
    width=12,
    command=search_patient
).grid(
    row=0,
    column=2,
    padx=5
)


tk.Button(
    search_frame,
    text="Show All",
    width=12,
    command=display_patients
).grid(
    row=0,
    column=3,
    padx=5
)


# TABLE FRAME

table_frame = tk.Frame(
    root
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)


# Scrollbar

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical"
)

scrollbar.pack(
    side="right",
    fill="y"
)


# TABLE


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
    table_frame,
    columns=columns,
    show="headings",
    yscrollcommand=scrollbar.set
)


scrollbar.config(
    command=table.yview
)


# Headings

for column in columns:

    table.heading(
        column,
        text=column
    )


# Column widths

table.column(
    "ID",
    width=80
)

table.column(
    "Name",
    width=150
)

table.column(
    "Age",
    width=60
)

table.column(
    "Gender",
    width=90
)

table.column(
    "Phone",
    width=130
)

table.column(
    "Doctor",
    width=150
)

table.column(
    "Appointment",
    width=150
)


table.pack(
    fill="both",
    expand=True
)


# Select table row

table.bind(
    "<ButtonRelease-1>",
    select_patient
)



# INITIALIZE PATIENT DATA

patients = load_patients()


# Display existing patients

display_patients()


# START APPLICATION

root.mainloop()