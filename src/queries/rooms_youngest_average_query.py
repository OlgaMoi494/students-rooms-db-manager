from .base_query import BaseQuery


class RoomsYoungestAverageQuery(BaseQuery):
    def get_query(self) -> str:
        return """
        SELECT
            r.id room_id,
            AVG(EXTRACT(YEAR FROM AGE(s.birthday))) avg_age
        FROM rooms r INNER JOIN students s on s.room_id=r.id
        GROUP BY r.id
        ORDER BY avg_age ASC
        LIMIT 5
        """
