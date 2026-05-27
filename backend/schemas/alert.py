from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class AlertBase(BaseModel):
    ioc_type: str
    ioc_value: str
    event_type: str
    risk_level: str = "中危"
    threat_score: int = 50
    source: str
    description: Optional[str] = None
    tags: Optional[List[str]] = None


class AlertResponse(BaseModel):
    id: int
    ioc_type: str
    ioc_value: str
    event_type: str
    risk_level: str
    threat_score: int
    source: str
    source_reliability: Optional[str] = None
    status: str
    description: Optional[str] = None
    tags: Optional[list] = None
    stix_id: Optional[str] = None
    attack_pattern_id: Optional[int] = None
    source_count: int
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AlertListResponse(BaseModel):
    success: bool
    data: List[AlertResponse]
    total: int
    page: int
    page_size: int


class AlertFilter(BaseModel):
    status: Optional[str] = None
    risk_level: Optional[str] = None
    ioc_type: Optional[str] = None
    source: Optional[str] = None
    keyword: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
