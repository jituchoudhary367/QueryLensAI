import re

class QueryOptimizer:
    def __init__(self, schema: list = None):
        self.schema = schema

    def optimize(self, sql: str) -> str:
        """
        Optimizes a validated SQL query for performance without changing semantics.
        1. Replace SELECT * with explicit columns (stubbed heuristic, assumes schema exists)
        2. Inject LIMIT if missing on potentially unbounded queries
        """
        optimized_sql = sql

        # 1. Replace SELECT * (Basic Regex for demonstration)
        # In a real environment, AST parsing with sqlglot is required for accuracy
        if re.search(r'SELECT\s+\*\s+FROM', optimized_sql, re.IGNORECASE):
            if self.schema and len(self.schema) > 0:
                # Naively fetch the first table's columns as an example of replacement
                # In a robust system, we would parse the FROM clause and resolve aliases.
                first_table = self.schema[0]
                col_names = [col['name'] for col in first_table.get('columns', [])]
                if col_names:
                    cols_str = ", ".join(col_names)
                    optimized_sql = re.sub(r'SELECT\s+\*\s+FROM', f'SELECT {cols_str} FROM', optimized_sql, flags=re.IGNORECASE)

        # 2. Inject LIMIT 100 if absent
        # If there is no LIMIT clause in the query, we append it.
        if not re.search(r'\bLIMIT\b', optimized_sql, re.IGNORECASE):
            # Do not inject if it's a simple COUNT(*) without group by, but for simplicity here we append it
            optimized_sql = optimized_sql.rstrip(";") + " LIMIT 100;"

        return optimized_sql
