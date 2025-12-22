from datetime import datetime
from .base_loader import DataLoader


class StudentLoader(DataLoader):
    
    def insert_to_db(self, data, connection):
        cursor = connection.get_cursor()
        cursor.execute("DELETE FROM students")
        
        insert_query = """
        INSERT INTO students (id, name, birthday, sex, room_id)
        VALUES(%s, %s, %s, %s, %s)
        """

        for student in data:
            birthday = datetime.fromisoformat(student['birthday'])
            cursor.execute(
                insert_query, (
                    student['id'],
                    student['name'],
                    birthday,
                    student['sex'],
                    student['room']
                )
            )
        connection.commit()
        return len(data)
