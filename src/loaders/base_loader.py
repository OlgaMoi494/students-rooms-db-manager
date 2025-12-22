import json
from abc import ABC, abstractmethod


class DataLoader(ABC):

    def _load_from_file(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data

    @abstractmethod
    def insert_to_db(self, data, connection):
        pass

    def load_and_insert(self, file_path, connection):
        data = self._load_from_file(file_path)
        count = self.insert_to_db(data, connection)
        print(f'{count} entries inserted')
        return count
    