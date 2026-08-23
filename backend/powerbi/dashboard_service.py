from typing import Dict, Any, List
from .client import PowerBIClient

class DashboardService:
    def __init__(self):
        self.client = PowerBIClient()

    def create_dashboard(self, dashboard_name: str) -> str:
        """
        Creates a new dashboard.
        """
        payload = {"name": dashboard_name}
        res = self.client.post("/dashboards", payload)
        return res.get("id", "dummy_dashboard_id")
        
    def pin_visual(self, dashboard_id: str, report_id: str, dataset_id: str, visual_name: str) -> bool:
        """
        Pins a report visual to a dashboard.
        """
        payload = {
            "datasetId": dataset_id,
            "reportId": report_id,
            "visualName": visual_name
        }
        res = self.client.post(f"/dashboards/{dashboard_id}/tiles", payload)
        return res.get("status") == "success"
