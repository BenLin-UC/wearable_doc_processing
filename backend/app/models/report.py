from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"))

    # Report details
    report_type = Column(String(50), default="daily_field_report")
    report_date = Column(Date, nullable=False)
    title = Column(String(500))

    # File paths
    docx_path = Column(String(1000))  # Word document
    pdf_path = Column(String(1000))   # PDF version
    csv_path = Column(String(1000))   # Data export

    # Summary
    observation_count = Column(Integer, default=0)
    task_count = Column(Integer, default=0)
    issue_count = Column(Integer, default=0)
    safety_concern_count = Column(Integer, default=0)

    # Generation
    generated_by_user_id = Column(Integer, ForeignKey("users.id"))
    generation_time_seconds = Column(Float)

    # Delivery
    emailed_to = Column(JSON)  # List of email addresses
    emailed_at = Column(DateTime(timezone=True))

    # Integration
    fieldwire_task_ids = Column(JSON)  # IDs of created Fieldwire tasks

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    project = relationship("Project", back_populates="reports")
