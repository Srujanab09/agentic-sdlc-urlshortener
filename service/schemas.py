from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List
import datetime

class URLShortenRequest(BaseModel):
    url: HttpUrl
    custom_alias: Optional[str] = Field(None, min_length=4, max_length=16, pattern=r"^[a-zA-Z0-9_-]+$")
    ttl_days: Optional[int] = Field(None, ge=1, le=365)

class URLShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime.datetime
    expires_at: Optional[datetime.datetime]

class AnalyticsSummary(BaseModel):
    short_code: str
    total_clicks: int
    created_at: datetime.datetime
    expires_at: Optional[datetime.datetime]
    top_countries: List[dict]
    recent_referrers: List[str]