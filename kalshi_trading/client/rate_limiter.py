"""
Rate limiter using token bucket algorithm.

Prevents exceeding Kalshi API rate limits with proactive throttling.
"""

import asyncio
import time
from typing import Optional


class RateLimiter:
    """Token bucket rate limiter for API requests."""

    def __init__(self, requests_per_second: float = 10.0, burst_size: Optional[int] = None):
        """
        Initialize rate limiter.

        Args:
            requests_per_second: Maximum sustained request rate
            burst_size: Maximum burst of requests (default: 2x rate)
        """
        self.rate = requests_per_second
        self.burst_size = burst_size or int(requests_per_second * 2)
        self.tokens = float(self.burst_size)
        self.last_update = time.time()
        self.lock = asyncio.Lock()

    async def acquire(self, tokens: int = 1):
        """
        Acquire tokens, waiting if necessary.

        Args:
            tokens: Number of tokens to acquire (default: 1)
        """
        async with self.lock:
            while True:
                # Refill tokens based on elapsed time
                now = time.time()
                elapsed = now - self.last_update
                self.tokens = min(
                    self.burst_size,
                    self.tokens + elapsed * self.rate
                )
                self.last_update = now

                # If enough tokens available, consume and return
                if self.tokens >= tokens:
                    self.tokens -= tokens
                    return

                # Calculate wait time for next token
                wait_time = (tokens - self.tokens) / self.rate
                await asyncio.sleep(wait_time)

    def update_from_headers(self, headers: dict):
        """
        Update rate limit state from API response headers.

        Args:
            headers: HTTP response headers containing rate limit info
        """
        # Example headers from API:
        # X-RateLimit-Limit: 10
        # X-RateLimit-Remaining: 8
        # X-RateLimit-Reset: 1609459200

        if 'X-RateLimit-Remaining' in headers:
            try:
                remaining = int(headers['X-RateLimit-Remaining'])
                # Adjust our token count to match API's view
                self.tokens = min(self.tokens, float(remaining))
            except (ValueError, TypeError):
                pass

        if 'X-RateLimit-Reset' in headers:
            try:
                reset_time = int(headers['X-RateLimit-Reset'])
                now = time.time()
                if reset_time > now:
                    # Ensure we'll have tokens available by reset time
                    time_to_reset = reset_time - now
                    if self.tokens <= 0:
                        self.last_update = now - (self.burst_size / self.rate)
            except (ValueError, TypeError):
                pass

    def get_available_tokens(self) -> float:
        """Get currently available tokens without acquiring."""
        now = time.time()
        elapsed = now - self.last_update
        available = min(
            self.burst_size,
            self.tokens + elapsed * self.rate
        )
        return available

    def reset(self):
        """Reset rate limiter to full burst capacity."""
        self.tokens = float(self.burst_size)
        self.last_update = time.time()
