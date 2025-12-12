"""Statistics and analytics endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from backend.database.connection import get_db
from backend.database.models import RequestLog, BlockedIP, AttackPattern

router = APIRouter(prefix="/api/stats", tags=["statistics"])


@router.get("/requests")
async def get_request_stats(
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """Get request statistics for the specified time period."""
    now = datetime.utcnow()
    start_time = now - timedelta(hours=hours)
    
    # Total requests
    total_requests = db.query(func.count(RequestLog.id)).filter(
        RequestLog.timestamp >= start_time
    ).scalar() or 0
    
    # Requests by status code
    status_breakdown = db.query(
        RequestLog.status_code,
        func.count(RequestLog.id).label('count')
    ).filter(
        RequestLog.timestamp >= start_time
    ).group_by(RequestLog.status_code).all()
    
    # Requests by endpoint
    endpoint_breakdown = db.query(
        RequestLog.endpoint,
        func.count(RequestLog.id).label('count')
    ).filter(
        RequestLog.timestamp >= start_time
    ).group_by(RequestLog.endpoint).order_by(desc('count')).limit(10).all()
    
    # Average response time
    avg_response_time = db.query(
        func.avg(RequestLog.response_time_ms)
    ).filter(
        RequestLog.timestamp >= start_time,
        RequestLog.response_time_ms.isnot(None)
    ).scalar() or 0
    
    return {
        "period_hours": hours,
        "total_requests": total_requests,
        "average_response_time_ms": round(float(avg_response_time), 2),
        "status_breakdown": [
            {"status_code": code, "count": count}
            for code, count in status_breakdown
        ],
        "top_endpoints": [
            {"endpoint": endpoint, "count": count}
            for endpoint, count in endpoint_breakdown
        ]
    }


@router.get("/attacks")
async def get_attack_stats(
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """Get attack statistics."""
    now = datetime.utcnow()
    start_time = now - timedelta(hours=hours)
    
    # Total attacks detected
    total_attacks = db.query(func.count(AttackPattern.id)).filter(
        AttackPattern.detected_at >= start_time
    ).scalar() or 0
    
    # Attacks by type
    attacks_by_type = db.query(
        AttackPattern.pattern_type,
        func.count(AttackPattern.id).label('count')
    ).filter(
        AttackPattern.detected_at >= start_time
    ).group_by(AttackPattern.pattern_type).all()
    
    # Attacks by severity
    attacks_by_severity = db.query(
        AttackPattern.severity,
        func.count(AttackPattern.id).label('count')
    ).filter(
        AttackPattern.detected_at >= start_time
    ).group_by(AttackPattern.severity).all()
    
    # Top attacking IPs
    top_attackers = db.query(
        AttackPattern.ip_address,
        func.count(AttackPattern.id).label('attack_count'),
        func.sum(AttackPattern.request_count).label('total_requests')
    ).filter(
        AttackPattern.detected_at >= start_time
    ).group_by(AttackPattern.ip_address).order_by(desc('attack_count')).limit(10).all()
    
    return {
        "period_hours": hours,
        "total_attacks": total_attacks,
        "attacks_by_type": [
            {"type": pattern_type, "count": count}
            for pattern_type, count in attacks_by_type
        ],
        "attacks_by_severity": [
            {"severity": severity, "count": count}
            for severity, count in attacks_by_severity
        ],
        "top_attackers": [
            {
                "ip": ip,
                "attack_count": attack_count,
                "total_requests": total_requests
            }
            for ip, attack_count, total_requests in top_attackers
        ]
    }


@router.get("/blocked-ips")
async def get_blocked_ips(
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get list of blocked IP addresses."""
    query = db.query(BlockedIP)
    
    if active_only:
        query = query.filter(BlockedIP.is_active == True)
    
    blocked_ips = query.order_by(desc(BlockedIP.blocked_at)).all()
    
    return {
        "count": len(blocked_ips),
        "blocked_ips": [
            {
                "ip": ip.ip_address,
                "blocked_at": ip.blocked_at.isoformat(),
                "unblock_at": ip.unblock_at.isoformat(),
                "reason": ip.reason,
                "request_count": ip.request_count,
                "is_active": ip.is_active
            }
            for ip in blocked_ips
        ]
    }



