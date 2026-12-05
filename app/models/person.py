from abc import ABC, abstractmethod


class Person(ABC):
    person_count = 0

    def __init__(self, first_name, last_name):
        if not first_name or not first_name.strip():
            raise ValueError("First name is required.")

        if not last_name or not last_name.strip():
            raise ValueError("Last name is required.")

        self.__first_name = first_name.strip()
        self.__last_name = last_name.strip()

        Person.person_count += 1

    @property
    def first_name(self):
        return self.__first_name

    @property
    def last_name(self):
        return self.__last_name

    @property
    def full_name(self):
        return f"{self.__first_name} {self.__last_name}"

    def update_name(self, first_name, last_name):
        if not first_name or not first_name.strip():
            raise ValueError("First name is required.")

        if not last_name or not last_name.strip():
            raise ValueError("Last name is required.")

        self.__first_name = first_name.strip()
        self.__last_name = last_name.strip()

    @classmethod
    def get_person_count(cls):
        return Person.person_count

    @staticmethod
    def validate_name(name):
        return isinstance(name, str) and bool(name.strip())

    @abstractmethod
    def get_record_type(self):
        pass