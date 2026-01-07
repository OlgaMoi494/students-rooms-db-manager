import os
from typing import Optional

import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection as PgConnection
from psycopg2.extensions import cursor as PgCursor


class DatabaseConnection:
    _instance: Optional["DatabaseConnection"] = None
    _connection: Optional[PgConnection] = None

    def __new__(cls) -> "DatabaseConnection":
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            load_dotenv()
            self.host: str = os.getenv("DB_HOST", "localhost")
            self.port: str = os.getenv("DB_PORT", "5432")
            self.database: str = os.getenv("DB_NAME", "students_db")
            self.user: str = os.getenv("DB_USER", "postgres")
            self.password: str = os.getenv("DB_PASSWORD", "postgres")
            self._initialized: bool = True

    def connect(self) -> PgConnection:
        if self._connection is None or self._connection.closed:
            try:
                self._connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                )
            except psycopg2.Error as e:
                print(f"Error connecting to the database: {e}")
                raise
        return self._connection

    def get_cursor(self) -> PgCursor:
        if self._connection is None or self._connection.closed:
            self.connect()
        return self._connection.cursor()

    def commit(self) -> None:
        if self._connection and not self._connection.closed:
            self._connection.commit()

    def rollback(self) -> None:
        if self._connection and not self._connection.closed:
            self._connection.rollback()

    def disconnect(self) -> None:
        if self._connection and not self._connection.closed:
            self._connection.close()
