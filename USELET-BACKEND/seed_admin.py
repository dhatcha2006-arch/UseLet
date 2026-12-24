import os
from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    email = os.environ.get("ADMIN_EMAIL", "admin@uselet.in")
    password = os.environ.get("ADMIN_PASSWORD", "Admin@Uselet2026")
    if not User.query.filter_by(email=email).first():
        admin = User(
            full_name="USELET Admin",
            email=email,
            phone="9876543210",
            role="admin",
            city="Chennai",
            area="HQ",
            address="USELET Admin Office",
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Admin seeded: {email}")
    else:
        print("Admin already exists.")
