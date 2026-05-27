from sqlalchemy import (Column, Integer, String, Enum, TIMESTAMP,
                           Text, JSON, func, Index)
from backend.models import Base


class Alert(Base):
    __tablename__ = 'alerts'

    id = Column(Integer, primary_key=True, autoincrement=True)
    ioc_type = Column(Enum('ipv4', 'domain', 'url', 'hash_md5', 'hash_sha1',
                      'hash_sha256', 'email'), default='ipv4', nullable=False)
    ioc_value = Column(String(512), nullable=False)
    event_type = Column(String(128), nullable=False)
    risk_level = Column(Enum('低危', '中危', '高危', '严重'), default='中危')
    threat_score = Column(Integer, default=50)
    source = Column(String(64), nullable=False)
    source_reliability = Column(Enum('A', 'B', 'C', 'D', 'E', 'F'), default='D')
    status = Column(Enum('待处理', '已处置', '误报', '已过期'), default='待处理')
    description = Column(Text)
    tags = Column(JSON)
    stix_id = Column(String(128))
    attack_pattern_id = Column(Integer)
    raw_data = Column(JSON)
    first_seen = Column(TIMESTAMP)
    last_seen = Column(TIMESTAMP)
    source_count = Column(Integer, default=1)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(),
                        onupdate=func.current_timestamp())

    __table_args__ = (
        Index('uk_ioc', 'ioc_type', 'ioc_value', unique=True),
        Index('idx_status', 'status'),
        Index('idx_risk_level', 'risk_level'),
        Index('idx_threat_score', 'threat_score'),
        Index('idx_created_at', 'created_at'),
    )
