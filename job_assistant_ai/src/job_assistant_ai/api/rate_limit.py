"""
Rate Limiting Middleware

Implements token bucket rate limiting for API endpoints.
Different limits for different endpoint types:
- Job Analysis: 10 requests/minute
- Application Generation: 5 requests/hour
"""

import time
import logging
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware


logger = logging.getLogger(__name__)


class TokenBucket:
    """
    Token bucket algorithm for rate limiting
    
    Tokens are added to the bucket at a constant rate.
    Each request consumes one token. If no tokens available, request is rejected.
    """
    
    def __init__(self, capacity: int, refill_rate: float):
        """
        Args:
            capacity: Maximum tokens in bucket
            refill_rate: Tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = capacity
        self.last_refill = time.time()
    
    def consume(self, tokens: int = 1) -> bool:
        """
        Try to consume tokens from bucket
        
        Returns:
            True if tokens available and consumed, False otherwise
        """
        self._refill()
        
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False
    
    def _refill(self):
        """Refill tokens based on time elapsed"""
        now = time.time()
        time_passed = now - self.last_refill
        tokens_to_add = time_passed * self.refill_rate
        
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill = now
    
    def get_wait_time(self) -> float:
        """Get time to wait until next token available"""
        self._refill()
        if self.tokens >= 1:
            return 0.0
        tokens_needed = 1 - self.tokens
        return tokens_needed / self.refill_rate


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware using token bucket algorithm
    
    Limits by client IP address with different rates for different endpoints.
    """
    
    def __init__(self, app):
        super().__init__(app)
        
        # Store buckets per client IP and endpoint
        # Format: {client_ip: {endpoint: TokenBucket}}
        self.buckets: Dict[str, Dict[str, TokenBucket]] = defaultdict(dict)
        
        # Rate limit configurations
        # Format: {endpoint_pattern: (capacity, refill_rate_per_second)}
        self.limits = {
            "/api/v1/analyze-job": (10, 10/60),  # 10 requests per minute
            "/api/v1/generate-application": (5, 5/3600),  # 5 requests per hour
        }
        
        logger.info("Rate limiting middleware initialized")
        logger.info("  - /api/v1/analyze-job: 10 requests/minute")
        logger.info("  - /api/v1/generate-application: 5 requests/hour")
    
    def _get_bucket(self, client_ip: str, endpoint: str) -> TokenBucket:
        """Get or create token bucket for client and endpoint"""
        if endpoint not in self.buckets[client_ip]:
            capacity, refill_rate = self.limits.get(endpoint, (100, 1.0))  # Default: 100/sec
            self.buckets[client_ip][endpoint] = TokenBucket(capacity, refill_rate)
        
        return self.buckets[client_ip][endpoint]
    
    def _get_client_identifier(self, request: Request) -> str:
        """
        Get unique identifier for client
        
        Uses X-Forwarded-For if behind proxy, otherwise client IP
        """
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            # X-Forwarded-For can be a comma-separated list
            return forwarded.split(",")[0].strip()
        
        if request.client:
            return request.client.host
        
        return "unknown"
    
    async def dispatch(self, request: Request, call_next):
        """Process request with rate limiting"""
        
        # Skip rate limiting for health check and docs
        if request.url.path in ["/", "/health", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
        
        # Check if this endpoint has rate limiting
        endpoint = request.url.path
        if endpoint not in self.limits:
            return await call_next(request)
        
        # Get client identifier
        client_ip = self._get_client_identifier(request)
        
        # Get token bucket for this client and endpoint
        bucket = self._get_bucket(client_ip, endpoint)
        
        # Try to consume token
        if not bucket.consume():
            wait_time = bucket.get_wait_time()
            
            logger.warning(
                f"Rate limit exceeded for {client_ip} on {endpoint} - "
                f"Wait time: {wait_time:.1f}s"
            )
            
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "error": "Rate limit exceeded",
                    "message": f"Too many requests. Please wait {wait_time:.1f} seconds.",
                    "retry_after": int(wait_time) + 1,
                    "endpoint": endpoint,
                    "limit": f"{self.limits[endpoint][0]} requests per "
                             f"{'minute' if endpoint == '/api/v1/analyze-job' else 'hour'}"
                },
                headers={"Retry-After": str(int(wait_time) + 1)}
            )
        
        # Token consumed successfully, proceed with request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(self.limits[endpoint][0])
        response.headers["X-RateLimit-Remaining"] = str(int(bucket.tokens))
        
        return response
    
    def cleanup_old_buckets(self, max_age: int = 3600):
        """
        Cleanup old buckets to prevent memory leak
        
        Args:
            max_age: Maximum age in seconds before bucket is removed
        """
        now = time.time()
        clients_to_remove = []
        
        for client_ip, endpoints in self.buckets.items():
            endpoints_to_remove = []
            
            for endpoint, bucket in endpoints.items():
                if now - bucket.last_refill > max_age:
                    endpoints_to_remove.append(endpoint)
            
            for endpoint in endpoints_to_remove:
                del endpoints[endpoint]
            
            if not endpoints:
                clients_to_remove.append(client_ip)
        
        for client_ip in clients_to_remove:
            del self.buckets[client_ip]
        
        if clients_to_remove:
            logger.info(f"Cleaned up {len(clients_to_remove)} old rate limit buckets")
