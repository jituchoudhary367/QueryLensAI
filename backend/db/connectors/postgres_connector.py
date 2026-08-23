import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .base import BaseDBConnector
from ...core.exceptions import ConnectionError, SQLExecutionError
from sqlalchemy.sql import text

# Simple in-memory cache of engines to reuse pools per connection URL
_engine_cache = {}

class PostgresConnector(BaseDBConnector):
    def _get_engine(self):
        url = f"postgresql://{self.connection_info.get('username')}:{self.connection_info.get('password')}@{self.connection_info.get('host')}:{self.connection_info.get('port', 5432)}/{self.connection_info.get('database')}"
        if url not in _engine_cache:
            try:
                # Add pool limits: pool_size=10, max_overflow=20
                _engine_cache[url] = create_engine(url, pool_size=10, max_overflow=20)
            except Exception as e:
                raise ConnectionError(f"Failed to create connection pool: {str(e)}")
        return _engine_cache[url]

    def test_connection(self) -> bool:
        try:
            engine = self._get_engine()
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def execute_query(self, query: str) -> dict:
        start_time = time.time()
        try:
            engine = self._get_engine()
            with engine.connect() as conn:
                # Security/Robustness: Enforce 30-second query timeout
                conn.execute(text("SET statement_timeout = 30000;"))
                
                # Check for SELECT only in defense-in-depth layer before execution
                if not query.strip().upper().startswith("SELECT") and not query.strip().upper().startswith("WITH"):
                    raise SQLExecutionError("Defense-in-depth block: Non-SELECT query attempted at execution layer.")
                
                result = conn.execute(text(query))
                
                columns = result.keys()
                rows = [dict(zip(columns, row)) for row in result.fetchall()]
                row_count = len(rows)
            
            execution_time = time.time() - start_time
            
            return {
                "columns": list(columns),
                "rows": rows,
                "row_count": row_count,
                "execution_time_ms": round(execution_time * 1000, 2)
            }
        except Exception as e:
            error_msg = str(e)
            if "timeout" in error_msg.lower():
                raise SQLExecutionError("Query execution timed out (exceeded 30 seconds).")
            elif "permission denied" in error_msg.lower():
                raise SQLExecutionError(f"Permission denied: {error_msg}")
            elif "operationalerror" in error_msg.lower():
                raise ConnectionError("Database unreachable. Please check your connection settings.")
            else:
                raise SQLExecutionError(f"SQL execution failed: {error_msg}")
