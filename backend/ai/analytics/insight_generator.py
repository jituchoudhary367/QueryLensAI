import json
from openai import OpenAI
from ...core.config import settings
from typing import Dict, Any

class InsightGenerator:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"

    def generate_insights(self, question: str, sql: str, profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Takes the original question, the executed SQL, and the data profile, 
        and produces natural-language insights (executive summary, trends, anomalies, etc).
        Returns a structured dictionary representing the "Key Insights" panel.
        """
        profile_json = json.dumps(profile, default=str)
        
        system_prompt = """
You are an expert Data Analyst. Your job is to analyze the profile of a SQL query result 
and answer the user's original question with a natural-language executive summary.

Produce a structured JSON response matching this schema:
{
    "summary": "A 1-2 sentence executive summary directly answering the user's question.",
    "metrics": [
        {
            "name": "Metric Name",
            "value": "Metric Value (e.g. $14M)",
            "trend": "up" | "down" | "neutral" | null,
            "trend_percentage": "14.2%" | null
        }
    ],
    "observations": [
        "Bullet point 1 detailing an interesting trend or anomaly.",
        "Bullet point 2 detailing comparative analysis if applicable."
    ]
}

Strictly return ONLY the raw JSON object. Do not wrap it in markdown blockquotes like ```json ... ```.
"""

        user_content = f"Question: {question}\nSQL: {sql}\n\nData Profile (from result set):\n{profile_json}"
        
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
            return {
                "summary": f"Failed to generate insights: {str(e)}",
                "metrics": [],
                "observations": []
            }
