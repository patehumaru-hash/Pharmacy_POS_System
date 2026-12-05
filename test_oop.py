from app.models.patient import Patient
from app.models.medicine import Medicine
from app.models.staff import Administrator, Pharmacist, Cashier
from app.services.record_manager import RecordManager

print("========== OOP TESTING ==========")

# Patient object
patient = Patient(1, "Joseph", "Kambay", "076000000")
print("\nPATIENT")
print(patient.display_details())
print(patient.get_record_type())

# Medicine object
medicine = Medicine(1, "Paracetamol", "Panadol", 25, 100)
print("\nMEDICINE")
print(medicine.get_details())

medicine.reduce_stock(5)
print("Stock after sale:", medicine.stock_quantity)

medicine.add_stock(10)
print("Stock after restocking:", medicine.stock_quantity)

print("Calculated total:", Medicine.calculate_total(25, 4))

# Polymorphism
staff_members = [
    Administrator("Admin", "User", "admin"),
    Pharmacist("John", "Pharmacist", "john"),
    Cashier("Mary", "Cashier", "mary")
]

print("\nPOLYMORPHISM")
for staff in staff_members:
    print(staff.full_name, staff.get_permissions())

# Dictionary data structure
manager = RecordManager()
manager = RecordManager()

manager.add_record(
    f"PATIENT-{patient.patient_number}",
    patient
)

manager.add_record(
    f"MEDICINE-{medicine.medicine_id}",
    medicine
)

print("\nRECORD COUNT:", manager.count_records())

for record in manager.display_records():
    print(record.get_details() if isinstance(record, Medicine)
          else record.display_details())