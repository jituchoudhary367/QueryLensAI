from .connectors.base import BaseDBConnector
from typing import Dict, Any

class QueryExecutor:
    def __init__(self, connector: BaseDBConnector):
        self.connector = connector
        
    def execute(self, sql: str) -> Dict[str, Any]:
        """
        Executes the SQL using the appropriate connector.
        In Phase 1, this blocks synchronously.
        """
        return self.connector.execute_query(sql)
