"""Модели базы данных."""
from sqlalchemy import Column, Integer, BigInteger, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Video(Base):
    """Модель итоговой статистики по видео."""
    __tablename__ = "videos"

    id = Column(String, primary_key=True)
    creator_id = Column(String, nullable=False, index=True)
    video_created_at = Column(DateTime, nullable=False, index=True)
    views_count = Column(BigInteger, nullable=False, default=0)
    likes_count = Column(BigInteger, nullable=False, default=0)
    comments_count = Column(BigInteger, nullable=False, default=0)
    reports_count = Column(BigInteger, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Связь с снапшотами
    snapshots = relationship("VideoSnapshot", back_populates="video", cascade="all, delete-orphan")


class VideoSnapshot(Base):
    """Модель почасовых снапшотов статистики по видео."""
    __tablename__ = "video_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(String, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    views_count = Column(BigInteger, nullable=False, default=0)
    likes_count = Column(BigInteger, nullable=False, default=0)
    comments_count = Column(BigInteger, nullable=False, default=0)
    reports_count = Column(BigInteger, nullable=False, default=0)
    delta_views_count = Column(BigInteger, nullable=False, default=0)
    delta_likes_count = Column(BigInteger, nullable=False, default=0)
    delta_comments_count = Column(BigInteger, nullable=False, default=0)
    delta_reports_count = Column(BigInteger, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, index=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Связь с видео
    video = relationship("Video", back_populates="snapshots")
