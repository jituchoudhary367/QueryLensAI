import json
from openai import OpenAI
from ...core.config import settings
from typing import Dict, Any

class VisualizationSpecGenerator:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"

    def generate_spec(self, request: str, schema: list) -> Dict[str, Any]:
        """
        Generates a strictly structured JSON dashboard spec from the user's natural language request.
        """
        schema_json = json.dumps(schema, indent=2)
        
        system_prompt = """
You are an expert BI Dashboard Architect. Your task is to interpret a user's dashboard request and design a dashboard specification based on the provided database schema.

Extract metrics (measures) and dimensions (breakdowns) that are available in the schema.
Choose appropriate chart types based on the metric/dimension pairing (e.g., line_chart for time, bar_chart for categorical comparison).

Output strictly in this JSON structure:
{
  "dashboard_title": "string",
  "kpis": ["string (e.g., 'Total Revenue')"],
  "visuals": [
    { 
      "type": "line_chart|bar_chart|pie_chart|area_chart|table|kpi_card",
      "title": "string",
      "metric": "string (the column name or formula like 'SUM(amount)')",
      "dimension": "string (the column name for breakdown)" 
    }
  ],
  "filters": ["string (e.g., 'date >= 2023-01-01')"]
}

Rules:
1. ONLY return the raw JSON object. Do not wrap in ```json ... ```.
2. Ensure the metrics and dimensions actually exist in or can be derived from the provided schema.
"""
        user_content = f"Database Schema:\n{schema_json}\n\nUser Request: {request}"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            raw_content = response.choices[0].message.content.strip()
            return json.loads(raw_content)
        except Exception as e:
            raise Exception(f"Failed to generate visualization spec: {str(e)}")
