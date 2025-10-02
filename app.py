"""
Flask application instance.
"""
import logging
import uuid
from flask import Flask, request
from db import stores, items


app = Flask(__name__)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)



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
        return {"message": f"Store ID ({store_id}) could not be found"}, 404


@app.post("/store") # POST http://127.0.0.1:5000/store
def create_store():
    """
    Create a new store with a unique ID.
    """
    store_data = request.get_json()
    store_id = uuid.uuid4().hex
    store = {**store_data, "id": store_id}
    stores[store_id] = store
    return store, 201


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
        return {"message": f"Item ID ({item_id}) could not be found"}, 404


@app.post("/item") # POST http://127.0.0.1:5000/item
def create_item():
    """
    Create a new item in a store with a unique ID.
    """
    item_data = request.get_json()
    if item_data["store_id"] not in stores:
        return {"message": "Store could not be found."}, 404

    item_id = uuid.uuid4().hex
    item = {**item_data, "id": item_id}
    items[item_id] = item

    return item, 201
