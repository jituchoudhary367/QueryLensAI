from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from ..database import Base
from ...core.security import encrypt_credential, decrypt_credential

class Connection(Base):
    __tablename__ = "connections"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    engine = Column(String, nullable=False)  # postgres, mysql, sqlserver, sqlite
    host = Column(String, nullable=True)
    port = Column(Integer, nullable=True)
    database = Column(String, nullable=False)
    schema_status = Column(String, default="active", nullable=False)
    username = Column(String, nullable=True)
    _password = Column("password", String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    @property
    def password(self) -> str:
        return decrypt_credential(self._password) if self._password else None

    @password.setter
    def password(self, plain_password: str):
        self._password = encrypt_credential(plain_password) if plain_password else None
