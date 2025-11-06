from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Media(Base):
    __tablename__ = "media"

    id = Column(Integer, primary_key=True, index=True)
    observation_id = Column(Integer, ForeignKey("observations.id"))

    # File details
    media_type = Column(String(50), nullable=False)  # photo, video, audio
    file_path = Column(String(1000), nullable=False)  # S3 path or URL
    file_size_bytes = Column(Integer)
    mime_type = Column(String(100))

    # Video-specific
    duration_seconds = Column(Float)
    resolution = Column(String(50))  # "1920x1080"

    # Photo-specific
    width = Column(Integer)
    height = Column(Integer)

    # Metadata
    thumbnail_path = Column(String(1000))

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    observation = relationship("Observation", back_populates="media")
