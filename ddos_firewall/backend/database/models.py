"""Database models for DDoS Firewall."""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Index
from sqlalchemy.sql import func
from backend.database.connection import Base


class RequestLog(Base):
    """Model for storing request logs."""
    __tablename__ = "request_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(45), nullable=False, index=True)
    endpoint = Column(String(255), nullable=False)
    method = Column(String(10), nullable=False)
    user_agent = Column(String(500))
    status_code = Column(Integer, default=200)
    response_time_ms = Column(Integer)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    is_blocked = Column(Boolean, default=False)
    
    __table_args__ = (
        Index('idx_ip_timestamp', 'ip_address', 'timestamp'),
    )


class BlockedIP(Base):
    """Model for storing blocked IP addresses."""
    __tablename__ = "blocked_ips"
    
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(45), nullable=False, unique=True, index=True)
    blocked_at = Column(DateTime(timezone=True), server_default=func.now())
    unblock_at = Column(DateTime(timezone=True), nullable=False, index=True)
    reason = Column(String(255))
    request_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True, index=True)


class AttackPattern(Base):
    """Model for storing detected attack patterns."""
    __tablename__ = "attack_patterns"
    
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(45), nullable=False, index=True)
    pattern_type = Column(String(50), nullable=False)  # e.g., 'rate_limit', 'suspicious_pattern'
    request_count = Column(Integer, nullable=False)
    time_window_seconds = Column(Integer, nullable=False)
    detected_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    severity = Column(String(20), default='medium')  # low, medium, high, critical

