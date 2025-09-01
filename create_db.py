from app import create_app, db
from models import User

app = create_app()

with app.app_context():   # REQUIRED
    db.create_all()       # create all tables

    # Add a default user if none exists
    if not User.query.first():
        user = User(username="admin", password="1234", role="student")
        db.session.add(user)
        db.session.commit()

print("Database created successfully!")
