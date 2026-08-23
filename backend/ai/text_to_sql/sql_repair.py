from .sql_generator import SQLGenerator
from .sql_validator import SQLValidator
from ...core.exceptions import PolicyViolationError

class SQLRepairLoop:
    def __init__(self, db_engine: str, db=None, connection_id=None):
        self.generator = SQLGenerator(dialect=db_engine)
        self.validator = SQLValidator(db_engine, db=db, connection_id=connection_id)
        self.db_engine = db_engine
        self.max_attempts = 2

    def generate_and_validate(self, question: str, schema: list, previous_question: str = None, previous_sql: str = None, business_context: list = None) -> str:
        """
        Attempts to generate and validate SQL. If it fails, feeds the error back to the LLM.
        """
        last_error = None
        
        for attempt in range(self.max_attempts):
            try:
                # 1. Generate
                raw_sql = self.generator.generate_sql(
                    question=question, 
                    schema_context=schema,
                    previous_question=previous_question,
                    previous_sql=previous_sql,
                    business_context=business_context,
                    error_feedback=last_error
                )
                
                # 2. Validate
                safe_sql = self.validator.validate_and_format(raw_sql)
                
                return safe_sql
            except PolicyViolationError as e:
                # Policy violations shouldn't necessarily be retried (e.g. user asked to DELETE)
                raise e
            except Exception as e:
                last_error = str(e)
                
        raise RuntimeError(f"Failed to generate valid SQL after {self.max_attempts} attempts. Last error: {last_error}")
