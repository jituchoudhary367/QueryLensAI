import time
from typing import Dict, Any, List
from .client import PowerBIClient
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type

class DatasetService:
    def __init__(self):
        self.client = PowerBIClient()

    @retry(wait=wait_exponential(multiplier=2, min=4, max=30), stop=stop_after_attempt(5))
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
        # Check for rate limits and raise exception for tenacity
        if res.get("status_code") == 429:
            raise Exception("Power BI API Rate Limit (429) hit during dataset creation")
        return res.get("id", "dummy_dataset_id")

    @retry(wait=wait_exponential(multiplier=2, min=4, max=30), stop=stop_after_attempt(5))
    def push_data(self, dataset_id: str, table_name: str, rows: List[Dict[str, Any]]) -> bool:
        """
        Pushes rows to the specified table in the dataset.
        """
        # API: POST https://api.powerbi.com/v1.0/myorg/datasets/{datasetId}/tables/{tableName}/rows
        res = self.client.post(f"/datasets/{dataset_id}/tables/{table_name}/rows", {"rows": rows})
        if res.get("status_code") == 429:
            raise Exception("Power BI API Rate Limit (429) hit during data push")
        return res.get("status") == "success"
