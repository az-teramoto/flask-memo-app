DEBUG = True
import os
basedir = os.path.abspath(os.path.dirname(__file__))

SQLALCHEMY_DATABASE_URI = ('postgresql://postgres:postgres@scoreapp-db.cd8u6mm6ij9a.ap-northeast-1.rds.amazonaws.com:5432/scorememo')
SQLALCHEMY_TRACK_MODIFICATIONS = False