from abc import abstractmethod

from app.models.person import Person


class Staff(Person):

    def __init__(self, first_name, last_name, username):
        super().__init__(first_name, last_name)

        if not username or not username.strip():
            raise ValueError("Username is required.")

        self.__username = username.strip()

    @property
    def username(self):
        return self.__username

    def get_record_type(self):
        return "Staff"

    @abstractmethod
    def get_permissions(self):
        pass


class Administrator(Staff):

    def get_permissions(self):
        return [
            "Manage Users",
            "Manage Medicines",
            "Manage Patients",
            "Manage Inventory",
            "View Reports"
        ]


class Pharmacist(Staff):

    def get_permissions(self):
        return [
            "Manage Prescriptions",
            "Dispense Medicines",
            "View Patients"
        ]


class Cashier(Staff):

    def get_permissions(self):
        return [
            "Process Sales",
            "Receive Payments",
            "Generate Receipts"
        ]