from sqlalchemy import Column, Integer, String, TEXT, JSON, TIMESTAMP, func
from backend.models import Base


class AttackPattern(Base):
    __tablename__ = 'attack_patterns'

    id = Column(Integer, primary_key=True, autoincrement=True)
    technique_id = Column(String(16), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    tactic = Column(String(64), nullable=False)
    description = Column(TEXT)
    detection_hints = Column(TEXT)
    platforms = Column(JSON)
    data_sources = Column(JSON)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
