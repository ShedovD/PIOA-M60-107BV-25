from .errors import MissingColumnError, UnknownColumnError, RecordNotFoundError


class Table:
    def __init__(self, columns, records=None):
        self.columns = columns
        self.records = []
        self.next_id = 1
        self.indexes = {}

        if records is not None:
            for record in records:
                if 'id' in record and record['id'] >= self.next_id:
                    self.next_id = record['id'] + 1
                self.records.append(record)

    def create_index(self, column_name):
        if column_name not in self.columns:
            raise UnknownColumnError(column_name)
        self.indexes[column_name] = {}
        for record in self.records:
            value = record.get(column_name)
            if value not in self.indexes[column_name]:
                self.indexes[column_name][value] = []
            self.indexes[column_name][value].append(record['id'])

    def insert_record(self, record):
        for col in self.columns:
            if col not in record:
                raise MissingColumnError(col)

        for col in record:
            if col not in self.columns and col != 'id':
                raise UnknownColumnError(col)

        if 'id' in record:
            if any(r.get('id') == record['id'] for r in self.records):
                raise ValueError(f"Запись с ID {record['id']} уже существует")
            if record['id'] >= self.next_id:
                self.next_id = record['id'] + 1
        else:
            record = {'id': self.next_id, **record}
            self.next_id += 1

        self.records.append(record.copy())

        for column_name in self.indexes:
            value = record.get(column_name)
            if value not in self.indexes[column_name]:
                self.indexes[column_name][value] = []
            self.indexes[column_name][value].append(record['id'])

        return record['id']

    def select_records(self, **filters):
        for key in filters:
            if key not in self.columns and key != 'id':
                raise UnknownColumnError(key)

        if not filters:
            return [record.copy() for record in self.records]

        result = []
        for record in self.records:
            match = True
            for key, value in filters.items():
                if record.get(key) != value:
                    match = False
                    break
            if match:
                result.append(record.copy())
        return result

    def update_record(self, record_id, new_data):
        for record in self.records:
            if record.get('id') == record_id:
                for col in new_data:
                    if col not in self.columns and col != 'id':
                        raise UnknownColumnError(col)
                record.update(new_data)
                return record.copy()
        raise RecordNotFoundError(record_id)

    def delete_record(self, record_id):
        for i, record in enumerate(self.records):
            if record.get('id') == record_id:
                return self.records.pop(i)
        raise RecordNotFoundError(record_id)

    def count(self):
        return len(self.records)