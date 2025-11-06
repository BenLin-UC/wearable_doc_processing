from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

    name = Column(String(255), nullable=False)
    location = Column(String(500))
    description = Column(Text)

    # Project manager details
    manager_name = Column(String(255))
    manager_email = Column(String(255))

    # Status
    status = Column(String(50), default="active")  # active, completed, archived

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="projects")
    observations = relationship("Observation", back_populates="project")
    reports = relationship("Report", back_populates="project")
