from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint
from ..database import Base

class Permission(Base):
    """
    Stores query permissions per connection.
    If column_name is None, it's a table-level permission.
    """
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)
    connection_id = Column(Integer, ForeignKey("connections.id", ondelete="CASCADE"), nullable=False)
    table_name = Column(String, nullable=False)
    column_name = Column(String, nullable=True) # nullable for table-level
    is_queryable = Column(Boolean, default=True)

    __table_args__ = (
        UniqueConstraint('connection_id', 'table_name', 'column_name', name='uq_permission_target'),
    )
