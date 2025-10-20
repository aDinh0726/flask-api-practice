"""
Flask application initialization.
"""
import os
import logging
from flask import Flask, jsonify
from flask_smorest import Api
from flask_jwt_extended import JWTManager

import models # pylint: disable=unused-import
from db import db
from blocklist import BLOCKLIST

from resources.user import blp as UserBlueprint
from resources.item import blp as ItemBlueprint
from resources.store import blp as StoreBlueprint
from resources.tag import blp as TagBlueprint


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def create_app(db_url=None):
    """
    Create and configure the Flask application.
    """
    app = Flask(__name__)

    app.config["PROPAGATE_EXCEPTIONS"] = True
    app.config["API_TITLE"] = "Stores REST API"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url or os.getenv("DATABASE_URL", "sqlite:///data.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    api = Api(app)

    # The secret key set here, "jose", is not very safe.
    # Instead you should generate a long and
    # random secret key using something like str(secrets.SystemRandom().getrandbits(128)).
    app.config["JWT_SECRET_KEY"] = "jose"
    jwt = JWTManager(app)

    @jwt.additional_claims_loader
    def add_claims_to_jwt(identity):
        """
        Evaluate for user access level.
        """
        if identity == 1:
            return {"is_admin": True}
        return {"is_admin": False}


    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header, jwt_payload):   # pylint: disable=unused-argument
        """
        Verify if JWT access token is blocked.
        """
        return jwt_payload["jti"] in BLOCKLIST


    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):    # pylint: disable=unused-argument
        """
        Response for revoked JWT access token.
        """
        return (jsonify({
            "description": "The token has been revoked.",
            "error": "token_revoked"
        }), 401)


    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):    # pylint: disable=unused-argument
        """
        Response of signature failure through token expiration.
        """
        return (jsonify({
            "message": "Signature verification failed.",
            "error": "token_expired"
        }))


    @jwt.invalid_token_loader
    def invalid_token_callback(error):  # pylint: disable=unused-argument
        """
        Response of signature failure through invalid token.
        """
        return (jsonify({
            "message": "Signature verification failed.",
            "error": "invalid_token"
        }))


    @jwt.needs_fresh_token_loader
    def token_not_fresh_callback(jwt_header, jwt_payload):  # pylint: disable=unused-argument
        """
        """
        return (jsonify({
            "description": "The token is not fresh.",
            "error": "fresh_token_required"
        }), 401)


    @jwt.unauthorized_loader
    def missing_token_callback(error):  # pylint: disable=unused-argument
        """
        Response of signature failure through missing token.
        """
        return (jsonify({
            "description": "Request does not contain an access token.",
            "error": "authorization_required"
        }))


    with app.app_context():
        db.create_all()

    api.register_blueprint(ItemBlueprint)
    api.register_blueprint(StoreBlueprint)
    api.register_blueprint(TagBlueprint)
    api.register_blueprint(UserBlueprint)

    return app
