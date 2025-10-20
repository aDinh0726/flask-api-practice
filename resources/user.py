"""
User resource for handling JWT-related user operations.
"""
import logging
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import (create_access_token,
                                create_refresh_token,
                                get_jwt,
                                get_jwt_identity,
                                jwt_required)
from passlib.hash import pbkdf2_sha256

from db import db
from models import UserModel
from schemas import UserSchema
from blocklist import BLOCKLIST


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

blp = Blueprint("Users", "users", description="Operations on users")


### /register Endpoint ###

@blp.route("/register")
class UserRegister(MethodView):
    """
    User resource registration process.
    """
    @blp.arguments(UserSchema)
    def post(self, user_data):
        """
        Create user resource.
        """
        usr_exists_msg = "A user with that username already exists."
        usr_created_msg = f"User {user_data["username"]} created successfully"

        if UserModel.query.filter(
            UserModel.username == user_data["username"]).first():
            abort(409, message=usr_exists_msg)

        user = UserModel(username=user_data["username"],
                         password=pbkdf2_sha256.hash(user_data["password"]))
        db.session.add(user)
        db.session.commit()

        return {"message": usr_created_msg}, 201


### /refresh Endpoint ###

@blp.route("/refresh")
class TokenRefresh(MethodView):
    """
    Refresh the JWT access token for current user.
    """
    @jwt_required(refresh=True)
    def post(self):
        """
        Post refreshed JWT token for continued user access.
        """
        current_user = get_jwt_identity()
        new_token = create_access_token(identity=current_user, fresh=False)
        # Make it clear that when to add the refresh token to the blocklist
        # will depend on the app design
        jti = get_jwt()["jti"]
        BLOCKLIST.add(jti)
        return {"access_token": new_token}, 200


### /login Endpoint ###

@blp.route("/login")
class UserLogin(MethodView):
    """
    Provide user session login verification.
    """
    @blp.arguments(UserSchema)
    def post(self, user_data):
        """
        Post end-user provided credentials to validate user access.
        """
        invalid_usr_msg = "Invalid user credentials provided."
        user = UserModel.query.filter(
            UserModel.username == user_data["username"]).first()

        if user and pbkdf2_sha256.verify(user_data["password"],
                                         user.password):
            access_token = create_access_token(identity=str(user.id),
                                               fresh=True)
            refresh_token = create_refresh_token(user.id)
            return {"access_token": access_token,
                    "refresh_token": refresh_token}, 200

        abort (401, message=invalid_usr_msg)


### /logout Endpoint ###

@blp.route("/logout")
class UserLogout(MethodView):
    """
    Provide user session logout validation.
    """
    @jwt_required()
    def post(self):
        """
        Post end-user access credentials to end user session.
        """
        logout_msg = "Successfully logged out of current session."
        jti = get_jwt()["jti"]
        BLOCKLIST.add(jti)
        return {"message": logout_msg}, 200


### /user/<int:user_id> Endpoints ###

@blp.route("/user/<int:user_id>")
class User(MethodView):
    """
    Targeted user resource retrieval and deletion.
    Internal use for app testing.
    
    NOTE:
        This resource can be useful when testing our Flask app.
        We may not want to expose it to public users, but for the
        sake of demonstration in this course, it can be useful
        when we are manipulating data regarding the users.
    """
    @blp.response(200, UserSchema)
    def get(self, user_id):
        """
        Retrieve of targeted user resource.
        """
        user = UserModel.query.get_or_404(user_id)
        return user


    def delete(self, user_id):
        """
        Deletion of targeted user resource.
        """
        del_user_msg = f"User ({user_id}) has been deleted."
        user = UserModel.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()

        return {"message": del_user_msg}, 200
