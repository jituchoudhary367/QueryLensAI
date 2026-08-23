import json
from openai import OpenAI
from ...core.config import settings

class SQLGenerator:
    def __init__(self, dialect: str = "PostgreSQL"):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o" # default model, could be configurable
        self.dialect = dialect

    def generate_sql(self, 
                     question: str, 
                     schema_context: list, 
                     previous_question: str = None, 
                     previous_sql: str = None,
                     business_context: list = None,
                     error_feedback: str = None) -> str:
        """
        Generates a SQL query using the LLM based on the user's question, schema, and optional conversational/business context.
        """
        schema_str = json.dumps(schema_context, indent=2)
        
        system_prompt = f"""You are an expert {self.dialect} SQL developer.
Your task is to write a highly optimized SQL query that accurately answers the user's question using the provided database schema.

Rules:
1. Return ONLY the raw SQL query. Do not wrap it in ```sql ... ``` block. Do not provide explanations.
2. Ensure the query is valid {self.dialect} syntax.
3. Use fully qualified column names (e.g., table.column) if joining tables.
4. If asked for a "top N" result and the limit is not specified, use a default limit of 100.
"""

        if business_context:
            context_str = "\n".join([f"- {item['term']}: {item['definition']}" for item in business_context])
            system_prompt += f"\n\nCRITICAL BUSINESS DEFINITIONS (USE THESE WHEN GENERATING SQL):\n{context_str}"

        user_content = f"Schema:\n{schema_str}\n\n"
        
        if previous_question and previous_sql:
            user_content += f"Previous Question: {previous_question}\nPrevious SQL: {previous_sql}\n\nFollow-up Question: {question}"
        else:
            user_content += f"Question: {question}"
            
        if error_feedback:
            user_content += f"\n\nERROR FEEDBACK FROM PREVIOUS ATTEMPT (FIX IT):\n{error_feedback}"

        import time
        from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type

        # Simple Circuit Breaker (in-memory for demo, should be Redis in pure stateless prod)
        if getattr(self.__class__, '_circuit_breaker_tripped_until', 0) > time.time():
            raise RuntimeError("AI service temporarily unavailable, try again shortly")

        @retry(
            wait=wait_exponential(multiplier=1, min=2, max=10), 
            stop=stop_after_attempt(3),
            retry=retry_if_exception_type(Exception),
            reraise=True
        )
        def _call_llm():
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content}
                    ],
                    temperature=0.0
                )
                # Reset circuit breaker on success
                self.__class__._consecutive_failures = 0
                return response
            except Exception as e:
                failures = getattr(self.__class__, '_consecutive_failures', 0) + 1
                self.__class__._consecutive_failures = failures
                if failures >= 3:
                    # Trip for 60 seconds
                    self.__class__._circuit_breaker_tripped_until = time.time() + 60
                raise e

        try:
            response = _call_llm()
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
            # If it's already a circuit breaker error, just raise it cleanly
            if "unavailable" in str(e):
                raise e
            raise RuntimeError(f"LLM Generation failed after retries: {str(e)}")
