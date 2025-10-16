"""
Tag resource for handling tag-related operations.
"""
import logging
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import TagModel, StoreModel, ItemModel
from schemas import TagSchema, TagAndItemSchema


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

blp = Blueprint("Tags", "tags", description="Operations on tags")


### /store/<string:store_id/tag Endpoints ###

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


### /item/<string:item_id/tag/<string:tag_id> Endpoints ###

@blp.route("/item/<string:item_id>/tag/<string:tag_id>")
class LinkTagsToItem(MethodView):
    """
    Link or unlink tags to/from an item.
    """
    @blp.response(201, TagSchema)
    def post(self, item_id, tag_id):
        """
        Link a tag to an item.
        """
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)

        item.tags.append(tag)

        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError as e:
            logger.error(f"Error occurred while linking tag to item: {e}") # pylint: disable=logging-fstring-interpolation
            abort(500, message=f"{e}")
        return tag


    @blp.response(200, TagAndItemSchema)
    def delete(self, item_id, tag_id):
        """
        Unlink a tag from an item.
        """
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)

        item.tags.remove(tag)

        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError as e:
            logger.error(f"Error occurred while unlinking tag from item: {e}") # pylint: disable=logging-fstring-interpolation
            abort(500, message=f"{e}")
        return {"message": "Tag unlinked from item", "item": item, "tag": tag}


### /tag/<string:tag_id> Endpoints ###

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


    @blp.response(202,
                  description="Deletes a tag if no item is tagged with it.",
                  example={"message": "Tag deleted"})
    @blp.alt_response(404,
                      description="Tag not found.")
    @blp.alt_response(400,
                      description=("Returned if the tag is assigned one or more items." +
                                   "In this case, the tag is not deleted."))
    def delete(self, tag_id):
        """
        Operation to delete a specific tag.
        """
        tag = TagModel.query.get_or_404(tag_id)

        if not tag.items:
            db.session.delete(tag)
            db.session.commit()
            return {"message": f"Tag (ID: {tag_id}) has been deleted."}
        abort(400,
              message=("Could not delete tag. " +
                       "Make sure tag is not associated with any items, then try again"))
