"""
Item-Tag relationship model for associating items with tags.
"""
import logging
from db import db


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class ItemsTags(db.Model):
    """
    Association table for many-to-many relationship between items and tags.
    """
    __tablename__ = 'items_tags'

    id = db.Column(db.Integer, primarykey=True)
    item_id = db.Column(db.Integer, db.ForeignKey("items.id"))
    tag_id = db.Column(db.Integer, db.ForeignKey("tags.id"))
