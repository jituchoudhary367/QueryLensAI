import sqlglot
from sqlglot import exp
from ...core.exceptions import PolicyViolationError

class SQLValidator:
    def __init__(self, db_engine: str):
        # Map our engine names to sqlglot dialects
        dialect_map = {
            "postgres": "postgres",
            "mysql": "mysql",
            "sqlserver": "tsql",
            "sqlite": "sqlite"
        }
        self.dialect = dialect_map.get(db_engine, "postgres")
        self.max_rows = 1000 # Configurable limit

    def validate_and_format(self, sql: str) -> str:
        """
        Parses SQL, enforces read-only policies, applies a row limit, and formats it.
        """
        try:
            parsed = sqlglot.parse_one(sql, read=self.dialect)
        except Exception as e:
            raise PolicyViolationError(f"Failed to parse SQL: {str(e)}")

        # 1. Enforce SELECT only
        if not isinstance(parsed, exp.Select):
            raise PolicyViolationError("Only SELECT queries are allowed.")
            
        # 2. Look for forbidden keywords in AST (like DELETE, UPDATE, INSERT, DROP)
        for node in parsed.walk():
            node_type = type(node[0])
            if node_type in (exp.Delete, exp.Update, exp.Insert, exp.Drop, exp.Create, exp.Alter):
                raise PolicyViolationError(f"Forbidden SQL operation detected: {node_type.__name__}")

        # 3. Apply row limit (LIMIT)
        # Note: syntax for limit varies by dialect (e.g. TOP in T-SQL, LIMIT in PG). 
        # sqlglot handles transpiling nicely, but we can just set the limit on the AST.
        if hasattr(parsed, "args"):
            current_limit = parsed.args.get("limit")
            if not current_limit:
                parsed = parsed.limit(self.max_rows)
            else:
                try:
                    limit_val = int(current_limit.expression.this)
                    if limit_val > self.max_rows:
                        parsed = parsed.limit(self.max_rows)
                except:
                    parsed = parsed.limit(self.max_rows)

        # Transpile back to target dialect string
        safe_sql = parsed.sql(dialect=self.dialect)
        return safe_sql
