"""
Store Resources
"""
import uuid
import logging
from flask import request
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from db import stores


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

blp = Blueprint("Stores", __name__, description="Operations on stores")


### /store/<store_id> Endpoints ###

@blp.route("/store/<string:store_id>")
class Store(MethodView):
    """
    Targeted store resource retrieval and deletion
    """

    def get(self, store_id):
        """
        Get a store by store ID.
        """
        err_msg=f"Store ID ({store_id}) could not be found"

        try:
            return stores[store_id]
        except KeyError:
            abort({"message": err_msg}, 404)

    def delete(self, store_id):
        """
        Delete a store by store ID.
        """
        success_msg = f"Store with ID ({store_id}) deleted"
        err_msg = f"Store ID ({store_id}) could not be found"

        try:
            del stores[store_id]
            return {"message": success_msg}
        except KeyError:
            abort(404, message=err_msg)


### /store Endpoints ###

@blp.route("/store")
class StoreList(MethodView):
    """
    Store list retrieval and creation
    """

    def get(self):
        """
        Get the list of stores.
        """
        return {"stores": list(stores.values())}

    def post(self):
        """
        Create a new store with a unique ID.
        """
        store_data = request.get_json()
        bad_request_msg = "Bad request. Ensure 'name' is included in the JSON payload."
        duplicate_data_msg = f"A store with name '{store_data['name']}' already exists."

        if "name" not in store_data:
            abort(400, message=bad_request_msg)

        for store in stores.values():
            if store_data["name"] == store["name"]:
                abort(400, message=duplicate_data_msg)

        store_id = uuid.uuid4().hex
        store = {**store_data, "id": store_id}
        stores[store_id] = store
        return store, 201
