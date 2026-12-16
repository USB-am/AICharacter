from fastapi import HTTPException, status


class RateLimiter:
    def __init__(self, daily_limit: int = 500000, monthly_limit: int = 5000000):
        self.daily_limit = daily_limit
        self.monthly_limit = monthly_limit

    def check(self, requested_tokens: int, daily_used: int = 0, monthly_used: int = 0):
        if daily_used + requested_tokens > self.daily_limit:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Daily token limit exceeded")
        if monthly_used + requested_tokens > self.monthly_limit:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Monthly token limit exceeded")
