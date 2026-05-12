from functools import wraps

import boto3
from dotenv import load_dotenv
import os

from werkzeug.security import check_password_hash, generate_password_hash
load_dotenv() # .envを読み込む：s3キー
from flask import render_template, request, redirect, session, url_for
from random import randint
from scorememo_app import app, db
from sqlalchemy import func
from datetime import date
from scorememo_app.models.categories import Category
from scorememo_app.models.notes import Note
from scorememo_app.models.templates import Template
from scorememo_app.models.users import User

# S3処理共通オブジェクト
s3 = boto3.client(
    's3',
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_DEFAULT_REGION")
    )

# バケット名：固定
BUCKET_NAME = "score-app-image"

# ログインチェックデコレーター
def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper

# ログイン認証用
@app.route('/login', methods=['GET', 'POST'])
def login():
    # ログイン済みの場合、ホーム画面へ
    if 'user_id' in session:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        user_nm = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(user_nm=user_nm).first()

        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.user_id
            session['user_name'] = user.user_nm
            return redirect(url_for('home'))
        else:
            return "ログインに失敗しました。"
    
    return render_template('scorememo/login.html')

# ログアウト
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ユーザー登録
@app.route('/add_user', methods=['GET', 'POST'])
def add_user():

    # すでにログインしてる場合はホームへ
    if 'user_id' in session:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        user_nm  = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        # バリデーション
        if not user_nm  or not password:
            return "ユーザー名とパスワードは必ず入力してください"
        
        if len(password) < 4:
            return "パスワードは4文字以上にしてください"
        
        # 重複チェック
        existing_user = User.query.filter_by(user_nm =user_nm).first()
        if existing_user:
            return "そのユーザー名は既に使用されています"
        
        # パスワードハッシュ化
        hashed_pw = generate_password_hash(password)

        # ユーザー登録
        new_user = User(
            user_nm =user_nm ,
            password_hash=hashed_pw
        )

        db.session.add(new_user)
        db.session.commit()

        # 自動ログイン
        session['user_id'] = new_user.user_id

        return redirect(url_for('home'))
    
    return render_template('scorememo/add_user.html')

# ホーム（カテゴリ一覧）
@app.route('/')
@login_required
def home():
    categories = (
        db.session.query(
            Category.category_id,
            Category.category_nm,
            func.count(Note.note_id).label('note_count')
        )
    .outerjoin(
        Note,
        (Note.category_id == Category.category_id) &
        (Note.user_id == session['user_id'])
    )
    .filter(Category.user_id == session['user_id'])
    .group_by(Category.category_id, Category.category_nm)
    .order_by(Category.category_id.asc())
    .all()
    )

    return render_template('scorememo/list_category.html', categories=categories)

# カテゴリ追加
@app.route('/add_category', methods=['POST'])
def add_category():
    category_nm = request.form.get('category_nm', '').strip()
    new_category = Category(
        category_nm=category_nm,
        user_id = session['user_id']
        )
    db.session.add(new_category)
    db.session.commit()
    return redirect(url_for('home'))

# カテゴリ削除
@app.route('/delete_category/<int:category_id>', methods=['POST'])
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    return redirect(url_for('home'))

# メモ一覧
@app.route('/memo_list/<int:category_id>', methods=['GET'])
@login_required
def memo_list(category_id):
    category = Category.query.get(category_id)
    template = Template.query.filter_by(category_id=category_id).first()
    notes = (
        Note.query
        .filter(
            Note.category_id == category_id,
            Note.user_id == session['user_id']
            )
        .order_by(Note.note_id.asc())
        .all()
    )
    return render_template('scorememo/list_note.html',category=category, notes=notes, template=template)

# メモ追加
@app.route('/add_memo/<int:category_id>', methods=['GET','POST'])
@login_required
def add_memo(category_id):
    category = Category.query.get(category_id)
    template = Template.query.filter_by(category_id=category_id).first()

    # テンプレ項目をリスト化（idx：順番、label：項目名、value：値）
    template_fields = []
    if template:
        for i in range(1,6):
            label = getattr(template, f"template_{i}", None)
            if not label:
                continue
            template_fields.append(
                {
                    "idx": i,
                    "label": label,
                    "value": "" # 明示的に空
                }
            )

    today = date.today().strftime('%Y-%m-%d') #yyyy-mm-dd型
    return render_template('scorememo/add_note.html',category=category, today=today, template_fields=template_fields)

# メモ編集
@app.route('/edit_memo/<int:category_id>/<int:note_id>', methods=['GET','POST'])
@login_required
def edit_memo(category_id,note_id):
    category = Category.query.get(category_id)
    note = Note.query.get(note_id)
    template = Template.query.filter_by(category_id=category_id).first()

    # テンプレ項目をリスト化（idx：順番、label：項目名、value：値）
    template_fields = []
    for i in range(1,6):
        label = getattr(template, f"template_{i}")
        if not label:
            continue
        value = getattr(note, f"note_{i}") if note else ""
        template_fields.append(
            {
                "idx": i,
                "label": label,
                "value": value
            }
        )

    today = date.today().strftime('%Y-%m-%d') #yyyy-mm-dd型
    return render_template('scorememo/edit_note.html',category=category,note=note, today=today, template_fields=template_fields)

# メモ本文表示
@app.route('/memo_detail/<int:note_id>', methods=['GET'])
@login_required
def memo_detail(note_id):
    note = Note.query.get(note_id)
    category = note.category #リレーションから取得できる
    template = Template.query.filter_by(category_id=category.category_id).first()
    print("category_id:", category.category_id)
    print("template:", template)
    template_fields = []
    if template:
        template_fields = [
            (template.template_1, note.note_1),
            (template.template_2, note.note_2),
            (template.template_3, note.note_3),
            (template.template_4, note.note_4),
            (template.template_5, note.note_5),
        ]
        # ラベルがあるものだけ残す
        template_fields = [
            (label, value) for label, value in template_fields if label
        ]

    return render_template('scorememo/detail_note.html', note=note, category=category, template_fields=template_fields)


# メモ保存（新規）
@app.route('/save_memo/<int:category_id>', methods=['POST'])
@login_required
def save_memo(category_id):   
    note_name = request.form['note_name']
    created_date = request.form['created_date']
    score = request.form['score']
    remarks = request.form['remarks']

    # ユーザーのカテゴリを取得
    category = Category.query.filter_by(
        category_id=category_id,
        user_id=session['user_id']
    ).first()

    if not category:
        return "不正なアクセスです", 403
    
    category_name = category.category_nm

    # 画像ファイルを取得
    image_file = request.files.get('image')
    image_url = None
    image_key = None

    # ファイルが追加されている場合、処理を行う
    if image_file and image_file.filename:

        s3 = boto3.client(
            's3',
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            region_name=os.getenv("AWS_DEFAULT_REGION")
            )

        # バケット作成済み、キーにカテゴリ名を含めることで階層が自動作成される
        key = f"{category_name}/{image_file.filename}"
        
        # s3にアップロード：s3画面でURL押下時にブラウザ表示するため、追加設定を記載
        s3.upload_fileobj(image_file, BUCKET_NAME, key,
                          ExtraArgs={
                              "ContentType": image_file.content_type,   # ファイルの種類を明示する。例: image/jpeg
                              "ContentDisposition": "inline"            # ブラウザで表示するよう明記する。
                          })

        # DB保存用URL作成
        image_url = f"https://{BUCKET_NAME}.s3.{os.getenv('AWS_DEFAULT_REGION')}.amazonaws.com/{key}"
        # DB保存用キーを取得
        image_key = f"{category_name}/{image_file.filename}"

    # 登録
    new_note = Note(
        category_id=category_id,
        user_id=session['user_id'], 
        note_name=note_name,
        created_date=created_date, 
        score=score, 
        remarks=remarks,
        image_url=image_url,
        image_key=image_key
        )
    
    for i in range(1, 6):
        setattr(new_note, f'note_{i}', request.form.get(f'note_{i}'))
    db.session.add(new_note)
    db.session.commit()

    return redirect(url_for('memo_list', category_id=category_id))

# メモ保存（更新）
@app.route('/update_memo/<int:note_id>', methods=['POST'])
@login_required
def update_memo(note_id):
    note = Note.query.get_or_404(note_id)

    note.note_name = request.form['note_name']
    note.created_date = request.form['created_date']
    note.score = request.form['score']
    note.remarks = request.form['remarks']

    # note_1～5の保存
    for i in range(1, 6):
        form_value = request.form.get(f"note_{i}")
        if form_value:
            setattr(note, f'note_{i}', form_value)

    # 既存画像を初期値にする
    image_url = note.image_url
    image_key = note.image_key

    image_file = request.files.get('image')

    if image_file and image_file.filename:
        category = note.category
        category_name = category.category_nm

        s3 = boto3.client(
            's3',
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            region_name=os.getenv("AWS_DEFAULT_REGION")
        )

        key = f"{category_name}/{image_file.filename}"

        s3.upload_fileobj(
            image_file,
            BUCKET_NAME,
            key,
            ExtraArgs={
                "ContentType": image_file.content_type,
                "ContentDisposition": "inline"
            }
        )

        image_url = f"https://{BUCKET_NAME}.s3.{os.getenv('AWS_DEFAULT_REGION')}.amazonaws.com/{key}"
        image_key = key

    note.image_url = image_url
    note.image_key = image_key

    db.session.commit()

    return redirect(url_for('memo_detail', note_id=note.note_id))


# メモ削除
@app.route('/delete_note/<int:note_id>', methods=['POST'])
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)

    # S3からの画像削除を先に行う
    if note.image_key:
        s3.delete_object(
            Bucket=BUCKET_NAME,
            Key=note.image_key
        )
    db.session.delete(note)
    db.session.commit()
    return redirect(url_for('home'))

# テンプレート追加・編集
@app.route('/add_template', methods=['POST'])
@login_required
def add_template():
    category_id = request.form.get('category_id')
    user_id = session['user_id']
    template_nm = request.form.get('template_nm', '').strip()
    template_1 = request.form.get('template_1', '').strip()
    template_2 = request.form.get('template_2', '').strip()
    template_3 = request.form.get('template_3', '').strip()
    template_4 = request.form.get('template_4', '').strip()
    template_5 = request.form.get('template_5', '').strip()

    # 既存テンプレ取得
    template = Template.query.filter_by(category_id=category_id).first()

    # 保存済みテンプレがあれば更新、なければ追加
    if template:
         # UPDATE
        template.template_nm = template_nm
        template.template_1 = template_1
        template.template_2 = template_2
        template.template_3 = template_3
        template.template_4 = template_4
        template.template_5 = template_5
    else:
        # INSERT
        template = Template(
            category_id=category_id,
            user_id=user_id,
            template_nm=template_nm,
            template_1=template_1,
            template_2=template_2,
            template_3=template_3,
            template_4=template_4,
            template_5=template_5
        )
    db.session.add(template)
    db.session.commit()
    return redirect(url_for('memo_list', category_id=category_id))

