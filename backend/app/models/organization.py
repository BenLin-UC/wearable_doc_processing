from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)

    # Storage configuration
    storage_provider = Column(String(50), default="aws_s3")  # aws_s3, dropbox, azure, box
    storage_config = Column(JSON)  # Provider-specific settings
    storage_credentials_encrypted = Column(String)  # Encrypted credentials

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="organization")
    projects = relationship("Project", back_populates="organization")
    devices = relationship("Device", back_populates="organization")
