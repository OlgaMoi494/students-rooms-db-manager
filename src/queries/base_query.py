from abc import ABC, abstractmethod
from typing import Any, Dict, List

from src.database import DatabaseConnection


class BaseQuery(ABC):
    @abstractmethod
    def get_query(self) -> str:
        pass

    def execute(self, connection: DatabaseConnection) -> List[Dict[str, Any]]:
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
