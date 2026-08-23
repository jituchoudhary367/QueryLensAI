from typing import Dict, Any, List
from .client import PowerBIClient

class DatasetService:
    def __init__(self):
        self.client = PowerBIClient()

    def create_dataset(self, title: str, schema_def: Dict[str, Any]) -> str:
        """
        Creates a new push dataset in Power BI.
        Returns the Dataset ID.
        """
        # API: POST https://api.powerbi.com/v1.0/myorg/datasets
        payload = {
            "name": title,
            "defaultMode": "Push",
            "tables": schema_def.get("tables", [])
        }
        res = self.client.post("/datasets", payload)
        return res.get("id", "dummy_dataset_id")

    def push_data(self, dataset_id: str, table_name: str, rows: List[Dict[str, Any]]) -> bool:
        """
        Pushes rows to the specified table in the dataset.
        """
        # API: POST https://api.powerbi.com/v1.0/myorg/datasets/{datasetId}/tables/{tableName}/rows
        res = self.client.post(f"/datasets/{dataset_id}/tables/{table_name}/rows", {"rows": rows})
        return res.get("status") == "success"
