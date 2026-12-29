from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Index
from .database import Base

class LogEvent(Base):
    __tablename__ = "log_events"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=True, index=True)
    level = Column(String(20), nullable=False, index=True)
    service = Column(String(100), nullable=True, index=True)
    message = Column(Text, nullable=False)
    source_file = Column(String(255), nullable=False)
    fingerprint = Column(String(64), nullable=False, index=True)
    is_resolved = Column(Boolean, nullable=False, default=False, index=True)
    resolution_note = Column(Text, nullable=True)

Index("ix_log_events_level_timestamp", LogEvent.level, LogEvent.timestamp)
