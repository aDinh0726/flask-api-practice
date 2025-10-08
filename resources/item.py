"""
Item Resources
"""
import uuid
import logging
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from db import items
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

    @blp.response(200, ItemSchema)
    def get(self, item_id):
        """
        Get an item by item ID.
        """
        err_msg = f"Item ID ({item_id}) could not be found"

        try:
            return items[item_id]
        except KeyError:
            abort({"message": err_msg}, 404)

    def delete(self, item_id):
        """
        Delete an item by item ID.
        """
        success_msg = f"Item with ID ({item_id}) deleted"
        err_msg = f"Item ID ({item_id}) could not be found"

        try:
            del items[item_id]
            return {"message": success_msg}
        except KeyError:
            abort(404, message=err_msg)

    @blp.arguments(ItemUpdateSchema)
    @blp.response(201, ItemSchema)
    def put(self, item_data, item_id):
        """
        Update an item by item ID, or create it if it doesn't exist.
        """
        bad_request_msg =("Bad request. Ensure 'price' and " +
                    "'name' are included in the JSON payload.")
        key_err_msg = f"Item ID ({item_id}) could not be found"

        if("price" not in item_data
            or "name" not in item_data):
            abort(400, message=bad_request_msg)

        try:
            item = items[item_id]
            # Update existing item.
            item |= item_data
            # For more information on the merge operator, see:
            # https://blog.teclado.com/python-dictionary-merge-update-operators/
            return item, 201
        except KeyError:
            abort(404, message=key_err_msg)


### /item Endpoints ###

@blp.route("/item")
class ItemList(MethodView):
    """
    Item list retrieval and creation.
    """

    @blp.response(200, ItemSchema(many=True))
    def get(self):
        """
        Get the list of items.
        """
        return items.values()

    @blp.arguments(ItemSchema)
    @blp.response(201, ItemSchema)
    def post(self, item_data):
        """
        Create a new item in a store with a unique ID.
        """
        err_msg = (f"An item with name '{item_data['name']}'" +
                   f" already exists in store '{item_data['store_id']}'")

        for item in items.values():
            if(item_data["name"] == item["name"]
                and item_data["store_id"] == item["store_id"]):
                abort(400, message=err_msg)

        item_id = uuid.uuid4().hex
        item = {**item_data, "id": item_id}
        items[item_id] = item
        return item, 201
