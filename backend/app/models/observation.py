from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Observation(Base):
    __tablename__ = "observations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)

    # Observation details
    type = Column(String(50), nullable=False)  # task, issue, action_item, safety_concern
    category = Column(String(100))  # quality, safety, progress, etc.

    location = Column(String(500))  # "Grid B4, Bathroom 3"
    description = Column(Text, nullable=False)

    # Metadata
    severity = Column(String(50))  # critical, high, medium, low
    status = Column(String(50), default="open")  # open, in_progress, resolved, closed

    # Assignment
    assigned_to = Column(String(255))  # Person or trade name
    due_date = Column(DateTime(timezone=True))

    # Geolocation
    latitude = Column(Float)
    longitude = Column(Float)
    address = Column(String(500))  # Geocoded address

    # Source data
    timestamp = Column(DateTime(timezone=True), nullable=False)
    video_timestamp_seconds = Column(Float)  # Position in video
    transcript_text = Column(Text)  # Original voice note text
    confidence_score = Column(Float)  # 0.0 - 1.0 NLP extraction confidence

    # Processing
    requires_review = Column(Boolean, default=False)
    reviewed_at = Column(DateTime(timezone=True))
    reviewed_by_user_id = Column(Integer, ForeignKey("users.id"))

    # Additional data
    metadata = Column(JSON)  # Flexible field for extra data

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="observations")
    device = relationship("Device")
    media = relationship("Media", back_populates="observation")
