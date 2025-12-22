import psycopg2
import os
from dotenv import load_dotenv


class DatabaseConnection:
    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance 
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            load_dotenv()
            self.host = os.getenv('DB_HOST', 'localhost')
            self.port = os.getenv('DB_PORT', '5432')
            self.database = os.getenv('DB_NAME', 'students_db')
            self.user = os.getenv('DB_USER', 'postgres')
            self.password = os.getenv('DB_PASSWORD', 'postgres')
            self._initialized = True
    
    def connect(self):
        if self._connection is None or self._connection.closed:
            try:
                self._connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password
                )
            except psycopg2.Error as e:
                print(f"Error connecting to the database: {e}")
                raise
        return self._connection
    
    def get_cursor(self):
        if self._connection is None or self._connection.closed:
            self.connect()
        return self._connection.cursor()
    
    def commit(self):
        if self._connection and not self._connection.closed:
            self._connection.commit()
    
    def rollback(self):
        if self._connection and not self._connection.closed:
            self._connection.rollback()
    
    def disconnect(self):
        if self._connection and not self._connection.closed:
            self._connection.close()
    