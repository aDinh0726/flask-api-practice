"""
Item models for database schema.
"""
import logging
from db import db


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class ItemModel(db.Model):
    """
    Item model for database
    """

    __tablename__ = 'items'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    price = db.Column(db.Float(precision=2), unique=False, nullable=False)
    store_id = db.Column(db.Integer, db.ForeignKey("stores.id"),
                         unique=False, nullable=False)
    store = db.relationship("StoreModel", back_populates="items")
