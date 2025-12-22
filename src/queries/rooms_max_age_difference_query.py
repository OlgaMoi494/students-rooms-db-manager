from .base_query import BaseQuery


class RoomsMaxAgeDifferenceQuery(BaseQuery):
    
    def get_query(self):
        return """
        SELECT
            r.id room_id,
            r.name room_name,
            MAX(EXTRACT(YEAR FROM AGE(s.birthday)))
                - MIN(EXTRACT(YEAR FROM AGE(s.birthday))) age_difference
            FROM rooms r INNER JOIN students s ON s.room_id=r.id
            GROUP BY r.id, r.name
            HAVING COUNT(s.id) > 1
            ORDER BY age_difference DESC
            LIMIT 5
        """
        