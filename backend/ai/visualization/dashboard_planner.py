import json
from openai import OpenAI
from ...core.config import settings
from typing import Dict, Any, List

class DashboardPlanner:
    def __init__(self, db_engine: str):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"
        self.db_engine = db_engine

    def plan_sql_for_visuals(self, spec: Dict[str, Any], schema: list) -> List[Dict[str, Any]]:
        """
        Takes the dashboard spec and database schema, and generates a safe SQL query 
        for each visual in the dashboard independently.
        """
        schema_json = json.dumps(schema, indent=2)
        spec_json = json.dumps(spec, indent=2)
        
        system_prompt = f"""
You are an expert SQL assistant for a {self.db_engine} database.
You are given a JSON Dashboard Specification and the Database Schema.
For each visual defined in the spec, generate a valid {self.db_engine} SQL query to fetch its data.

Rules:
1. ONLY generate SELECT queries. DO NOT use DDL/DML.
2. If filters are defined in the spec, apply them using WHERE clauses.
3. Group the output as a JSON array of objects, where each object has:
   - "title": the title of the visual
   - "sql": the raw SQL query

Example Output:
[
  {{
    "title": "Revenue by Region",
    "sql": "SELECT region, SUM(amount) as revenue FROM sales GROUP BY region"
  }}
]
"""
        user_content = f"Database Schema:\n{schema_json}\n\nDashboard Spec:\n{spec_json}"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.0,
                response_format={"type": "json_object"} # We will ask for an object containing an array to guarantee valid JSON
            )
            raw_content = response.choices[0].message.content.strip()
            # If the LLM returns an array directly despite the hint, handle it.
            # Usually response_format={"type": "json_object"} requires an object. Let's adjust prompt.
            raise Exception("Using object format instead.")
        except Exception:
            # Let's use standard string parsing since we want a list
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt + "\nReturn ONLY valid JSON array."},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.0,
            )
            raw_content = response.choices[0].message.content.strip()
            # Remove possible markdown
            if raw_content.startswith("```json"):
                raw_content = raw_content[7:-3]
            elif raw_content.startswith("```"):
                raw_content = raw_content[3:-3]
            
            return json.loads(raw_content.strip())
