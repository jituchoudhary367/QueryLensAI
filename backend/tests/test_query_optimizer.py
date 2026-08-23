from backend.ai.text_to_sql.query_optimizer import QueryOptimizer

def test_query_optimizer_replaces_select_star():
    schema = [{"name": "users", "columns": [{"name": "id"}, {"name": "name"}, {"name": "email"}]}]
    optimizer = QueryOptimizer(schema=schema)
    
    # 1. Test SELECT * replacement
    sql = "SELECT * FROM users;"
    optimized = optimizer.optimize(sql)
    
    assert "SELECT id, name, email FROM" in optimized
    assert "LIMIT 100" in optimized

def test_query_optimizer_injects_limit():
    optimizer = QueryOptimizer(schema=[])
    
    # 2. Test missing LIMIT
    sql = "SELECT id FROM users ORDER BY created_at DESC"
    optimized = optimizer.optimize(sql)
    
    assert "LIMIT 100" in optimized
    
    # 3. Test existing LIMIT (should not inject)
    sql_with_limit = "SELECT id FROM users LIMIT 10"
    optimized_limit = optimizer.optimize(sql_with_limit)
    
    # Simple regex optimizer might append it if it doesn't parse well, but our regex \bLIMIT\b should catch it
    assert optimized_limit.endswith("LIMIT 10")
