from fastapi import HTTPException, status

class QueryLensException(Exception):
    """Base exception for QueryLens AI."""
    pass

class ConnectionError(QueryLensException):
    """Raised when a database connection fails."""
    pass

class PolicyViolationError(QueryLensException):
    """Raised when a query violates security policies (e.g., contains DML/DDL)."""
    pass

class SQLExecutionError(QueryLensException):
    """Raised when SQL execution fails on the target database."""
    pass

def handle_api_exception(e: Exception) -> HTTPException:
    if isinstance(e, PolicyViolationError):
        return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    elif isinstance(e, ConnectionError):
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    elif isinstance(e, SQLExecutionError):
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    else:
        # Fallback for unexpected errors
        return HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
