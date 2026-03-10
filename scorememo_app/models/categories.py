from scorememo_app import db
from datetime import datetime, timezone

class Category(db.Model):
    __tablename__ = 'categories'
    category_id = db.Column(db.Integer, primary_key=True, autoincrement=True) # 自動採番
    category_nm = db.Column(db.String(20), nullable=False)
    created_date = db.Column(db.DateTime(timezone=True),nullable=False,default=lambda: datetime.now(timezone.utc))
    created_user = db.Column(db.String(20))