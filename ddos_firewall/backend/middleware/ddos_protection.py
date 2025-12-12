"""DDoS protection middleware."""
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.utils.rate_limiter import rate_limiter
from backend.database.connection import get_db
from backend.database.models import RequestLog, BlockedIP, AttackPattern
from backend.config import settings
import time


class DDoSProtectionMiddleware(BaseHTTPMiddleware):
    """Middleware to detect and prevent DDoS attacks."""
    
    async def dispatch(self, request: Request, call_next):
        """Process request through DDoS protection."""
        start_time = time.time()
        ip_address = self._get_client_ip(request)
        
        # Check rate limits
        is_allowed, reason = rate_limiter.check_rate_limit(ip_address)
        
        if not is_allowed:
            # Log blocked request
            self._log_request(request, ip_address, start_time, blocked=True)
            
            # Record attack pattern
            self._record_attack_pattern(ip_address, reason)
            
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Too Many Requests",
                    "message": reason,
                    "ip": ip_address
                }
            )
        
        # Process request
        try:
            response = await call_next(request)
            response_time = int((time.time() - start_time) * 1000)
            
            # Log successful request
            self._log_request(
                request, 
                ip_address, 
                start_time, 
                blocked=False,
                status_code=response.status_code,
                response_time=response_time
            )
            
            return response
        except Exception as e:
            response_time = int((time.time() - start_time) * 1000)
            self._log_request(
                request,
                ip_address,
                start_time,
                blocked=False,
                status_code=500,
                response_time=response_time
            )
            raise
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP address from request."""
        # Check for forwarded IP (if behind proxy)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    def _log_request(
        self,
        request: Request,
        ip_address: str,
        start_time: float,
        blocked: bool,
        status_code: int = 429,
        response_time: int = 0
    ):
        """Log request to database."""
        try:
            db = next(get_db())
            log_entry = RequestLog(
                ip_address=ip_address,
                endpoint=str(request.url.path),
                method=request.method,
                user_agent=request.headers.get("User-Agent", ""),
                status_code=status_code,
                response_time_ms=response_time,
                is_blocked=blocked,
                timestamp=datetime.utcnow()
            )
            db.add(log_entry)
            db.commit()
        except Exception:
            # Silently fail if database logging fails
            pass
        finally:
            db.close()
    
    def _record_attack_pattern(self, ip_address: str, reason: str):
        """Record detected attack pattern."""
        try:
            db = next(get_db())
            request_count = rate_limiter.get_request_count(ip_address)
            
            pattern = AttackPattern(
                ip_address=ip_address,
                pattern_type="rate_limit" if "Rate limit" in reason else "suspicious_pattern",
                request_count=request_count,
                time_window_seconds=settings.WINDOW_SIZE_SECONDS,
                detected_at=datetime.utcnow(),
                severity="high" if request_count > settings.MAX_REQUESTS_PER_MINUTE else "medium"
            )
            db.add(pattern)
            
            # Update or create blocked IP record
            blocked_ip = db.query(BlockedIP).filter(
                BlockedIP.ip_address == ip_address,
                BlockedIP.is_active == True
            ).first()
            
            if not blocked_ip:
                unblock_at = datetime.utcnow() + timedelta(minutes=settings.BLOCK_DURATION_MINUTES)
                blocked_ip = BlockedIP(
                    ip_address=ip_address,
                    unblock_at=unblock_at,
                    reason=reason,
                    request_count=request_count,
                    is_active=True
                )
                db.add(blocked_ip)
            else:
                blocked_ip.request_count += request_count
                blocked_ip.unblock_at = datetime.utcnow() + timedelta(minutes=settings.BLOCK_DURATION_MINUTES)
            
            db.commit()
        except Exception:
            pass
        finally:
            db.close()

