"""Flask application instance."""
import logging
from flask import Flask, request


app = Flask(__name__)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


stores = [
    {
        "name": "My Store",
        "items": [
            {
                "name": "chair",
                "price": 15.99
            }
        ]
    }
]


@app.get("/store") # http://127.0.0.1:5000/store
def get_stores():
    """Get the list of stores."""
    return {"stores": stores}

@app.post("/store") # http://127.0.0.1:5000/store
def create_store():
    """Create a new store."""
    request_data = request.get_json()
    new_store = {"name": request_data["name"],"items": []}
    stores.append(new_store)
    return new_store, 201

@app.post("/store/<string:name>/item") # http://127.0.0.1:5000/store/<store_name>/item
def create_item(name):
    """Create a new item in a store."""
    request_data = request.get_json()
    for store in stores:
        if store["name"] == name:
            new_item = {"name": request_data["name"], "price": request_data["price"]}
            store["items"].append(new_item)
            return new_item, 201
    return {"message": "Store not found."}, 404

@app.get("/store/<string:name>") # http://127.0.0.1:5000/store/<store_name>
def get_store(name):
    """Get a store by name."""
    for store in stores:
        if store["name"] == name:
            return store
    return {"message": "Store not found"}, 404

@app.get("/store/<string:name>/item") # http://127.0.0.1:5000/store/<store_name>/item
def get_items_in_store(name):
    """Get items in a store by store name."""
    for store in stores:
        if store["name"] == name:
            return {"items": store["items"]}
    return {"message": "Store not found"}, 404

