from flask import Flask
from config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

ff = Flask(__name__)
ff.config.from_object(Config)
db = SQLAlchemy(ff)
migrate = Migrate(ff, db)
login = LoginManager(ff)
login.login_view = "login"
login.login_message = "Please log in to access this page."
login.init_app(ff)

from app import routes, models, errors