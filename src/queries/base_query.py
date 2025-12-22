from abc import ABC, abstractmethod


class BaseQuery(ABC):
    @abstractmethod
    def get_query(self):
        pass

    def execute(self, connection):
        cursor = connection.get_cursor()
        try:
            cursor.execute(self.get_query())
            columns = [desc[0] for desc in cursor.description]
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            return results
        finally:
            cursor.close()