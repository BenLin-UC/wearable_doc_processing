"""
Database seeding script for development and testing
"""

from app.database import SessionLocal, init_db
from app.models import Organization, Project, Device, User
from datetime import datetime


def seed_database():
    """Seed database with initial test data"""

    # Initialize database tables
    init_db()

    db = SessionLocal()

    try:
        # Create organization
        org = Organization(
            name="Test Construction Co.",
            storage_provider="aws_s3"
        )
        db.add(org)
        db.flush()

        # Create user
        user = User(
            organization_id=org.id,
            email="manager@testconstruction.co.nz",
            full_name="John Smith",
            role="site_manager",
            is_active=True
        )
        db.add(user)
        db.flush()

        # Create project
        project = Project(
            organization_id=org.id,
            name="CBD Office Tower",
            location="123 Queen Street, Auckland",
            description="15-story office building construction",
            manager_name="John Smith",
            manager_email="manager@testconstruction.co.nz",
            status="active"
        )
        db.add(project)
        db.flush()

        # Create devices
        for i in range(1, 4):
            device = Device(
                organization_id=org.id,
                serial_number=f"device-{i:04d}",
                model="BOBLOV M5",
                status="active",
                assigned_to_user_id=user.id if i == 1 else None,
                assigned_to_project_id=project.id if i == 1 else None
            )
            db.add(device)

        db.commit()

        print("✅ Database seeded successfully!")
        print(f"   Organization: {org.name} (ID: {org.id})")
        print(f"   User: {user.email} (ID: {user.id})")
        print(f"   Project: {project.name} (ID: {project.id})")
        print(f"   Devices: 3 devices created")

    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
