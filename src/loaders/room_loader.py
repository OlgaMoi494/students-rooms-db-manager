from typing import Any, Dict, List

from src.database import DatabaseConnection

from .base_loader import DataLoader


class RoomLoader(DataLoader):
    def insert_to_db(
        self, data: List[Dict[str, Any]], connection: DatabaseConnection
    ) -> int:
        cursor = connection.get_cursor()
        cursor.execute("DELETE FROM rooms")
        insert_query = "INSERT INTO rooms (id, name) VALUES (%s, %s)"
        for room in data:
            cursor.execute(insert_query, (room["id"], room["name"]))
        connection.commit()
        return len(data)
