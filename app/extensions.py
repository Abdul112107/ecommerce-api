from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
import logging

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()

logging.basicConfig(level=logging.INFO)
