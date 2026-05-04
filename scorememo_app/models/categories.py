from scorememo_app import db
from datetime import datetime, timezone

class Category(db.Model):
    __tablename__ = 'categories'
    category_id = db.Column(db.Integer, primary_key=True, autoincrement=True) # 自動採番
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False) # 外部キー 
    category_nm = db.Column(db.String(20), nullable=False)
    created_date = db.Column(db.DateTime(timezone=True),nullable=False,default=lambda: datetime.now(timezone.utc))
    created_user = db.Column(db.String(20))

    # リレーション(ユーザーとの紐づけ)：JOINせずにアクセス可能
    user = db.relationship('User', backref=db.backref('user_categories', lazy=True))