from typing import Dict, Any, List
from .client import PowerBIClient

class ReportService:
    def __init__(self):
        self.client = PowerBIClient()

    def create_report(self, dataset_id: str, report_name: str) -> str:
        """
        Creates a new report using the specified dataset.
        """
        payload = {
            "datasetId": dataset_id,
            "name": report_name
        }
        res = self.client.post("/reports", payload)
        return res.get("id", "dummy_report_id")
        
    def configure_visuals(self, report_id: str, visuals_spec: List[Dict[str, Any]]) -> bool:
        """
        Stub to apply visual layouts to a report.
        Real Power BI REST API has limitations on direct visual creation via REST (usually requires embedding JS API or deploying a PBIX template).
        We simulate this configuration for the data-driven pipeline.
        """
        res = self.client.put(f"/reports/{report_id}/layout", {"visuals": visuals_spec})
        return res.get("status") == "success"
