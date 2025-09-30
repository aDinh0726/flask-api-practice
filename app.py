"""Flask application instance."""
from flask import Flask


app = Flask(__name__)

stores = [
    {
        "name": "My Store",
        "items": [
            {
                "name": "my item",
                "price": 15.99
            }
        ]
    }
]


@app.get("/store") # https://127.0.0.1:5000/store
def get_stores():
    """Get the list of stores."""
    return {"stores": stores}
