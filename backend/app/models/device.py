from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

    # Device identification
    serial_number = Column(String(100), unique=True, nullable=False, index=True)
    model = Column(String(100), default="BOBLOV M5")

    # Assignment
    assigned_to_user_id = Column(Integer, ForeignKey("users.id"))
    assigned_to_project_id = Column(Integer, ForeignKey("projects.id"))

    # Status
    status = Column(String(50), default="active")  # active, inactive, maintenance
    battery_level = Column(Float)  # Last known battery percentage
    storage_used_gb = Column(Float)  # Storage used

    # Last sync
    last_sync_at = Column(DateTime(timezone=True))

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="devices")
    assigned_to_user = relationship("User", foreign_keys=[assigned_to_user_id])
