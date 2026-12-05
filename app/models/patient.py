from app.models.person import Person


class Patient(Person):
    def __init__(self, patient_number, first_name, last_name, phone):
        super().__init__(first_name, last_name)

        self.__patient_number = patient_number
        self.__phone = phone

    @property
    def patient_number(self):
        return self.__patient_number

    @property
    def phone(self):
        return self.__phone

    def get_record_type(self):
        return "Patient"

    def display_details(self):
        return {
            "Patient Number": self.patient_number,
            "Full Name": self.full_name,
            "Phone": self.phone
        }

    def update_phone(self, new_phone):
        if not new_phone or not new_phone.strip():
            raise ValueError("Phone number cannot be empty.")

        self.__phone = new_phone.strip()