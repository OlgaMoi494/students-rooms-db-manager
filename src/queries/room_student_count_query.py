from .base_query import BaseQuery


class RoomStudentCountQuery(BaseQuery):
    def get_query(self) -> str:
        return """
            SELECT
                r.id room_id,
                r.name room_name,
                COUNT(s.id) as student_count
            FROM rooms r
            LEFT JOIN students s ON r.id = s.room_id
            GROUP BY r.id, r.name
        """
