import psycopg2
import time
from .base import BaseDBConnector
from ...core.exceptions import ConnectionError, SQLExecutionError

class PostgresConnector(BaseDBConnector):
    def _get_connection(self):
        try:
            return psycopg2.connect(
                host=self.connection_info.get("host"),
                port=self.connection_info.get("port", 5432),
                dbname=self.connection_info.get("database"),
                user=self.connection_info.get("username"),
                password=self.connection_info.get("password")
            )
        except Exception as e:
            raise ConnectionError(f"Failed to connect to PostgreSQL: {str(e)}")

    def test_connection(self) -> bool:
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            conn.close()
            return True
        except Exception:
            return False

    def execute_query(self, query: str) -> dict:
        start_time = time.time()
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query)
            
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            rows = cursor.fetchall()
            row_count = len(rows)
            
            conn.close()
            execution_time = time.time() - start_time
            
            return {
                "columns": columns,
                "rows": [dict(zip(columns, row)) for row in rows],
                "row_count": row_count,
                "execution_time_ms": round(execution_time * 1000, 2)
            }
        except Exception as e:
            raise SQLExecutionError(f"SQL execution failed: {str(e)}")
