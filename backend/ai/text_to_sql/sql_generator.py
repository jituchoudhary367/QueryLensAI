import json
from openai import OpenAI
from ...core.config import settings

class SQLGenerator:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o" # default model, could be configurable

    def generate_sql(self, question: str, schema: list, db_engine: str, error_feedback: str = None, 
                     previous_question: str = None, previous_sql: str = None) -> str:
        """
        Generates SQL for the given question and schema.
        If error_feedback is provided, it asks the LLM to fix the previously generated query.
        """
        schema_json = json.dumps(schema, indent=2)
        
        system_prompt = f"""
You are an expert SQL assistant for a {db_engine} database. 
Your task is to generate a valid {db_engine} SQL query based on the user's natural language question and the provided database schema.

Important Rules:
1. ONLY generate a SELECT query. Do not generate UPDATE, DELETE, DROP, INSERT, or any DDL commands.
2. Return ONLY the raw SQL query. Do not include markdown formatting like ```sql ... ```. Do not include explanations.
3. Ensure the query is compatible with {db_engine}.
4. Only use tables and columns explicitly provided in the schema.
"""
        
        user_content = f"Schema:\n{schema_json}\n\n"
        
        if previous_question and previous_sql:
            user_content += f"Previous Question: {previous_question}\nPrevious SQL: {previous_sql}\n\n"
            user_content += f"Follow-up Question: {question}"
        else:
            user_content += f"Question: {question}"
        
        if error_feedback:
            user_content += f"\n\nThe previous query you generated failed with this error: {error_feedback}. Please fix the query."

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.0
            )
            raw_sql = response.choices[0].message.content.strip()
            
            # Basic cleanup if the LLM still returns markdown
            if raw_sql.startswith("```sql"):
                raw_sql = raw_sql[6:]
            if raw_sql.startswith("```"):
                raw_sql = raw_sql[3:]
            if raw_sql.endswith("```"):
                raw_sql = raw_sql[:-3]
                
            return raw_sql.strip()
        except Exception as e:
            raise RuntimeError(f"LLM Generation failed: {str(e)}")
