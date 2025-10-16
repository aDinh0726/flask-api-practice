"""
Schemas for serializing and deserializing Item and Store data
"""
from marshmallow import Schema, fields


class PlainItemSchema(Schema):
    """
    A plain item schema for nested serialization.
    """
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    price = fields.Float(required=True)


class PlainStoreSchema(Schema):
    """ 
    A plain store schema for nested serialization.
    """
    id = fields.Int(dump_only=True)
    name = fields.Str()


class PlainTagSchema(Schema):
    """ 
    A plain tag schema for nested serialization.
    """
    id = fields.Int(dump_only=True)
    name = fields.Str()


class ItemSchema(Schema):
    """ 
    Schema for serializing and deserializing Item data.
    """
    store_id = fields.Int(dump_only=True)
    store = fields.Nested(PlainStoreSchema(), dump_only=True)
    tags = fields.List(fields.Nested(PlainTagSchema()), dump_only=True)


class ItemUpdateSchema(Schema):
    """ 
    Schema for updating Item data.
    """
    name = fields.Str()
    price = fields.Float()
    store_id = fields.Int()


class StoreSchema(Schema):
    """
    Schema for serializing and deserializing Store data.
    """
    items = fields.List(fields.Nested(PlainItemSchema()), dump_only=True)
    tags = fields.List(fields.Nested(PlainTagSchema()), dump_only=True)


class TagSchema(Schema):
    """
    Schema for serializing and deserializing Tag data.
    """
    store_id = fields.Int(load_only=True)
    store = fields.Nested(PlainStoreSchema(), dump_only=True)
    items = fields.List(fields.Nested(PlainItemSchema()), dump_only=True)


class TagAndItemSchema(Schema):
    """
    Schema for associating a Tag with an Item.
    """
    message = fields.Str()
    item = fields.Nested(ItemSchema)
    tag = fields.Nested(TagSchema)


class UserSchema(Schema):
    """
    Schema for serializing and deserializing User data.
    """
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)
