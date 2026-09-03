# 🏥 Hospital Registration System

A simple and user-friendly **Hospital Registration System** developed using **Python, Tkinter, and JSON**. This desktop application provides a graphical user interface (GUI) for registering and managing patient records efficiently.

## 📌 Project Overview

The **Hospital Registration System** is a desktop-based application designed to manage basic patient registration and record operations.

It allows users to register new patients, search for existing patients, update patient information, delete records, and view all registered patients through an easy-to-use graphical interface.

Patient information is stored permanently in a **JSON file**, allowing records to remain available even after the application is closed.

## ✨ Features

* 👤 **Register New Patient**

  * Add new patient details through the registration form.

* 🔍 **Search Patient**

  * Search for a patient using their unique Patient ID.

* ✏️ **Update Patient**

  * Modify the information of an existing patient.

* 🗑️ **Delete Patient**

  * Delete patient records when required.

* 📋 **View All Patients**

  * Display all registered patients in a structured table.

* 🧹 **Clear Form**

  * Clear all input fields with a single action.

* 🔐 **Duplicate Patient ID Prevention**

  * Prevents multiple patients from being registered with the same Patient ID.

* ✅ **Input Validation**

  * Validates user input and ensures that the Age field contains numbers.

* 💾 **Permanent Data Storage**

  * Patient records are stored in a JSON file for persistent data management.

* 🖥️ **User-Friendly GUI**

  * Simple graphical interface developed using Tkinter.

## 🛠️ Technologies Used

| Technology       | Purpose                               |
| ---------------- | ------------------------------------- |
| **Python 3**     | Core programming language             |
| **Tkinter**      | Graphical User Interface              |
| **JSON**         | Patient data storage                  |
| **OS Module**    | Checking file existence               |
| **ttk.Treeview** | Displaying patient records in a table |

## 📂 Project Structure

```text
Hospital-Registration-System/
│
├── hospital_registration.py
├── patients.json
└── README.md
```

### File Description

* **`hospital_registration.py`** – Main Python application.
* **`patients.json`** – Stores patient records.
* **`README.md`** – Project documentation.

> The `patients.json` file is created automatically if it does not already exist.

## ⚙️ Requirements

To run this project, you need:

* Python 3.x
* Tkinter

No external Python libraries are required.

## 🚀 How to Run

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
```

### Step 2: Navigate to the Project Directory

```bash
cd Hospital-Registration-System
```

### Step 3: Run the Application

```bash
python hospital_registration.py
```

The Hospital Registration System GUI will open on your computer.

## 🔄 System Workflow

```text
Start Application
       ↓
Open Registration Form
       ↓
Enter Patient Details
       ↓
Validate Information
       ↓
Check Patient ID
       ↓
Save Patient Record
       ↓
Display Record in Table
       ↓
Search / Update / Delete
       ↓
Save Changes to JSON
```

## 💾 Data Storage

The application uses a JSON file named:

```text
patients.json
```

Patient records are read from and saved to this file using Python's built-in `json` module.

Example:

```json
[
    {
        "patient_id": "P001",
        "name": "Rahul Kumar",
        "age": 25,
        "gender": "Male"
    }
]
```

This provides simple and lightweight persistent storage without requiring a separate database.

## 🎯 Project Objectives

The main objectives of this project are:

1. Develop a basic hospital patient registration system.
2. Create a user-friendly desktop GUI using Tkinter.
3. Implement patient record management operations.
4. Prevent duplicate Patient IDs.
5. Validate user input.
6. Store patient data permanently using JSON.
7. Demonstrate practical Python programming concepts.

## 🔮 Future Enhancements

The system can be further improved by adding:

* 🔐 User login and authentication
* 👨‍⚕️ Doctor management
* 📅 Appointment scheduling
* 💊 Prescription management
* 🏥 Room and bed allocation
* 🔎 Advanced search and filtering
* 📊 Patient reports and statistics
* 🗄️ MySQL/MariaDB database integration
* 🧾 Printable patient registration receipts
* ☁️ Cloud-based data storage

## 📚 Learning Outcomes

This project demonstrates practical knowledge of:

* Python programming
* Tkinter GUI development
* Functions
* Conditional statements
* File handling
* JSON data handling
* CRUD operations
* Input validation
* Exception handling
* `ttk.Treeview`
* Basic desktop application development

## 📄 License

This project is developed for **educational and learning purposes**.

## 👨‍💻 Author

**Chirag Kumar**

A Python-based Hospital Registration System developed as a desktop GUI project.

