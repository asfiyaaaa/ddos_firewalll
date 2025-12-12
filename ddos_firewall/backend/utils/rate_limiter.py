"""Rate limiting utilities for DDoS protection."""
from datetime import datetime, timedelta
from typing import Dict, Tuple
from collections import defaultdict
from backend.config import settings


class RateLimiter:
    """In-memory rate limiter for tracking request rates."""
    
    def __init__(self):
        self.request_counts: Dict[str, list] = defaultdict(list)
        self.blocked_ips: Dict[str, datetime] = {}
    
    def check_rate_limit(self, ip_address: str) -> Tuple[bool, str]:
        """
        Check if IP address exceeds rate limits.
        
        Returns:
            Tuple of (is_allowed, reason)
        """
        now = datetime.utcnow()
        
        # Check if IP is currently blocked
        if ip_address in self.blocked_ips:
            unblock_time = self.blocked_ips[ip_address]
            if now < unblock_time:
                remaining = (unblock_time - now).total_seconds()
                return False, f"IP blocked. Unblocks in {int(remaining)} seconds"
            else:
                # Unblock expired
                del self.blocked_ips[ip_address]
        
        # Clean old entries
        cutoff_time = now - timedelta(seconds=settings.WINDOW_SIZE_SECONDS)
        self.request_counts[ip_address] = [
            ts for ts in self.request_counts[ip_address] if ts > cutoff_time
        ]
        
        # Check per-minute limit
        recent_requests = len(self.request_counts[ip_address])
        
        if recent_requests >= settings.MAX_REQUESTS_PER_MINUTE:
            # Block the IP
            block_until = now + timedelta(minutes=settings.BLOCK_DURATION_MINUTES)
            self.blocked_ips[ip_address] = block_until
            self.request_counts[ip_address].clear()
            return False, f"Rate limit exceeded. Blocked for {settings.BLOCK_DURATION_MINUTES} minutes"
        
        # Record this request
        self.request_counts[ip_address].append(now)
        return True, "OK"
    
    def get_request_count(self, ip_address: str) -> int:
        """Get current request count for an IP address."""
        now = datetime.utcnow()
        cutoff_time = now - timedelta(seconds=settings.WINDOW_SIZE_SECONDS)
        self.request_counts[ip_address] = [
            ts for ts in self.request_counts[ip_address] if ts > cutoff_time
        ]
        return len(self.request_counts[ip_address])
    
    def is_blocked(self, ip_address: str) -> bool:
        """Check if IP is currently blocked."""
        if ip_address not in self.blocked_ips:
            return False
        
        now = datetime.utcnow()
        if now >= self.blocked_ips[ip_address]:
            del self.blocked_ips[ip_address]
            return False
        
        return True


# Global rate limiter instance
rate_limiter = RateLimiter()

