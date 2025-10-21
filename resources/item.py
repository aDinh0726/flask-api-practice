"""
Item resources for handling item-related operations.
"""
import logging
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import ItemModel
from schemas import ItemSchema, ItemUpdateSchema


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

blp = Blueprint("Items", __name__, description="Operations on items")

### /item/<item_id> Endpoints ###

@blp.route("/item/<string:item_id>")
class Item(MethodView):
    """
    Targeted item resource retrieval, deletion, and update.
    """
    @jwt_required()
    @blp.response(200, ItemSchema)
    def get(self, item_id):
        """
        Get an item by item ID.
        """
        item = ItemModel.query.get_or_404(item_id)
        return item


    @jwt_required()
    def delete(self, item_id):
        """
        Delete an item by item ID.
        """
        jwt = get_jwt()
        if not jwt.get("is_admin"):
            abort(401, message="Admin privilege is required.")

        item = ItemModel.query.get_or_404(item_id)
        db.session.delete(item)
        db.session.commit()
        return {"message": f"Item deleted with ID: {item_id}"}, 200


    @blp.arguments(ItemUpdateSchema)
    @blp.response(200, ItemSchema)
    def put(self, item_data, item_id):
        """
        Update an item by item ID, or create it if it doesn't exist.
        """
        item = ItemModel.query.get(item_id)
        if item:
            item.price = item_data["price"]
            item.name = item_data["name"]
        else:
            item = ItemModel(id=item_id, **item_data)

        db.session.add(item)
        db.session.commit()

        return item


### /item Endpoints ###

@blp.route("/item")
class ItemList(MethodView):
    """
    Item list retrieval and creation.
    """
    @jwt_required()
    @blp.response(200, ItemSchema(many=True))
    def get(self):
        """
        Get the list of items.
        """
        return ItemModel.query.all()


    @jwt_required(fresh=True)
    @blp.arguments(ItemSchema)
    @blp.response(201, ItemSchema)
    def post(self, item_data):
        """
        Create a new item in a store with a unique ID.
        """
        item = ItemModel(**item_data)

        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError as e:
            logger.error(f"Error occurred while inserting item: {e}") # pylint: disable=logging-fstring-interpolation
            abort(500, message="An error occurred while inserting the item.")

        return item
