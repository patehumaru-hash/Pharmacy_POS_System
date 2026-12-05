import os
import psycopg2


class DatabaseConnection:

    def __init__(self):
        self.connection = None

    def connect(self):
        try:
            password = os.getenv("PHARMACY_DB_PASSWORD")

            if not password:
                print("Database password environment variable is missing.")
                return None

            self.connection = psycopg2.connect(
                host="localhost",
                port="5432",
                database="pharmacy_pos_db",
                user="postgres",
                password=password
            )

            print("Database connected successfully!")

            return self.connection

        except psycopg2.Error as error:
            print("Database connection failed:", error)
            return None

    def disconnect(self):

        if self.connection:
            self.connection.close()
            self.connection = None

            print("Database connection closed.")