import csv
import json
import os
from datetime import datetime
from collections import Counter

# ==========================================
# MEDICARE+ HOSPITAL MANAGEMENT SYSTEM
# ==========================================

PATIENT_FILE = "patients.csv"
APPOINTMENT_FILE = "appointments.json"
BILLING_FILE = "billing.csv"

PATIENT_FIELDS = [
    "patient_id", "name", "age", "gender",
    "contact", "address", "medical_history"
]

BILLING_FIELDS = [
    "appointment_id", "patient_id", "doctor",
    "category", "date", "amount"
]


# ==========================================
# FILE HANDLING
# ==========================================

def initialize_files():
    if not os.path.exists(PATIENT_FILE):
        with open(PATIENT_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=PATIENT_FIELDS)
            writer.writeheader()

    if not os.path.exists(APPOINTMENT_FILE):
        with open(APPOINTMENT_FILE, "w") as f:
            json.dump([], f, indent=4)

    if not os.path.exists(BILLING_FILE):
        with open(BILLING_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=BILLING_FIELDS)
            writer.writeheader()


def load_patients():
    with open(PATIENT_FILE, "r", newline="") as f:
        return list(csv.DictReader(f))


def save_patients(patients):
    with open(PATIENT_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=PATIENT_FIELDS)
        writer.writeheader()
        writer.writerows(patients)


def load_appointments():
    with open(APPOINTMENT_FILE, "r") as f:
        return json.load(f)


def save_appointments(appointments):
    with open(APPOINTMENT_FILE, "w") as f:
        json.dump(appointments, f, indent=4)


def load_bills():
    with open(BILLING_FILE, "r", newline="") as f:
        return list(csv.DictReader(f))


def save_bills(bills):
    with open(BILLING_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=BILLING_FIELDS)
        writer.writeheader()
        writer.writerows(bills)


# ==========================================
# COMMON FUNCTIONS
# ==========================================

def get_date():
    while True:
        date = input("Enter date (YYYY-MM-DD): ").strip()

        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date
        except ValueError:
            print("Invalid date format!")


def get_time():
    while True:
        time = input("Enter time (HH:MM): ").strip()

        try:
            datetime.strptime(time, "%H:%M")
            return time
        except ValueError:
            print("Invalid time format!")


def find_patient(patient_id):
    patients = load_patients()

    for patient in patients:
        if patient["patient_id"] == patient_id:
            return patient

    return None


def find_appointment(appointment_id):
    appointments = load_appointments()

    for appointment in appointments:
        if appointment["appointment_id"] == appointment_id:
            return appointment

    return None


def display_patient(patient):
    print("\nPatient ID:", patient["patient_id"])
    print("Name:", patient["name"])
    print("Age:", patient["age"])
    print("Gender:", patient["gender"])
    print("Contact:", patient["contact"])
    print("Address:", patient["address"])
    print("Medical History:", patient["medical_history"])


# ==========================================
# A. PATIENT MANAGEMENT
# ==========================================

def register_patient():
    patients = load_patients()

    patient_id = input("Enter Patient ID: ").strip()

    if not patient_id:
        print("Patient ID cannot be empty.")
        return

    if find_patient(patient_id):
        print("Patient ID already exists!")
        return

    name = input("Enter Name: ").strip()

    try:
        age = int(input("Enter Age: "))
        if age <= 0:
            print("Age must be positive.")
            return
    except ValueError:
        print("Invalid age!")
        return

    gender = input("Enter Gender: ").strip()
    contact = input("Enter Contact Number: ").strip()
    address = input("Enter Address: ").strip()
    history = input("Enter Medical History: ").strip()

    if not all([name, gender, contact, address]):
        print("Please fill all required fields.")
        return

    patient = {
        "patient_id": patient_id,
        "name": name,
        "age": str(age),
        "gender": gender,
        "contact": contact,
        "address": address,
        "medical_history": history
    }

    patients.append(patient)
    save_patients(patients)

    print("\nPatient registered successfully!")


def display_patients():
    patients = load_patients()

    if not patients:
        print("No patients registered.")
        return

    print("\n========== REGISTERED PATIENTS ==========")

    for patient in patients:
        display_patient(patient)
        print("----------------------------------------")


def search_patient():
    search = input("Enter Patient ID or Name: ").strip().lower()

    patients = load_patients()

    found = [
        p for p in patients
        if p["patient_id"].lower() == search
        or search in p["name"].lower()
    ]

    if found:
        for patient in found:
            display_patient(patient)
    else:
        print("Patient not found!")


def update_patient():
    patient_id = input("Enter Patient ID to update: ").strip()

    patients = load_patients()

    for patient in patients:
        if patient["patient_id"] == patient_id:

            print("Leave a field empty to keep its current value.")

            name = input("New Name: ").strip()
            age = input("New Age: ").strip()
            gender = input("New Gender: ").strip()
            contact = input("New Contact: ").strip()
            address = input("New Address: ").strip()
            history = input("New Medical History: ").strip()

            if name:
                patient["name"] = name

            if age:
                try:
                    if int(age) <= 0:
                        print("Invalid age. Update cancelled.")
                        return
                    patient["age"] = age
                except ValueError:
                    print("Invalid age. Update cancelled.")
                    return

            if gender:
                patient["gender"] = gender

            if contact:
                patient["contact"] = contact

            if address:
                patient["address"] = address

            if history:
                patient["medical_history"] = history

            save_patients(patients)

            print("Patient information updated!")
            return

    print("Patient not found!")


def delete_patient():
    patient_id = input("Enter Patient ID to delete: ").strip()

    patients = load_patients()

    if not any(p["patient_id"] == patient_id for p in patients):
        print("Patient not found!")
        return

    appointments = load_appointments()

    if any(
        a["patient_id"] == patient_id and a["status"] == "Booked"
        for a in appointments
    ):
        print("Cannot delete: Patient has active appointments.")
        return

    patients = [
        p for p in patients
        if p["patient_id"] != patient_id
    ]

    save_patients(patients)

    # Remove associated appointment and billing records
    appointments = [
        a for a in appointments
        if a["patient_id"] != patient_id
    ]
    save_appointments(appointments)

    bills = [
        b for b in load_bills()
        if b["patient_id"] != patient_id
    ]
    save_bills(bills)

    print("Patient record deleted!")


def medical_history():
    patient_id = input("Enter Patient ID: ").strip()

    patient = find_patient(patient_id)

    if patient:
        print("\n========== MEDICAL HISTORY ==========")
        print("Patient:", patient["name"])
        print("Patient ID:", patient_id)
        print("History:", patient["medical_history"])
    else:
        print("Patient not found!")


def patient_management():
    while True:
        print("\n========== PATIENT MANAGEMENT ==========")
        print("1. Register Patient")
        print("2. Display All Patients")
        print("3. Search Patient")
        print("4. Update Patient")
        print("5. Delete Patient")
        print("6. Display Medical History")
        print("7. Back to Main Menu")

        choice = input("Enter Choice: ")

        if choice == "1":
            register_patient()
        elif choice == "2":
            display_patients()
        elif choice == "3":
            search_patient()
        elif choice == "4":
            update_patient()
        elif choice == "5":
            delete_patient()
        elif choice == "6":
            medical_history()
        elif choice == "7":
            break
        else:
            print("Invalid choice!")


# ==========================================
# B. APPOINTMENT MANAGEMENT
# ==========================================

def add_appointment():
    if not load_patients():
        print("Register a patient first!")
        return

    appointments = load_appointments()

    appointment_id = input("Enter Appointment ID: ").strip()

    if not appointment_id:
        print("Appointment ID cannot be empty.")
        return

    if any(a["appointment_id"] == appointment_id
           for a in appointments):
        print("Appointment ID already exists!")
        return

    patient_id = input("Enter Patient ID: ").strip()

    if not find_patient(patient_id):
        print("Patient does not exist!")
        return

    doctor = input("Enter Doctor Name: ").strip()
    category = input("Enter Appointment Category: ").strip()
    date = get_date()
    time = get_time()

    if not doctor or not category:
        print("Doctor and category are required.")
        return

    # Prevent duplicate doctor and time slot
    for appointment in appointments:
        if (
            appointment["doctor"].lower() == doctor.lower()
            and appointment["date"] == date
            and appointment["time"] == time
            and appointment["status"] == "Booked"
        ):
            print("Doctor already has an appointment at this time!")
            return

    try:
        amount = float(input("Enter Billing Amount (Rs.): "))

        if amount < 0:
            print("Amount cannot be negative.")
            return

    except ValueError:
        print("Invalid billing amount!")
        return

    appointment = {
        "appointment_id": appointment_id,
        "patient_id": patient_id,
        "doctor": doctor,
        "category": category,
        "date": date,
        "time": time,
        "status": "Booked"
    }

    appointments.append(appointment)
    save_appointments(appointments)

    # Save billing details in CSV
    bills = load_bills()

    bills.append({
        "appointment_id": appointment_id,
        "patient_id": patient_id,
        "doctor": doctor,
        "category": category,
        "date": date,
        "amount": f"{amount:.2f}"
    })

    save_bills(bills)

    print("\nAppointment booked successfully!")


def display_daily_appointments():
    date = input("Enter Date (YYYY-MM-DD): ").strip()

    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date!")
        return

    appointments = load_appointments()

    found = [
        a for a in appointments
        if a["date"] == date and a["status"] == "Booked"
    ]

    if not found:
        print("No appointments found!")
        return

    print("\n========== DAILY APPOINTMENTS ==========")

    for a in sorted(found, key=lambda x: x["time"]):
        patient = find_patient(a["patient_id"])
        patient_name = patient["name"] if patient else "Unknown"

        print("\nAppointment ID:", a["appointment_id"])
        print("Patient:", patient_name)
        print("Patient ID:", a["patient_id"])
        print("Doctor:", a["doctor"])
        print("Category:", a["category"])
        print("Date:", a["date"])
        print("Time:", a["time"])


def update_appointment():
    appointment_id = input("Enter Appointment ID: ").strip()

    appointments = load_appointments()

    for a in appointments:
        if a["appointment_id"] == appointment_id:

            if a["status"] != "Booked":
                print("Only booked appointments can be updated.")
                return

            print("Leave a field empty to keep its current value.")

            doctor = input("New Doctor: ").strip()
            category = input("New Category: ").strip()
            date_input = input("New Date (YYYY-MM-DD): ").strip()
            time_input = input("New Time (HH:MM): ").strip()

            try:
                new_date = date_input if date_input else a["date"]
                new_time = time_input if time_input else a["time"]

                datetime.strptime(new_date, "%Y-%m-%d")
                datetime.strptime(new_time, "%H:%M")

            except ValueError:
                print("Invalid date or time!")
                return

            new_doctor = doctor if doctor else a["doctor"]
            new_category = category if category else a["category"]

            for other in appointments:
                if (
                    other["appointment_id"] != appointment_id
                    and other["doctor"].lower() == new_doctor.lower()
                    and other["date"] == new_date
                    and other["time"] == new_time
                    and other["status"] == "Booked"
                ):
                    print("Doctor's time slot is already occupied!")
                    return

            a["doctor"] = new_doctor
            a["category"] = new_category
            a["date"] = new_date
            a["time"] = new_time

            save_appointments(appointments)

            # Update corresponding billing record
            bills = load_bills()

            for bill in bills:
                if bill["appointment_id"] == appointment_id:
                    bill["doctor"] = new_doctor
                    bill["category"] = new_category
                    bill["date"] = new_date

            save_bills(bills)

            print("Appointment updated successfully!")
            return

    print("Appointment not found!")


def cancel_appointment():
    appointment_id = input("Enter Appointment ID: ").strip()

    appointments = load_appointments()

    for a in appointments:
        if a["appointment_id"] == appointment_id:

            if a["status"] == "Cancelled":
                print("Appointment is already cancelled.")
                return

            a["status"] = "Cancelled"
            save_appointments(appointments)

            # Remove billing entry for cancelled appointment
            bills = [
                b for b in load_bills()
                if b["appointment_id"] != appointment_id
            ]

            save_bills(bills)

            print("Appointment cancelled!")
            return

    print("Appointment not found!")


def doctor_appointment_count():
    appointments = load_appointments()

    counts = Counter(
        a["doctor"]
        for a in appointments
        if a["status"] == "Booked"
    )

    if not counts:
        print("No booked appointments.")
        return

    print("\n========== DOCTOR APPOINTMENT COUNTS ==========")

    for doctor, count in counts.most_common():
        print(doctor, ":", count, "appointments")

    doctor, count = counts.most_common(1)[0]

    print("\nHighest number of appointments:")
    print(doctor, "-", count)


def appointment_management():
    while True:
        print("\n========== APPOINTMENT MANAGEMENT ==========")
        print("1. Add Appointment")
        print("2. Display Daily Appointments")
        print("3. Update Appointment")
        print("4. Cancel Appointment")
        print("5. Doctor with Highest Appointments")
        print("6. Back to Main Menu")

        choice = input("Enter Choice: ")

        if choice == "1":
            add_appointment()
        elif choice == "2":
            display_daily_appointments()
        elif choice == "3":
            update_appointment()
        elif choice == "4":
            cancel_appointment()
        elif choice == "5":
            doctor_appointment_count()
        elif choice == "6":
            break
        else:
            print("Invalid choice!")


# ==========================================
# C. HOSPITAL ANALYTICS
# ==========================================

def top_three_doctors():
    appointments = load_appointments()

    counts = Counter(
        a["doctor"]
        for a in appointments
        if a["status"] == "Booked"
    )

    print("\n========== TOP 3 DOCTORS ==========")

    if not counts:
        print("No appointments available.")
        return

    for rank, (doctor, count) in enumerate(
        counts.most_common(3), start=1
    ):
        print(rank, ".", doctor, "-", count, "appointments")


def total_revenue():
    bills = load_bills()

    revenue = sum(float(b["amount"]) for b in bills)

    print("\n========== HOSPITAL REVENUE ==========")
    print("Total Hospital Revenue: Rs.", round(revenue, 2))


def common_category():
    appointments = load_appointments()

    categories = Counter(
        a["category"].lower()
        for a in appointments
        if a["status"] == "Booked"
    )

    print("\n========== COMMON APPOINTMENT CATEGORY ==========")

    if not categories:
        print("No appointments available.")
        return

    category, count = categories.most_common(1)[0]

    print("Most Common Category:", category.title())
    print("Number of Appointments:", count)


def average_billing():
    bills = load_bills()

    if not bills:
        print("No billing records available.")
        return

    total = sum(float(b["amount"]) for b in bills)
    average = total / len(bills)

    print("\n========== AVERAGE PATIENT BILLING ==========")
    print("Total Bills:", len(bills))
    print("Average Billing: Rs.", round(average, 2))


def appointment_statistics():
    appointments = [
        a for a in load_appointments()
        if a["status"] == "Booked"
    ]

    daily = Counter(a["date"] for a in appointments)

    monthly = Counter(
        a["date"][:7] for a in appointments
    )

    print("\n========== DAILY APPOINTMENT STATISTICS ==========")

    if not appointments:
        print("No appointments available.")
        return

    for date, count in sorted(daily.items()):
        print(date, ":", count, "appointments")

    print("\n========== MONTHLY APPOINTMENT STATISTICS ==========")

    for month, count in sorted(monthly.items()):
        print(month, ":", count, "appointments")


def doctor_performance():
    appointments = [
        a for a in load_appointments()
        if a["status"] == "Booked"
    ]

    bills = load_bills()

    doctors = sorted(set(a["doctor"] for a in appointments))

    if not doctors:
        print("No doctor records available.")
        return

    print("\n========== DOCTOR PERFORMANCE ==========")

    for doctor in doctors:

        count = sum(
            1 for a in appointments
            if a["doctor"] == doctor
        )

        revenue = sum(
            float(b["amount"])
            for b in bills
            if b["doctor"] == doctor
        )

        print("\nDoctor:", doctor)
        print("Appointments:", count)
        print("Billing Revenue: Rs.", round(revenue, 2))


def hospital_analytics():
    while True:
        print("\n========== HOSPITAL ANALYTICS ==========")
        print("1. Top 3 Doctors")
        print("2. Total Hospital Revenue")
        print("3. Most Common Appointment Category")
        print("4. Average Patient Billing")
        print("5. Daily and Monthly Statistics")
        print("6. Doctor-wise Performance")
        print("7. Back to Main Menu")

        choice = input("Enter Choice: ")

        if choice == "1":
            top_three_doctors()
        elif choice == "2":
            total_revenue()
        elif choice == "3":
            common_category()
        elif choice == "4":
            average_billing()
        elif choice == "5":
            appointment_statistics()
        elif choice == "6":
            doctor_performance()
        elif choice == "7":
            break
        else:
            print("Invalid choice!")


# ==========================================
# D. REPORTS AND DATA MANAGEMENT
# ==========================================

def generate_hospital_report():
    patients = load_patients()
    appointments = load_appointments()
    bills = load_bills()

    active = [
        a for a in appointments
        if a["status"] == "Booked"
    ]

    revenue = sum(float(b["amount"]) for b in bills)

    filename = "hospital_report.txt"

    with open(filename, "w") as f:
        f.write("========== MEDICARE+ HOSPITAL REPORT ==========\n\n")

        f.write("Total Registered Patients: " + str(len(patients)) + "\n")
        f.write("Total Appointments: " + str(len(appointments)) + "\n")
        f.write("Active Appointments: " + str(len(active)) + "\n")
        f.write("Cancelled Appointments: " +
                str(len(appointments) - len(active)) + "\n")

        f.write("Total Hospital Revenue: Rs. " +
                str(round(revenue, 2)) + "\n\n")

        f.write("========== DOCTOR-WISE SUMMARY ==========\n")

        counts = Counter(a["doctor"] for a in active)

        for doctor, count in counts.most_common():
            f.write(doctor + " : " + str(count) + " appointments\n")

        f.write("\n========== APPOINTMENT DETAILS ==========\n")

        for a in appointments:
            f.write(
                "\nAppointment ID: " + a["appointment_id"] +
                "\nPatient ID: " + a["patient_id"] +
                "\nDoctor: " + a["doctor"] +
                "\nDate: " + a["date"] +
                "\nTime: " + a["time"] +
                "\nStatus: " + a["status"] + "\n"
            )

    print("Hospital report generated:", filename)


def reports_management():
    while True:
        print("\n========== REPORTS AND DATA MANAGEMENT ==========")
        print("1. Save Patient Details in CSV")
        print("2. Save Appointment Records in JSON")
        print("3. Save Billing Information in CSV")
        print("4. Generate Hospital Activity and Revenue Report")
        print("5. Back to Main Menu")

        choice = input("Enter Choice: ")

        if choice == "1":
            save_patients(load_patients())
            print("Patient records saved in patients.csv")

        elif choice == "2":
            save_appointments(load_appointments())
            print("Appointment records saved in appointments.json")

        elif choice == "3":
            save_bills(load_bills())
            print("Billing records saved in billing.csv")

        elif choice == "4":
            generate_hospital_report()

        elif choice == "5":
            break

        else:
            print("Invalid choice!")


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    initialize_files()

    print("\n" + "=" * 55)
    print("          WELCOME TO MEDICARE+")
    print("   HOSPITAL PATIENT & APPOINTMENT SYSTEM")
    print("=" * 55)

    while True:

        print("\n============== MAIN MENU ==============")
        print("1. Patient Management")
        print("2. Appointment Management")
        print("3. Hospital Analytics")
        print("4. Reports and Data Management")
        print("5. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            patient_management()

        elif choice == "2":
            appointment_management()

        elif choice == "3":
            hospital_analytics()

        elif choice == "4":
            reports_management()

        elif choice == "5":
            print("\nThank you for using MediCare+!")
            print("Application closed.")
            break

        else:
            print("Invalid choice! Please try again.")


# Start the application
if __name__ == "__main__":
    main()
