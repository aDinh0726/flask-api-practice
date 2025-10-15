"""
Tag resource for handling tag-related operations.
"""
import logging
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import TagModel, StoreModel
from schemas import TagSchema


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

blp = Blueprint("Tags", "tags", description="Operations on tags")


@blp.route("/store/<string:store_id>/tag")
class TagsInStore(MethodView):
    """
    Tags associated with a specific store.
    """
    @blp.response(200, TagSchema(many=True))
    def get(self, store_id):
        """
        Get all tags in a specific store.
        """
        store = StoreModel.query.get_or_404(store_id)
        return store.tags.all()


    @blp.arguments(TagSchema)
    @blp.response(201, TagSchema)
    def post(self, tag_data, store_id):
        """
        Create a new tag in a specific store.
        """
        if TagModel.query.filter(TagModel.store_id == store_id,
                                 TagModel.name == tag_data["name"]).first():
            abort(400, message=f"Tag with name '{tag_data['name']}' already exists in store.")

        tag = TagModel(**tag_data, store_id=store_id)

        try:
            db.session.add(tag)
            db.session.commit()
        except SQLAlchemyError as e:
            logger.error(f"Error occurred while adding tag: {e}") # pylint: disable=logging-fstring-interpolation
            abort(500, message=f"{e}")
        return tag


@blp.route("/tag/<string:tag_id>")
class Tag(MethodView):
    """
    Operations on a specific tag.
    """
    @blp.response(200, TagSchema)
    def get(self, tag_id):
        """
        Get a tag by its ID.
        """
        tag = TagModel.query.get_or_404(tag_id)
        return tag

    # def delete(self, tag_id):
    #     """
    #     Delete a tag by its ID.
    #     """
    #     tag = TagModel.query.get_or_404(tag_id)
    #     try:
    #         db.session.delete(tag)
    #         db.session.commit()
    #     except SQLAlchemyError as e:
    #         logger.error(f"Error occurred while deleting tag: {e}") # pylint: disable=logging-fstring-interpolation
    #         abort(500, message=f"{e}")
    #     return {"message": "Tag deleted."}