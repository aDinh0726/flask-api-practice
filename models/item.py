"""
Item models for database schema.
"""
import logging
from db import db


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class ItemModel(db.Model):
    """
    Item model for schema validation
    """

    __tablename__ = 'items'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    price = db.Column(db.Float(precision=2), unique=False, nullable=False)
    store_id = db.Column(db.Integer, unique=False, nullable=False)
