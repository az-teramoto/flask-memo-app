from scorememo_app import db
from datetime import datetime, timezone

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    user_nm = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_date = db.Column(db.DateTime(timezone=True),nullable=False,default=lambda: datetime.now(timezone.utc))
    created_user = db.Column(db.String(20))
