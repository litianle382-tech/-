from sqlalchemy import Column, Integer, String, Enum, TEXT, JSON, TIMESTAMP, func
from backend.models import Base


class IntelSource(Base):
    __tablename__ = 'intel_sources'

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_name = Column(String(64), unique=True, nullable=False)
    display_name = Column(String(128))
    source_type = Column(String(32))
    url = Column(String(512))
    last_crawl = Column(TIMESTAMP)
    ioc_count = Column(Integer, default=0)
    status = Column(Enum('active', 'error', 'disabled'), default='active')
    api_key = Column(String(255))
    config = Column(JSON)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())


class CrawlLog(Base):
    __tablename__ = 'crawl_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_name = Column(String(64), nullable=False)
    start_time = Column(TIMESTAMP, server_default=func.current_timestamp())
    end_time = Column(TIMESTAMP)
    iocs_fetched = Column(Integer, default=0)
    iocs_new = Column(Integer, default=0)
    iocs_duplicate = Column(Integer, default=0)
    status = Column(Enum('running', 'success', 'failed'), default='running')
    error_message = Column(TEXT)


class AuditLog(Base):
    __tablename__ = 'audit_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String(50))
    action = Column(String(64), nullable=False)
    target = Column(String(255))
    detail = Column(JSON)
    ip_address = Column(String(45))
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
