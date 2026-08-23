from openai import OpenAI
from ...core.config import settings

class IntentDetector:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"

    def is_visualization_request(self, text: str) -> bool:
        """
        Detects if a user's natural language request is explicitly asking for a dashboard or visualization.
        """
        prompt = f"""
You are an intent classifier. Your task is to determine if the following user request is explicitly asking to generate a dashboard, visualization, chart, or graph.

Examples of VISUALIZATION intent (return true):
- "Create a sales dashboard"
- "Visualize revenue by region"
- "Build a dashboard showing top products"

Examples of NORMAL query intent (return false):
- "What is our total revenue?"
- "Show me the top 10 customers"
- "List all employees in the engineering department"

User Request: "{text}"

Return strictly 'true' or 'false' (without quotes).
"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0
            )
            content = response.choices[0].message.content.strip().lower()
            return 'true' in content
        except Exception:
            # Fallback heuristic
            keywords = ['dashboard', 'visualize', 'chart', 'graph', 'plot']
            return any(k in text.lower() for k in keywords)
