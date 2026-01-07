from .base_query import BaseQuery


class RoomMixedGenderQueryExist(BaseQuery):
    def get_query(self) -> str:
        return """
            SELECT r.id, r.name
            FROM rooms r
            WHERE EXISTS (
                SELECT 1 FROM students s
                WHERE s.room_id = r.id AND s.sex = 'M'
            )
            AND EXISTS (
                SELECT 1 FROM students s
                WHERE s.room_id = r.id AND s.sex = 'F'
            );
            """
