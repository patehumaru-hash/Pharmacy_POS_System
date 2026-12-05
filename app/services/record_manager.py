class RecordManager:
    def __init__(self):
        self.records = {}

    def add_record(self, record_id, record):
        if record_id in self.records:
            raise ValueError("Record already exists.")

        self.records[record_id] = record
        return True

    def get_record(self, record_id):
        return self.records.get(record_id)

    def update_record(self, record_id, record):
        if record_id not in self.records:
            raise ValueError("Record not found.")

        self.records[record_id] = record
        return True

    def delete_record(self, record_id):
        if record_id not in self.records:
            raise ValueError("Record not found.")

        del self.records[record_id]
        return True

    def display_records(self):
        return list(self.records.values())

    def count_records(self):
        return len(self.records)

    def clear_records(self):
        self.records.clear()
