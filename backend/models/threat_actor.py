from sqlalchemy import Column, Integer, String, Enum, TEXT, JSON, TIMESTAMP, Date, func
from backend.models import Base


class ThreatActor(Base):
    __tablename__ = 'threat_actors'

    id = Column(Integer, primary_key=True, autoincrement=True)
    stix_id = Column(String(128), unique=True)
    name = Column(String(128), unique=True, nullable=False)
    aliases = Column(JSON)
    description = Column(TEXT)
    sophistication_level = Column(
        Enum('none', 'minimal', 'intermediate', 'advanced', 'expert',
             'innovator', 'strategic'), default='intermediate')
    motivation = Column(Enum('financial', 'political', 'espionage',
                        'destruction', 'notoriety', 'ideological', 'unknown'),
                        default='unknown')
    first_seen = Column(Date)
    last_seen = Column(Date)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
