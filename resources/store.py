"""
Store resources for handling store-related operations.
"""
import logging
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import StoreModel
from schemas import StoreSchema


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

blp = Blueprint("Stores", __name__, description="Operations on stores")


### /store/<store_id> Endpoints ###

@blp.route("/store/<string:store_id>")
class Store(MethodView):
    """
    Targeted store resource retrieval and deletion
    """
    @blp.response(200, StoreSchema)
    def get(self, store_id):
        """
        Get a store by store ID.
        """
        store = StoreModel.query.get_or_404(store_id)
        return store


    def delete(self, store_id):
        """
        Delete a store by store ID.
        """
        store = StoreModel.query.get_or_404(store_id)
        db.session.delete(store)
        db.session.commit()
        return {"message": f"Store deleted with ID: {store_id}"}, 200


### /store Endpoints ###

@blp.route("/store")
class StoreList(MethodView):
    """
    Store list retrieval and creation
    """
    @blp.response(200, StoreSchema(many=True))
    def get(self):
        """
        Get the list of stores.
        """
        return StoreModel.query.all()


    @blp.arguments(StoreSchema)
    @blp.response(201, StoreSchema)
    def post(self, store_data):
        """
        Create a new store with a unique ID.
        """
        store = StoreModel(**store_data)

        try:
            db.session.add(store)
            db.session.commit()
        except SQLAlchemyError as e:
            logger.error(f"Error creating store: {e}") # pylint: disable=logging-fstring-interpolation
            abort(500, message="An error occurred while creating the store.")

        return store
