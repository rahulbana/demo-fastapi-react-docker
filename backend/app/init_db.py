"""
Database Initialization Script
Creates default roles and admin user
"""

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models import User, Role
from app.security import PasswordUtils


def create_default_roles(db: Session) -> None:
    """Create default roles if they don't exist"""
    default_roles = [
        {
            "name": "admin",
            "description": "Administrator with full access",
            "is_active": True,
        },
        {
            "name": "user",
            "description": "Regular user",
            "is_active": True,
        },
        {
            "name": "moderator",
            "description": "Moderator with elevated permissions",
            "is_active": True,
        },
    ]

    for role_data in default_roles:
        existing_role = db.query(Role).filter(Role.name == role_data["name"]).first()
        if not existing_role:
            role = Role(**role_data)
            db.add(role)
            print(f"✓ Created role: {role_data['name']}")
        else:
            print(f"✓ Role already exists: {role_data['name']}")

    db.commit()


def create_default_admin_user(db: Session) -> None:
    """Create default admin user if it doesn't exist"""
    existing_admin = db.query(User).filter(User.username == "admin").first()
    
    if not existing_admin:
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        
        admin_user = User(
            username="admin",
            email="admin@example.com",
            full_name="Administrator",
            hashed_password=PasswordUtils.hash_password("admin123"),
            is_active=True,
            is_verified=True,
        )
        
        if admin_role:
            admin_user.roles.append(admin_role)
        
        db.add(admin_user)
        db.commit()
        
        print("✓ Created default admin user")
        print("  Username: admin")
        print("  Password: admin123")
        print("  ⚠️  IMPORTANT: Change this password immediately in production!")
    else:
        print("✓ Admin user already exists")


def init_database() -> None:
    """Initialize database with tables and default data"""
    print("\n🚀 Initializing database...")
    
    # Create all tables
    init_db()
    print("✓ Database tables created")
    
    # Get database session
    db = SessionLocal()
    
    try:
        # Create default roles
        create_default_roles(db)
        
        # Create default admin user
        create_default_admin_user(db)
        
        print("\n✅ Database initialization complete!\n")
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
