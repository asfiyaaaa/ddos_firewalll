"""Real-time monitoring endpoints."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from typing import List
import json
import asyncio
from backend.database.connection import get_db
from backend.database.models import RequestLog, BlockedIP, AttackPattern
from backend.config import settings

router = APIRouter(prefix="/api/monitoring", tags=["monitoring"])


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.remove(websocket)
    
    async def broadcast(self, data: dict):
        """Broadcast data to all connected clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(data)
            except:
                disconnected.append(connection)
        
        for conn in disconnected:
            self.active_connections.remove(conn)


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time monitoring."""
    await manager.connect(websocket)
    try:
        while True:
            # Send real-time stats every 2 seconds
            stats = await get_realtime_stats()
            await websocket.send_json(stats)
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        manager.disconnect(websocket)


async def get_realtime_stats() -> dict:
    """Get real-time statistics."""
    db = next(get_db())
    try:
        now = datetime.utcnow()
        last_minute = now - timedelta(minutes=1)
        last_hour = now - timedelta(hours=1)
        
        # Total requests in last minute
        requests_last_min = db.query(func.count(RequestLog.id)).filter(
            RequestLog.timestamp >= last_minute
        ).scalar() or 0
        
        # Blocked requests in last minute
        blocked_last_min = db.query(func.count(RequestLog.id)).filter(
            RequestLog.timestamp >= last_minute,
            RequestLog.is_blocked == True
        ).scalar() or 0
        
        # Active blocked IPs
        active_blocks = db.query(func.count(BlockedIP.id)).filter(
            BlockedIP.is_active == True
        ).scalar() or 0
        
        # Recent attack patterns
        recent_attacks = db.query(func.count(AttackPattern.id)).filter(
            AttackPattern.detected_at >= last_hour
        ).scalar() or 0
        
        # Top attacking IPs
        top_attackers = db.query(
            RequestLog.ip_address,
            func.count(RequestLog.id).label('count')
        ).filter(
            RequestLog.timestamp >= last_hour,
            RequestLog.is_blocked == True
        ).group_by(RequestLog.ip_address).order_by(desc('count')).limit(5).all()
        
        return {
            "timestamp": now.isoformat(),
            "requests_last_minute": requests_last_min,
            "blocked_last_minute": blocked_last_min,
            "active_blocked_ips": active_blocks,
            "recent_attacks": recent_attacks,
            "top_attackers": [
                {"ip": ip, "count": count} 
                for ip, count in top_attackers
            ]
        }
    finally:
        db.close()


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get current monitoring statistics."""
    now = datetime.utcnow()
    last_hour = now - timedelta(hours=1)
    last_24h = now - timedelta(hours=24)
    
    # Request statistics
    total_requests_24h = db.query(func.count(RequestLog.id)).filter(
        RequestLog.timestamp >= last_24h
    ).scalar() or 0
    
    blocked_requests_24h = db.query(func.count(RequestLog.id)).filter(
        RequestLog.timestamp >= last_24h,
        RequestLog.is_blocked == True
    ).scalar() or 0
    
    # Active blocked IPs
    active_blocks = db.query(BlockedIP).filter(
        BlockedIP.is_active == True
    ).all()
    
    # Recent attacks
    recent_attacks = db.query(AttackPattern).filter(
        AttackPattern.detected_at >= last_hour
    ).order_by(desc(AttackPattern.detected_at)).limit(10).all()
    
    return {
        "total_requests_24h": total_requests_24h,
        "blocked_requests_24h": blocked_requests_24h,
        "block_rate": round((blocked_requests_24h / total_requests_24h * 100) if total_requests_24h > 0 else 0, 2),
        "active_blocked_ips": len(active_blocks),
        "blocked_ips": [
            {
                "ip": ip.ip_address,
                "blocked_at": ip.blocked_at.isoformat(),
                "unblock_at": ip.unblock_at.isoformat(),
                "reason": ip.reason,
                "request_count": ip.request_count
            }
            for ip in active_blocks
        ],
        "recent_attacks": [
            {
                "ip": attack.ip_address,
                "pattern_type": attack.pattern_type,
                "request_count": attack.request_count,
                "severity": attack.severity,
                "detected_at": attack.detected_at.isoformat()
            }
            for attack in recent_attacks
        ]
    }

