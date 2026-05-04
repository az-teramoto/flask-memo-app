from scorememo_app import db
from datetime import datetime, timezone

class Note(db.Model):
    __tablename__ = 'notes'
    note_id = db.Column(db.Integer, primary_key=True, autoincrement=True) # 自動採番
    category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'), nullable=False) # 外部キー
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False) # 外部キー
    note_name = db.Column(db.String(50), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    image_url = db.Column(db.String(255))
    image_key = db.Column(db.String(255))
    note_1 = db.Column(db.String(50))
    note_2 = db.Column(db.String(50))
    note_3 = db.Column(db.String(50))
    note_4 = db.Column(db.String(50))
    note_5 = db.Column(db.String(50))
    remarks = db.Column(db.Text)
    created_date = db.Column(db.DateTime(timezone=True),nullable=False,default=lambda: datetime.now(timezone.utc))
    created_user = db.Column(db.String(20))

    # リレーション(カテゴリとの紐づけ)：JOINせずにアクセス可能
    category = db.relationship('Category', backref=db.backref('category_notes', lazy=True))
    # リレーション(ユーザーとの紐づけ)：JOINせずにアクセス可能
    user = db.relationship('User', backref=db.backref('user_notes', lazy=True))