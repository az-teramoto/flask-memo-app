from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config.from_object('scorememo_app.config')

db = SQLAlchemy(app)
from .models import categories
_ = categories.Category  # ← 明示的に参照することで確実に読み込まれる

import scorememo_app.views