from scorememo_app import db
from datetime import datetime, timezone

class Template(db.Model):
    __tablename__ = 'templates'
    template_id = db.Column(db.Integer, primary_key=True, autoincrement=True) # 自動採番
    category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'), nullable=False) # 外部キー
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False) # 外部キー    
    template_nm = db.Column(db.String(20), nullable=False)
    template_1 = db.Column(db.String(50))
    template_2 = db.Column(db.String(50))
    template_3 = db.Column(db.String(50))
    template_4 = db.Column(db.String(50))
    template_5 = db.Column(db.String(50))
    created_date = db.Column(db.DateTime(timezone=True),nullable=False,default=lambda: datetime.now(timezone.utc))
    created_user = db.Column(db.String(20))

    # リレーション(カテゴリとの紐づけ)：JOINせずにアクセス可能
    category = db.relationship('Category', backref=db.backref('category_templates', lazy=True))
    # リレーション(ユーザーとの紐づけ)：JOINせずにアクセス可能
    user = db.relationship('User', backref=db.backref('user_templates', lazy=True))