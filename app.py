"""
Flask application instance.
"""
import logging
import uuid
from flask import Flask, request
from flask_smorest import abort
from db import stores, items


app = Flask(__name__)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


### Store Endpoints ###

@app.get("/store") # GET http://127.0.0.1:5000/store
def get_all_stores():
    """
    Get the list of stores.
    """
    return {"stores": list(stores.values())}


@app.get("/store/<string:store_id>") # GET http://127.0.0.1:5000/store/<store_id>
def get_store(store_id):
    """
    Get a store by store ID.
    """
    try:
        return stores[store_id]
    except KeyError:
        abort({"message": f"Store ID ({store_id}) could not be found"}, 404)


@app.post("/store") # POST http://127.0.0.1:5000/store
def create_store():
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


@app.delete("/store/<string:store_id>") # DELETE http://127.0.0.1:5000/store/<store_id>
def delete_store(store_id):
    """
    Delete a store by store ID.
    """
    try:
        del stores[store_id]
        return {"message": f"Store with ID ({store_id}) deleted"}
    except KeyError:
        abort(404, message=f"Store ID ({store_id}) could not be found")


### Item Endpoints ###

@app.get("/item") # GET http://127.0.0.1:5000/item
def get_all_items():
    """
    Get the list of items.
    """
    return {"items": list(items.values())}


@app.get("/item/<string:item_id>") # GET http://127.0.0.1:5000/item/<item_id>
def get_item(item_id):
    """
    Get an item by item ID.
    """
    try:
        return items[item_id]
    except KeyError:
        abort({"message": f"Item ID ({item_id}) could not be found"}, 404)


@app.post("/item") # POST http://127.0.0.1:5000/item
def create_item():
    """
    Create a new item in a store with a unique ID.
    """
    item_data = request.get_json()
    bad_request_msg =("Bad request. Ensure 'price', 'store_id', and " +
                 "'name' are included in the JSON payload.")
    duplicate_data_msg = (f"An item with name '{item_data['name']}'" +
                    f" already exists in store '{item_data['store_id']}'")

    if("price" not in item_data
        or "store_id" not in item_data
        or "name" not in item_data):
        abort(400, message=bad_request_msg)

    for item in items.values():
        if(item_data["name"] == item["name"]
            and item_data["store_id"] == item["store_id"]):
            abort(400, message=duplicate_data_msg)

    item_id = uuid.uuid4().hex
    item = {**item_data, "id": item_id}
    items[item_id] = item
    return item, 201


@app.delete("/item/<string:item_id>") # DELETE http://127.0.0.1:5000/item/<item_id>
def delete_item(item_id):
    """
    Delete an item by item ID.
    """
    try:
        del items[item_id]
        return {"message": f"Item with ID ({item_id}) deleted"}
    except KeyError:
        abort(404, message=f"Item ID ({item_id}) could not be found")


@app.put("/item/<string:item_id>") # PUT http://127.0.0.1:5000/item/<item_id>
def update_item(item_id):
    """
    Update an item by item ID, or create it if it doesn't exist.
    """
    item_data = request.get_json()
    bad_request_msg =("Bad request. Ensure 'price' and " +
                 "'name' are included in the JSON payload.")

    if("price" not in item_data
        or "name" not in item_data):
        abort(400, message=bad_request_msg)

    try:
        item = items[item_id]
        # Update existing item.
        # For more information, see:
        # https://blog.teclado.com/python-dictionary-merge-update-operators/
        item |= item_data
        items[item_id] = item
        return item, 201
    except KeyError:
        abort(404, message=f"Item ID ({item_id}) could not be found")
