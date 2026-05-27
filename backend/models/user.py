from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, func
from backend.models import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum('admin', 'analyst', 'viewer'), default='analyst')
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
