"""Database initialization script for Wechat Service."""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.core.database import get_engine, check_database_connection
from app.models import Base


def init_db():
    """Initialize all database tables."""
    try:
        print("=" * 60)
        print("WeChat Service Database Initialization")
        print("=" * 60)

        # Check database connection
        print("\n[1/3] Checking database connection...")
        try:
            if check_database_connection():
                print("✓ Database connection successful!")
        except Exception as e:
            print(f"✗ Database connection failed: {e}")
            print("Please check your database configuration in .env file")
            return False

        # Create tables
        print("\n[2/3] Creating database tables...")
        engine = get_engine()
        Base.metadata.create_all(bind=engine)

        tables = list(Base.metadata.tables.keys())
        print(f"✓ Database tables created successfully!")
        print(f"  Tables created: {', '.join(tables)}")

        # Summary
        print("\n[3/3] Initialization summary:")
        print(f"  - Total tables: {len(tables)}")
        for table in tables:
            print(f"    • {table}")

        print("\n" + "=" * 60)
        print("✓ Database initialization completed successfully!")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"\n✗ Database initialization failed: {e}")
        print("Please check your database configuration and try again.")
        return False


if __name__ == "__main__":
    success = init_db()
    sys.exit(0 if success else 1)
