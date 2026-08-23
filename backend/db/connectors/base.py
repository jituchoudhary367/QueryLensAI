from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseDBConnector(ABC):
    def __init__(self, connection_info: dict):
        self.connection_info = connection_info
        
    @abstractmethod
    def test_connection(self) -> bool:
        """Pings the target database and returns True if successful."""
        pass
        
    @abstractmethod
    def execute_query(self, query: str) -> Dict[str, Any]:
        """Executes a query and returns columns and rows."""
        pass
