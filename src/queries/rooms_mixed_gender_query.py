from .base_query import BaseQuery


class RoomMixedGenderQuery(BaseQuery):
    def get_query(self) -> str:
        return """
            SELECT
                r.id room_id,
                r.name room_name
            FROM rooms r INNER JOIN students s ON s.room_id=r.id
            GROUP BY r.id, r.name
            HAVING COUNT(DISTINCT s.sex) > 1
            """
