from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, DateTime, Boolean, Index, ForeignKey, Text
from sqlalchemy.orm import relationship
from service.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ShortenedURL(Base):
    __tablename__ = "shortened_urls"

    id = Column(Integer, primary_key=True, autoincrement=True)
    short_code = Column(String(16), unique=True, nullable=False, index=True)
    original_url = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    click_count = Column(Integer, default=0, nullable=False)

    clicks = relationship("ClickAnalytics", back_populates="url", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_shortened_urls_code_active", "short_code", "is_active"),
    )


class ClickAnalytics(Base):
    __tablename__ = "click_analytics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    url_id = Column(Integer, ForeignKey("shortened_urls.id", ondelete="CASCADE"), nullable=False, index=True)
    clicked_at = Column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)
    ip_address = Column(String(45), nullable=True)
    country = Column(String(3), default="ZZ", nullable=False)
    user_agent = Column(String(512), nullable=True)
    referrer = Column(String(512), nullable=True)

    url = relationship("ShortenedURL", back_populates="clicks")