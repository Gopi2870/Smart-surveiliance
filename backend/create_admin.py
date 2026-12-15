import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from database import SessionLocal
import models
from auth import get_password_hash

def create_admin():
    db = SessionLocal()
    
    # Check roles
    admin_role = db.query(models.Role).filter(models.Role.name == "Admin").first()
    if not admin_role:
        admin_role = models.Role(name="Admin")
        db.add(admin_role)
        db.commit()
        db.refresh(admin_role)
        
    user_role = db.query(models.Role).filter(models.Role.name == "User").first()
    if not user_role:
        user_role = models.Role(name="User")
        db.add(user_role)
        db.commit()

    admin_email = "admin@example.com"
    admin_user = db.query(models.User).filter(models.User.email == admin_email).first()
    if not admin_user:
        admin_user = models.User(
            email=admin_email,
            password_hash=get_password_hash("admin123"),
            full_name="System Admin",
            role_id=admin_role.id,
            is_active=True
        )
        db.add(admin_user)
        db.commit()
        print(f"Created admin user: {admin_email} / admin123")
    else:
        print(f"Admin user already exists: {admin_email} / admin123")
        
    db.close()

if __name__ == "__main__":
    create_admin()
