"""
User models for database schema.
"""
import logging
from db import db


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class UserModel(db.Model):
    """
    User model for database
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True,
                         nullable=False)
    password = db.Column(db.String(80), nullable=False)
